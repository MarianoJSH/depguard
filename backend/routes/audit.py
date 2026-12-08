"""
Controlador de rutas para la ejecución y consulta de auditorías de dependencias.
"""

from datetime import datetime, timezone
from fastapi import APIRouter, File, UploadFile, status

from database import database
from models.audit import AuditResponse
from services.osv_service import check_vulnerabilities_batch
from services.sanitizer import sanitize_package_json

router = APIRouter(prefix="/audits", tags=["Auditorías"])
audits_collection = database["audits"]

@router.post(
    "/scan",
    response_model=AuditResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Analizar un archivo package.json en busca de vulnerabilidades"
)
async def scan_dependencies(file: UploadFile = File(...)) -> AuditResponse:
    """
    Recibe un archivo package.json, lo valida y sanitiza, consulta sus dependencias
    contra la API de OSV.dev y almacena el reporte generado en MongoDB.
    """
    # 1. Validar y sanitizar el fichero subido
    clean_dependencies = await sanitize_package_json(file)

    # 2. Consultar vulnerabilidades en lote a OSV.dev
    vulnerabilities = await check_vulnerabilities_batch(clean_dependencies)

    # 3. Construir y almacenar el documento de auditoría en MongoDB
    now_utc = datetime.now(timezone.utc)
    audit_doc = {
        "filename": file.filename,
        "total_dependencies": len(clean_dependencies),
        "total_vulnerabilities": len(vulnerabilities),
        "dependencies_scanned": clean_dependencies,
        "vulnerabilities_found": vulnerabilities,
        "created_at": now_utc
    }

    result = await audits_collection.insert_one(audit_doc)

    # 4. Devolver el reporte formateado
    return AuditResponse(
        id=str(result.inserted_id),
        filename=audit_doc["filename"],
        total_dependencies=audit_doc["total_dependencies"],
        total_vulnerabilities=audit_doc["total_vulnerabilities"],
        dependencies_scanned=audit_doc["dependencies_scanned"],
        vulnerabilities_found=audit_doc["vulnerabilities_found"],
        created_at=audit_doc["created_at"]
    )