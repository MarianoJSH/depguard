"""
¿Qué riesgos debemos prevenir al subir un package.json?
Suplantación de extensión / MIME type: Que suban un .exe, .sh o .py renombrado a 
package.json.

Denegación de Servicio (DoS): Que suban un JSON gigante de 50 MB para saturar la memoria 
del servidor.

Inyección de Scripts (XSS) o cargas maliciosas: Que introduzcan etiquetas <script>, 
comandos en los campos scripts del package.json o nombres de paquetes inválidos para 
intentar explotar tanto nuestra base de datos como el renderizado en React.

Versiones con prefijos SemVer (^, ~, >=): En npm es habitual encontrar "express": 
"^4.18.2". La API de OSV.dev necesita la versión limpia ("4.18.2") para consultar 
exactamente qué CVEs afectan a esa versión.


Servicio de validación y sanitización de archivos de dependencias (SCA).
Previene la subida de archivos maliciosos, inyecciones XSS, payloads excesivos
y normaliza las versiones (SemVer) para su consulta en la API de OSV.dev.
"""

import json
import re
from typing import Any, Dict, List, Optional
from fastapi import HTTPException, UploadFile, status

# Limites de seguridad para la subida de archivos
MAX_FILE_SIZE_BYTES: int = 1 * 1024 * 1024 # 1 MB máximo por archivo (un package no suele pesar más de eso)
ALLOWED_FILENAME: str = "package.json" #Posteriormente ampliaremos a "requirements.txt"
MAX_NPM_NAME_LENGTH: int = 214  # Límite oficial de longitud en el registro npm

# Expresión regular sin ambigüedad (evita catastrophic backtracking en SonarQube).
# Separa explícitamente el scope opcional (@org/) del nombre base del paquete.
NPM_PACKAGE_NAME_REGEX = re.compile(
    r"^(?:@[a-z0-9-~][a-z0-9._~-]{0,100}/)?[a-z0-9-~][a-z0-9._~-]{0,100}$"
)

# Expresión regular acotada para extraer versiones semánticas (ej. "^4.17.15" -> "4.17.15")
SEMVER_CLEAN_REGEX = re.compile(
    r"\b(\d{1,5}\.\d{1,5}\.\d{1,5}(?:-[a-zA-Z0-9.]{1,30})?)\b"
)

async def _read_and_parse_json(file: UploadFile) -> Dict[str, Any]:
    """
    Valida el nombre, tamaño y codificación del fichero subido, y lo parsea como JSON.
    """
    if not file.filename or file.filename.lower() != ALLOWED_FILENAME:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Nombre de archivo no permitido. Solo se admite '{ALLOWED_FILENAME}'."
        )

    raw_bytes: bytes = await file.read()
    if not raw_bytes:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El archivo está vacío."
        )

    if len(raw_bytes) > MAX_FILE_SIZE_BYTES:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail="El archivo excede el tamaño máximo permitido de 1 MB."
        )

    try:
        parsed_data: Any = json.loads(raw_bytes.decode("utf-8"))
    except UnicodeDecodeError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Codificación inválida. El archivo debe ser texto plano UTF-8."
        )
    except json.JSONDecodeError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"El archivo no contiene un formato JSON válido: {str(exc)}"
        )

    if not isinstance(parsed_data, dict):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Estructura inválida: se esperaba un objeto JSON en la raíz."
        )

    return parsed_data


def _extract_raw_dependencies(parsed_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Extrae únicamente las secciones 'dependencies' y 'devDependencies',
    ignorando cualquier otro campo (como 'scripts') por seguridad.
    """
    raw_dependencies: Dict[str, Any] = {}

    for section in ("dependencies", "devDependencies"):
        content = parsed_data.get(section)
        if content is None:
            continue
        if not isinstance(content, dict):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"El campo '{section}' debe ser un objeto clave-valor."
            )
        raw_dependencies.update(content)

    if not raw_dependencies:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No se encontraron dependencias para analizar."
        )

    return raw_dependencies


def _clean_single_dependency(pkg_name: Any, pkg_version: Any) -> Optional[Dict[str, str]]:
    """
    Valida el nombre de un paquete contra la especificación de npm y limpia su versión.
    """
    if not isinstance(pkg_name, str) or not isinstance(pkg_version, str):
        return None

    clean_name = pkg_name.strip()
    if len(clean_name) > MAX_NPM_NAME_LENGTH or not NPM_PACKAGE_NAME_REGEX.match(clean_name):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Nombre de paquete sospechoso o inválido detectado: '{clean_name[:30]}'"
        )

    version_match = SEMVER_CLEAN_REGEX.search(pkg_version.strip())
    if not version_match:
        return None

    return {
        "name": clean_name,
        "version": version_match.group(1),
        "ecosystem": "npm"
    }


async def sanitize_package_json(file: UploadFile) -> List[Dict[str, str]]:
    """
    Orquesta la validación, lectura y sanitización de un archivo package.json.

    Args:
        file (UploadFile): Fichero recibido en la petición HTTP.

    Returns:
        List[Dict[str, str]]: Lista de dependencias limpias listas para OSV.dev.
    """
    parsed_data = await _read_and_parse_json(file)
    raw_dependencies = _extract_raw_dependencies(parsed_data)

    sanitized_list: List[Dict[str, str]] = []
    for pkg_name, pkg_version in raw_dependencies.items():
        cleaned = _clean_single_dependency(pkg_name, pkg_version)
        if cleaned:
            sanitized_list.append(cleaned)

    if not sanitized_list:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Ninguna dependencia contiene un formato de versión válido."
        )

    return sanitized_list