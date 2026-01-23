"""
Métricas y monitoreo del pipeline ETL.
"""
from dataclasses import dataclass, asdict
from datetime import datetime
from enum import Enum
from typing import Any, Dict, Optional


class MetricType(str, Enum):
    """Tipos de métricas."""
    
    COUNTER = "counter"
    GAUGE = "gauge"
    HISTOGRAM = "histogram"
    DURATION = "duration"


@dataclass
class MetricPoint:
    """Punto de métrica individual."""
    
    name: str
    value: float
    metric_type: MetricType
    unit: str
    timestamp: datetime
    labels: Dict[str, str]
    
    def to_dict(self) -> Dict[str, Any]:
        """Convierte métrica a diccionario."""
        return {
            "name": self.name,
            "value": self.value,
            "type": self.metric_type.value,
            "unit": self.unit,
            "timestamp": self.timestamp.isoformat() + "Z",
            "labels": self.labels,
        }


class MetricsCollector:
    """Recolector de métricas del pipeline."""
    
    def __init__(self):
        self.metrics: list[MetricPoint] = []
        self._session_start = datetime.utcnow()
    
    def record_metric(
        self,
        name: str,
        value: float,
        metric_type: MetricType = MetricType.GAUGE,
        unit: str = "",
        **labels
    ) -> None:
        """Registra una métrica.
        
        Args:
            name: Nombre de la métrica
            value: Valor
            metric_type: Tipo de métrica
            unit: Unidad (ms, bytes, count, etc)
            **labels: Labels adicionales (run_id, stage, etc)
        """
        metric = MetricPoint(
            name=name,
            value=value,
            metric_type=metric_type,
            unit=unit,
            timestamp=datetime.utcnow(),
            labels=labels,
        )
        self.metrics.append(metric)
    
    def record_duration(self, name: str, duration_ms: float, **labels) -> None:
        """Registra duración de operación."""
        self.record_metric(
            name=f"{name}_duration",
            value=duration_ms,
            metric_type=MetricType.DURATION,
            unit="ms",
            **labels,
        )
    
    def record_count(self, name: str, count: int, **labels) -> None:
        """Registra contador."""
        self.record_metric(
            name=name,
            value=count,
            metric_type=MetricType.COUNTER,
            unit="count",
            **labels,
        )
    
    def record_gauge(self, name: str, value: float, unit: str = "", **labels) -> None:
        """Registra gauge (valor en punto específico)."""
        self.record_metric(
            name=name,
            value=value,
            metric_type=MetricType.GAUGE,
            unit=unit,
            **labels,
        )
    
    def get_summary(self) -> Dict[str, Any]:
        """Obtiene resumen de métricas."""
        if not self.metrics:
            return {"metrics_count": 0, "session_duration_ms": 0}
        
        duration_ms = (datetime.utcnow() - self._session_start).total_seconds() * 1000
        
        return {
            "metrics_count": len(self.metrics),
            "session_duration_ms": duration_ms,
            "session_start": self._session_start.isoformat() + "Z",
            "metrics": [m.to_dict() for m in self.metrics],
        }
    
    def export_json(self) -> str:
        """Exporta métricas como JSON."""
        import json
        return json.dumps(self.get_summary(), indent=2)


class PipelineMonitor:
    """Monitor de fases del pipeline ETL."""
    
    def __init__(self, run_id: str):
        self.run_id = run_id
        self.metrics = MetricsCollector()
        self.phases: Dict[str, Dict[str, Any]] = {}
    
    def start_phase(self, phase_name: str) -> None:
        """Inicia medición de fase."""
        self.phases[phase_name] = {
            "start_time": datetime.utcnow(),
            "end_time": None,
            "status": "running",
            "error": None,
        }
    
    def end_phase(
        self, phase_name: str, status: str = "success", error: Optional[str] = None
    ) -> float:
        """Termina fase y retorna duración en ms."""
        if phase_name not in self.phases:
            return 0.0
        
        phase = self.phases[phase_name]
        phase["end_time"] = datetime.utcnow()
        phase["status"] = status
        phase["error"] = error
        
        duration_ms = (
            (phase["end_time"] - phase["start_time"]).total_seconds() * 1000
        )
        
        self.metrics.record_duration(
            f"phase_{phase_name}",
            duration_ms,
            run_id=self.run_id,
            status=status,
        )
        
        return duration_ms
    
    def record_rows(
        self, phase_name: str, processed: int, inserted: int, failed: int
    ) -> None:
        """Registra conteo de filas en una fase."""
        self.metrics.record_count(
            f"phase_{phase_name}_rows_processed",
            processed,
            run_id=self.run_id,
        )
        self.metrics.record_count(
            f"phase_{phase_name}_rows_inserted",
            inserted,
            run_id=self.run_id,
        )
        self.metrics.record_count(
            f"phase_{phase_name}_rows_failed",
            failed,
            run_id=self.run_id,
        )
    
    def get_report(self) -> Dict[str, Any]:
        """Genera reporte de monitoreo."""
        return {
            "run_id": self.run_id,
            "phases": self.phases,
            "metrics": self.metrics.get_summary(),
        }


# Singleton global
_monitor: Optional[PipelineMonitor] = None


def get_monitor(run_id: str) -> PipelineMonitor:
    """Obtiene o crea monitor global."""
    global _monitor
    if _monitor is None:
        _monitor = PipelineMonitor(run_id)
    return _monitor


def reset_monitor() -> None:
    """Reinicia monitor global."""
    global _monitor
    _monitor = None
