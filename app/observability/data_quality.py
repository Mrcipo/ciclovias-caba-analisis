"""
Data Quality checks para validación continua.
"""
from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from typing import Any, Callable, Dict, List, Optional

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models.marts import DimBarrio, DimCalle, DimComuna, FactCicloviasSegments


class SeverityLevel(str, Enum):
    """Niveles de severidad de issues."""
    
    CRITICAL = "critical"
    WARNING = "warning"
    INFO = "info"


@dataclass
class DataQualityIssue:
    """Reporte de issue de data quality."""
    
    check_name: str
    severity: SeverityLevel
    message: str
    affected_rows: Optional[int] = None
    details: Optional[Dict[str, Any]] = None
    timestamp: Optional[datetime] = None
    
    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = datetime.utcnow()


class DataQualityChecker:
    """Verificador de calidad de datos."""
    
    def __init__(self, db: Session):
        self.db = db
        self.issues: List[DataQualityIssue] = []
    
    def add_issue(
        self,
        check_name: str,
        severity: SeverityLevel,
        message: str,
        affected_rows: Optional[int] = None,
        details: Optional[Dict[str, Any]] = None,
    ) -> None:
        """Registra un issue encontrado."""
        issue = DataQualityIssue(
            check_name=check_name,
            severity=severity,
            message=message,
            affected_rows=affected_rows,
            details=details,
        )
        self.issues.append(issue)
    
    # ===== CRITICAL CHECKS =====
    
    def check_null_critical_fields(self) -> None:
        """Verifica nulls en campos críticos de hechos."""
        # Check length_km (crítico para análisis)
        null_length = self.db.query(func.count(FactCicloviasSegments.id)).filter(
            FactCicloviasSegments.length_km.is_(None)
        ).scalar()
        
        if null_length > 0:
            self.add_issue(
                check_name="null_critical_length_km",
                severity=SeverityLevel.CRITICAL,
                message=f"{null_length} segmentos sin length_km",
                affected_rows=null_length,
            )
        
        # Check dim_calle_id (siempre debe tener calle)
        null_calle = self.db.query(func.count(FactCicloviasSegments.id)).filter(
            FactCicloviasSegments.dim_calle_id.is_(None)
        ).scalar()
        
        if null_calle > 0:
            self.add_issue(
                check_name="null_critical_calle_id",
                severity=SeverityLevel.CRITICAL,
                message=f"{null_calle} segmentos sin referencia a calle",
                affected_rows=null_calle,
            )
    
    def check_value_ranges(self) -> None:
        """Verifica rangos válidos de valores."""
        # Length_km debe ser positivo
        invalid_length = self.db.query(func.count(FactCicloviasSegments.id)).filter(
            (FactCicloviasSegments.length_km <= 0) |
            (FactCicloviasSegments.length_km > 100)  # Unlikely en una sola calle
        ).scalar()
        
        if invalid_length > 0:
            self.add_issue(
                check_name="invalid_length_range",
                severity=SeverityLevel.WARNING,
                message=f"{invalid_length} segmentos con length_km fuera de rango",
                affected_rows=invalid_length,
            )
    
    def check_referential_integrity(self) -> None:
        """Verifica integridad referencial."""
        # FK a dimensiones válidas
        orphaned_calle = self.db.query(func.count(FactCicloviasSegments.id)).filter(
            FactCicloviasSegments.dim_calle_id.notin_(
                self.db.query(DimCalle.id)
            )
        ).scalar()
        
        if orphaned_calle > 0:
            self.add_issue(
                check_name="orphaned_calle_fk",
                severity=SeverityLevel.CRITICAL,
                message=f"{orphaned_calle} segmentos con FK a calle inválida",
                affected_rows=orphaned_calle,
            )
    
    # ===== WARNING CHECKS =====
    
    def check_duplicates(self) -> None:
        """Verifica registros duplicados potenciales."""
        # Mismo staging_id (no debería haber multiples)
        duplicate_staging = self.db.query(
            FactCicloviasSegments.staging_id,
            func.count(FactCicloviasSegments.id).label("count")
        ).filter(
            FactCicloviasSegments.staging_id.isnot(None)
        ).group_by(
            FactCicloviasSegments.staging_id
        ).having(
            func.count(FactCicloviasSegments.id) > 1
        ).all()
        
        if duplicate_staging:
            affected = sum(count for _, count in duplicate_staging)
            self.add_issue(
                check_name="duplicate_staging_references",
                severity=SeverityLevel.WARNING,
                message=f"{len(duplicate_staging)} staging_ids con múltiples hechos",
                affected_rows=affected,
                details={
                    "duplicate_count": len(duplicate_staging),
                    "total_duplicated_rows": affected,
                },
            )
    
    def check_dimension_coverage(self) -> None:
        """Verifica cobertura de dimensiones."""
        total_facts = self.db.query(func.count(FactCicloviasSegments.id)).scalar()
        
        # Sin referencia a comuna
        no_comuna = self.db.query(func.count(FactCicloviasSegments.id)).filter(
            FactCicloviasSegments.dim_comuna_id.is_(None)
        ).scalar()
        
        if no_comuna > 0 and no_comuna > total_facts * 0.05:  # > 5%
            self.add_issue(
                check_name="low_dimension_coverage_comuna",
                severity=SeverityLevel.WARNING,
                message=f"{no_comuna}/{total_facts} ({100*no_comuna/total_facts:.1f}%) sin referencia a comuna",
                affected_rows=no_comuna,
            )
    
    def check_new_categories(self) -> None:
        """Detecta nuevas categorías o valores inesperados."""
        # Buscar tipos de bicisenda nuevos no catalogados
        from app.models.marts import DimBicisendaType
        
        # Esto es más informativo que crítico
        total_types = self.db.query(func.count(DimBicisendaType.id)).scalar()
        
        if total_types > 10:  # Más tipos de lo esperado
            self.add_issue(
                check_name="new_bicisenda_types_detected",
                severity=SeverityLevel.INFO,
                message=f"{total_types} tipos de bicisenda detectados (esperados ~6)",
                details={"expected_count": 6, "actual_count": total_types},
            )
    
    def check_data_freshness(self, max_days_stale: int = 7) -> None:
        """Verifica que los datos no sean muy antiguos."""
        from datetime import timedelta
        
        # Buscar registros más antiguos
        oldest = self.db.query(func.min(FactCicloviasSegments.created_at)).scalar()
        
        if oldest:
            age_days = (datetime.utcnow() - oldest).days
            if age_days > max_days_stale:
                self.add_issue(
                    check_name="data_freshness_concern",
                    severity=SeverityLevel.INFO,
                    message=f"Datos más antiguos con {age_days} días",
                    details={"oldest_record_date": oldest.isoformat()},
                )
    
    # ===== RUNNER =====
    
    def run_all_checks(self) -> Dict[str, Any]:
        """Ejecuta todos los checks y retorna reporte."""
        self.issues = []  # Reset
        
        # Critical checks
        self.check_null_critical_fields()
        self.check_value_ranges()
        self.check_referential_integrity()
        
        # Warning checks
        self.check_duplicates()
        self.check_dimension_coverage()
        self.check_new_categories()
        self.check_data_freshness()
        
        # Resumen
        critical_count = sum(1 for i in self.issues if i.severity == SeverityLevel.CRITICAL)
        warning_count = sum(1 for i in self.issues if i.severity == SeverityLevel.WARNING)
        info_count = sum(1 for i in self.issues if i.severity == SeverityLevel.INFO)
        
        return {
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "total_issues": len(self.issues),
            "critical": critical_count,
            "warning": warning_count,
            "info": info_count,
            "status": "failed" if critical_count > 0 else "passed",
            "issues": [
                {
                    "check_name": i.check_name,
                    "severity": i.severity.value,
                    "message": i.message,
                    "affected_rows": i.affected_rows,
                    "details": i.details,
                    "timestamp": i.timestamp.isoformat() + "Z" if i.timestamp else None,
                }
                for i in self.issues
            ],
        }


def validate_data_quality(db: Session) -> Dict[str, Any]:
    """Función helper para ejecutar checks de data quality."""
    checker = DataQualityChecker(db)
    return checker.run_all_checks()
