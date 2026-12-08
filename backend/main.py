"""
Punto de entrada principal de la aplicación Backend de DepGuard.
Configura la instancia de FastAPI, registra los enrutadores y expone
endpoints básicos de monitorización (Health Checks).
"""

from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from database import database
from routes import audit, auth

# Inicialización de la aplicación con metadatos para la documentación automática (OpenAPI/Swagger)
app = FastAPI(
    title="DepGuard API",
    description="API REST para el análisis de vulnerabilidades en dependencias de software (SCA).",
    version="1.0.0"
)

# Configuración de CORS para permitir peticiones desde el Frontend (React/Vite)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Registro de los módulos de rutas
app.include_router(auth.router)
app.include_router(audit.router)

@app.get("/", tags=["Sistema"], summary="Estado de la API")
async def root() -> dict[str, str]:
    """Endpoint raíz para verificar que el servidor web está operativo."""
    return {
        "application": "DepGuard API",
        "status": "activo",
        "docs": "/docs"
    }


@app.get("/test-db", tags=["Sistema"], summary="Comprobar conexión con MongoDB")
async def test_db() -> dict[str, str]:
    """Envía un comando 'ping' a MongoDB para verificar la conectividad activa."""
    try:
        await database.command("ping")
        return {"connection": "Conexión exitosa con la base de datos MongoDB."}
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Error al conectar con MongoDB: {str(exc)}"
        )