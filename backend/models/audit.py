"""
Define la estructura de las vulnerabilidades detectadas y del reporte completo que se
guardará en MongoDB y devolverá al frontend.

Esquemas Pydantic para el modelado de auditorías y vulnerabilidades
detectadas a través de la API de OSV.dev.
"""

from datetime import datetime
from typing import List
from pydantic import BaseModel, Field

class DependencyItem(BaseModel):
    """
    Representa una dependencia individual extraída del archivo analizado
    """

    name: str
    version: str
    ecosystem: str

class VulnerabilityItem(BaseModel):
    """
    Representa una vulnerabilidad concreta asociada a una dependencia.
    """

    dependency: str = Field(..., description="Nombre de la librería afectada")
    installed_version: str = Field(..., description="Versión analizada en el proyecto")
    vulnerability_id: str = Field(..., description="Identificador CVE o GHSA (ej. GHSA-xxxx)")
    summary: str = Field(..., description="Descripción breve del fallo de seguridad")
    severity: str = Field(default="Desconocida", description="Nivel de severidad o puntuación CVSS")

class AuditResponse(BaseModel):
    """
    Esquema de respuesta completo tras ejecutar una auditoría de dependencias.
    """

    id: str
    filename: str
    total_dependencies: int
    total_vulnerabilities: int
    dependencies_scanned: List[DependencyItem]
    vulnerabilities_found: List[VulnerabilityItem]
    created_at: datetime