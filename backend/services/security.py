"""
Servicio de seguridad encargado de la gestión criptográfica:
- Cifrado y verificación de contraseñas mediante Bcrypt nativo.
- Generación de tokens de acceso JWT (JSON Web Tokens).
"""

import os
from datetime import datetime, timedelta, timezone
from typing import Any, Dict

import bcrypt
from dotenv import load_dotenv
from jose import jwt

# Cargar variables de entorno desde el archivo .env
load_dotenv()

# Configuración de parámetros JWT
SECRET_KEY: str = os.getenv("SECRET_KEY", "clave_secreta_por_defecto_cambiar_en_prod")
ALGORITHM: str = os.getenv("ALGORITHM", "HS256")
ACCESS_TOKEN_EXPIRE_MINUTES: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", 30))


def hash_password(plain_password: str) -> str:
    """
    Genera un hash seguro usando bcrypt a partir de una contraseña en texto plano.

    Args:
        plain_password (str): Contraseña original introducida por el usuario.

    Returns:
        str: Hash resultante codificado en UTF-8 listo para almacenarse en MongoDB.
    """
    # Bcrypt opera sobre bytes y tiene un límite estricto de 72 bytes
    password_bytes = plain_password.encode("utf-8")[:72]
    salt = bcrypt.gensalt()
    hashed_bytes = bcrypt.hashpw(password_bytes, salt)
    return hashed_bytes.decode("utf-8")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Compara una contraseña en texto plano con su hash almacenado.

    Args:
        plain_password (str): Contraseña introducida en el login.
        hashed_password (str): Hash recuperado de MongoDB.

    Returns:
        bool: True si coinciden, False en caso contrario.
    """
    password_bytes = plain_password.encode("utf-8")[:72]
    hashed_bytes = hashed_password.encode("utf-8")
    return bcrypt.checkpw(password_bytes, hashed_bytes)


def create_access_token(data: Dict[str, Any]) -> str:
    """
    Crea un token JWT firmado con fecha de expiración.

    Args:
        data (Dict[str, Any]): Payload con los datos identificativos del usuario (ej. 'sub').

    Returns:
        str: Token JWT codificado.
    """
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})

    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)