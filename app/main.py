from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import etl, analytics, analytics_v2
from app.core.config import settings
from app.db.base import SessionLocal
from app.health import get_health_report
from app.observability import configure_logging, logger

# Configurar logging estructurado
configure_logging(
    log_level=settings.LOG_LEVEL,
    include_file_handler=True,
)

app = FastAPI(
    title=settings.PROJECT_NAME,
    description="API REST para análisis de ciclovías en CABA (ETAPA 5 - Observabilidad)",
    version="1.0.0",
    openapi_url=f"{settings.API_V1_PREFIX}/openapi.json",
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(etl.router, prefix=settings.API_V1_PREFIX)
# Usar el nuevo router mejorado de ETAPA 4
app.include_router(analytics_v2.router, prefix=settings.API_V1_PREFIX)

logger.info("Aplicación iniciada", version="1.0.0", etapa="ETAPA 5")


@app.get("/")
async def root() -> dict[str, str]:
    """Root endpoint."""
    logger.info("Root endpoint accedido")
    return {"message": "API is running", "environment": settings.ENVIRONMENT}


@app.get("/health")
async def health_check() -> dict:
    """Health check endpoint con estado detallado."""
    db = SessionLocal()
    try:
        report = get_health_report(db)
        logger.info("Health check ejecutado", status=report["status"])
        return report
    finally:
        db.close()


@app.get(f"{settings.API_V1_PREFIX}/")
async def api_root() -> dict[str, str]:
    """API v1 root endpoint."""
    return {
        "message": "API v1 - Análisis de Ciclovías CABA",
        "version": "1.0.0",
        "etapa": "ETAPA 5 - Observabilidad + Testing + Confiabilidad",
        "docs": f"{settings.API_V1_PREFIX}/docs",
        "health": "/health",
    }