"""
Health checks y alertas para la aplicación.
"""
from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from typing import Any, Dict, Optional

from sqlalchemy import func, text
from sqlalchemy.orm import Session

from app.models.etl import ETLRun
from app.models.marts import FactCicloviasSegments


class HealthStatus(str, Enum):
    """Estados de salud del sistema."""
    
    HEALTHY = "healthy"
    DEGRADED = "degraded"
    UNHEALTHY = "unhealthy"


class AlertSeverity(str, Enum):
    """Severidad de alertas."""
    
    INFO = "info"
    WARNING = "warning"
    CRITICAL = "critical"


@dataclass
class Alert:
    """Definición de alerta."""
    
    id: str
    name: str
    severity: AlertSeverity
    message: str
    timestamp: datetime
    context: Optional[Dict[str, Any]] = None
    resolved: bool = False


class HealthChecker:
    """Verificador de salud del sistema."""
    
    def __init__(self, db: Session):
        self.db = db
        self.alerts: list[Alert] = []
        self.checks: Dict[str, Dict[str, Any]] = {}
    
    def check_database_connection(self) -> bool:
        """Verifica conexión a base de datos."""
        try:
            self.db.execute(text("SELECT 1"))
            self.checks["database"] = {"status": "ok", "timestamp": datetime.utcnow()}
            return True
        except Exception as e:
            self.checks["database"] = {
                "status": "error",
                "error": str(e),
                "timestamp": datetime.utcnow(),
            }
            self._create_alert(
                "database_unreachable",
                "Database Connection Failed",
                AlertSeverity.CRITICAL,
                f"No se puede conectar a base de datos: {e}",
            )
            return False
    
    def check_data_freshness(self, max_hours: int = 24) -> bool:
        """Verifica que haya datos recientes."""
        try:
            latest_run = self.db.query(ETLRun).order_by(
                ETLRun.finished_at.desc()
            ).first()
            
            if not latest_run:
                self._create_alert(
                    "no_etl_runs",
                    "No ETL Runs Found",
                    AlertSeverity.WARNING,
                    "No hay corridas de ETL registradas",
                )
                self.checks["data_freshness"] = {
                    "status": "warning",
                    "reason": "no_runs",
                    "timestamp": datetime.utcnow(),
                }
                return False
            
            if latest_run.status != "success":
                self._create_alert(
                    "last_run_failed",
                    "Last ETL Run Failed",
                    AlertSeverity.WARNING,
                    f"Última corrida de ETL finalizó con status: {latest_run.status}",
                )
                self.checks["data_freshness"] = {
                    "status": "warning",
                    "last_run_status": latest_run.status,
                    "timestamp": datetime.utcnow(),
                }
                return False
            
            # Verificar edad
            if latest_run.finished_at:
                hours_old = (datetime.utcnow() - latest_run.finished_at).total_seconds() / 3600
                if hours_old > max_hours:
                    self._create_alert(
                        "stale_data",
                        "Data Freshness Concern",
                        AlertSeverity.INFO,
                        f"Datos más antiguos con {hours_old:.1f} horas",
                    )
                    self.checks["data_freshness"] = {
                        "status": "degraded",
                        "hours_old": hours_old,
                        "timestamp": datetime.utcnow(),
                    }
                    return False
            
            self.checks["data_freshness"] = {
                "status": "ok",
                "last_run": latest_run.finished_at.isoformat() if latest_run.finished_at else None,
                "timestamp": datetime.utcnow(),
            }
            return True
        
        except Exception as e:
            self.checks["data_freshness"] = {
                "status": "error",
                "error": str(e),
                "timestamp": datetime.utcnow(),
            }
            return False
    
    def check_data_completeness(self, min_records: int = 1000) -> bool:
        """Verifica que haya datos suficientes."""
        try:
            record_count = self.db.query(func.count(FactCicloviasSegments.id)).scalar()
            
            if not record_count or record_count < min_records:
                self._create_alert(
                    "insufficient_data",
                    "Insufficient Data Records",
                    AlertSeverity.WARNING,
                    f"Solo {record_count or 0} registros (mínimo esperado: {min_records})",
                )
                self.checks["data_completeness"] = {
                    "status": "degraded",
                    "record_count": record_count,
                    "min_expected": min_records,
                    "timestamp": datetime.utcnow(),
                }
                return False
            
            self.checks["data_completeness"] = {
                "status": "ok",
                "record_count": record_count,
                "timestamp": datetime.utcnow(),
            }
            return True
        
        except Exception as e:
            self.checks["data_completeness"] = {
                "status": "error",
                "error": str(e),
                "timestamp": datetime.utcnow(),
            }
            return False
    
    def check_etl_error_rate(self, max_failure_rate: float = 0.1) -> bool:
        """Verifica que el rate de error en ETL sea aceptable."""
        try:
            # Últimas 5 corridas
            recent_runs = self.db.query(ETLRun).order_by(
                ETLRun.finished_at.desc()
            ).limit(5).all()
            
            if not recent_runs:
                self.checks["etl_error_rate"] = {
                    "status": "ok",
                    "reason": "no_runs_yet",
                    "timestamp": datetime.utcnow(),
                }
                return True
            
            failed_count = sum(1 for r in recent_runs if r.status != "success")
            failure_rate = failed_count / len(recent_runs)
            
            if failure_rate > max_failure_rate:
                self._create_alert(
                    "high_etl_failure_rate",
                    "High ETL Failure Rate",
                    AlertSeverity.WARNING,
                    f"Tasa de fallo: {failure_rate*100:.1f}% en últimas 5 corridas",
                )
                self.checks["etl_error_rate"] = {
                    "status": "degraded",
                    "failure_rate": failure_rate,
                    "failed_runs": failed_count,
                    "total_runs": len(recent_runs),
                    "timestamp": datetime.utcnow(),
                }
                return False
            
            self.checks["etl_error_rate"] = {
                "status": "ok",
                "failure_rate": failure_rate,
                "total_runs": len(recent_runs),
                "timestamp": datetime.utcnow(),
            }
            return True
        
        except Exception as e:
            self.checks["etl_error_rate"] = {
                "status": "error",
                "error": str(e),
                "timestamp": datetime.utcnow(),
            }
            return False
    
    def _create_alert(
        self,
        alert_id: str,
        name: str,
        severity: AlertSeverity,
        message: str,
    ) -> None:
        """Crea una alerta."""
        alert = Alert(
            id=alert_id,
            name=name,
            severity=severity,
            message=message,
            timestamp=datetime.utcnow(),
        )
        self.alerts.append(alert)
    
    def get_overall_status(self) -> HealthStatus:
        """Determina estado general de salud."""
        # Si hay alertas críticas
        critical_alerts = [a for a in self.alerts if a.severity == AlertSeverity.CRITICAL]
        if critical_alerts:
            return HealthStatus.UNHEALTHY
        
        # Si hay alertas de warning
        warning_alerts = [a for a in self.alerts if a.severity == AlertSeverity.WARNING]
        if warning_alerts:
            return HealthStatus.DEGRADED
        
        return HealthStatus.HEALTHY
    
    def run_all_checks(self) -> Dict[str, Any]:
        """Ejecuta todos los health checks."""
        self.alerts = []  # Reset
        self.checks = {}
        
        # Ejecutar checks
        db_ok = self.check_database_connection()
        freshness_ok = self.check_data_freshness()
        completeness_ok = self.check_data_completeness()
        error_rate_ok = self.check_etl_error_rate()
        
        overall_status = self.get_overall_status()
        
        return {
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "status": overall_status.value,
            "checks": self.checks,
            "alerts": [
                {
                    "id": a.id,
                    "name": a.name,
                    "severity": a.severity.value,
                    "message": a.message,
                    "timestamp": a.timestamp.isoformat() + "Z",
                    "resolved": a.resolved,
                }
                for a in self.alerts
            ],
            "summary": {
                "total_checks": 4,
                "passed_checks": sum([
                    db_ok,
                    freshness_ok,
                    completeness_ok,
                    error_rate_ok,
                ]),
                "total_alerts": len(self.alerts),
                "critical_alerts": sum(1 for a in self.alerts if a.severity == AlertSeverity.CRITICAL),
                "warning_alerts": sum(1 for a in self.alerts if a.severity == AlertSeverity.WARNING),
            },
        }


def get_health_report(db: Session) -> Dict[str, Any]:
    """Helper para obtener reporte de salud."""
    checker = HealthChecker(db)
    return checker.run_all_checks()
