"""
Configuración de logging estructurado JSON para la aplicación.
"""
import json
import logging
from datetime import datetime
from typing import Any, Dict

import pythonjsonlogger.jsonlogger


class StructuredJsonFormatter(pythonjsonlogger.jsonlogger.JsonFormatter):
    """Formateador JSON estructurado para logs."""

    def add_fields(
        self, log_record: Dict[str, Any], record: logging.LogRecord, message_dict: Dict[str, Any]
    ) -> None:
        """Agrega campos contextuales al log."""
        super().add_fields(log_record, record, message_dict)
        
        # Timestamp ISO 8601
        log_record["timestamp"] = datetime.utcnow().isoformat() + "Z"
        
        # Nivel de log
        log_record["level"] = record.levelname
        
        # Módulo y función
        log_record["module"] = record.name
        log_record["function"] = record.funcName
        log_record["line"] = record.lineno
        
        # Remover duplicados
        if "asctime" in log_record:
            del log_record["asctime"]


def configure_logging(
    log_level: str = "INFO",
    log_file: str = "logs/app.log",
    include_file_handler: bool = True,
) -> None:
    """Configura logging estructurado JSON para toda la aplicación.
    
    Args:
        log_level: Nivel mínimo de log (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        log_file: Ruta del archivo de log
        include_file_handler: Si incluir handler a archivo
    """
    
    # Logger raíz
    root_logger = logging.getLogger()
    root_logger.setLevel(log_level)
    
    # Limpiar handlers existentes
    for handler in root_logger.handlers[:]:
        root_logger.removeHandler(handler)
    
    # Formateador JSON
    formatter = StructuredJsonFormatter()
    
    # Handler a consola (stdout)
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    root_logger.addHandler(console_handler)
    
    # Handler a archivo (si aplica)
    if include_file_handler:
        try:
            from pathlib import Path
            log_path = Path(log_file)
            log_path.parent.mkdir(parents=True, exist_ok=True)
            
            file_handler = logging.FileHandler(log_file)
            file_handler.setFormatter(formatter)
            root_logger.addHandler(file_handler)
        except Exception as e:
            root_logger.warning(f"No se pudo crear handler de archivo: {e}")


class ContextualLogger:
    """Logger que mantiene contexto entre calls."""
    
    def __init__(self, name: str):
        self.logger = logging.getLogger(name)
        self.context: Dict[str, Any] = {}
    
    def set_context(self, **kwargs) -> None:
        """Establece contexto para todos los logs siguientes."""
        self.context.update(kwargs)
    
    def clear_context(self) -> None:
        """Limpia el contexto."""
        self.context.clear()
    
    def _enrich_record(self, extra: Dict[str, Any]) -> Dict[str, Any]:
        """Enriquece el record con contexto."""
        enriched = {**self.context}
        enriched.update(extra)
        return enriched
    
    def info(self, msg: str, **kwargs) -> None:
        """Log info con contexto."""
        self.logger.info(msg, extra={"context": self._enrich_record(kwargs)})
    
    def debug(self, msg: str, **kwargs) -> None:
        """Log debug con contexto."""
        self.logger.debug(msg, extra={"context": self._enrich_record(kwargs)})
    
    def warning(self, msg: str, **kwargs) -> None:
        """Log warning con contexto."""
        self.logger.warning(msg, extra={"context": self._enrich_record(kwargs)})
    
    def error(self, msg: str, **kwargs) -> None:
        """Log error con contexto."""
        self.logger.error(msg, extra={"context": self._enrich_record(kwargs)})
    
    def critical(self, msg: str, **kwargs) -> None:
        """Log crítico con contexto."""
        self.logger.critical(msg, extra={"context": self._enrich_record(kwargs)})


# Logger global estructurado
logger = ContextualLogger(__name__)
