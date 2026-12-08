"""
Servicio de integración con la API pública de OSV.dev (Open Source Vulnerabilities).
Realiza consultas por lotes (batch) para optimizar los tiempos de respuesta.

Usaremos el endpoint /v1/querybatch de OSV.dev, que permite enviar todas las dependencias en una única 
consulta HTTP, mejorando drásticamente el rendimiento
"""

from typing import Any, Dict, List
import httpx
from fastapi import HTTPException, status

OSV_BATCH_URL: str = "https://api.osv.dev/v1/querybatch"
REQUEST_TIMEOUT_SECONDS: float = 15.0

def _extract_severity(vuln_data: Dict[str, Any]) -> str:
    """
    Extrae el nivel de severidad o vector CVSS del objeto devuelto por OSV.dev.
    """
    database_specific = vuln_data.get("database_specific", {})
    if isinstance(database_specific, dict) and "severity" in database_specific:
        return str(database_specific["severity"])

    severity_list = vuln_data.get("severity", [])
    if isinstance(severity_list, list) and severity_list:
        first_entry = severity_list[0]
        if isinstance(first_entry, dict) and "score" in first_entry:
            return str(first_entry["score"])

    return "Moderada / Sin clasificar"

def _parse_batch_results(
    dependencies: List[Dict[str, str]],
    batch_results: List[Dict[str, Any]]
) -> List[Dict[str, str]]:
    """
    Cruza la lista original de dependencias con los resultados devueltos por OSV.dev
    y formatea cada vulnerabilidad encontrada.
    """
    vulnerabilities_found: List[Dict[str, str]] = []

    for dep, result_item in zip(dependencies, batch_results):
        vulns = result_item.get("vulns", [])
        for vuln in vulns:
            vulnerabilities_found.append({
                "dependency": dep["name"],
                "installed_version": dep["version"],
                "vulnerability_id": vuln.get("id", "ID-DESCONOCIDO"),
                "summary": vuln.get("summary") or vuln.get("details", "Sin descripción disponible.")[:200],
                "severity": _extract_severity(vuln)
            })

    return vulnerabilities_found


async def check_vulnerabilities_batch(dependencies: List[Dict[str, str]]) -> List[Dict[str, str]]:
    """
    Consulta la API de OSV.dev en modo lote para todas las dependencias sanitizadas.

    Args:
        dependencies (List[Dict[str, str]]): Lista con 'name', 'version' y 'ecosystem'.

    Returns:
        List[Dict[str, str]]: Lista estructurada con todas las vulnerabilidades halladas.
    """
    queries = [
        {
            "version": dep["version"],
            "package": {
                "name": dep["name"],
                "ecosystem": dep["ecosystem"]
            }
        }
        for dep in dependencies
    ]

    try:
        async with httpx.AsyncClient(timeout=REQUEST_TIMEOUT_SECONDS) as client:
            response = await client.post(OSV_BATCH_URL, json={"queries": queries})
            response.raise_for_status()
            data = response.json()
    except httpx.TimeoutException:
        raise HTTPException(
            status_code=status.HTTP_504_GATEWAY_TIMEOUT,
            detail="Tiempo de espera agotado al conectar con el motor de análisis OSV.dev."
        )
    except httpx.HTTPError as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"Error de comunicación con la API de OSV.dev: {str(exc)}"
        )

    batch_results = data.get("results", [])
    return _parse_batch_results(dependencies, batch_results)
