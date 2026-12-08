# backend/models/user.py

"""
Módulo de esquemas Pydantic para la validación y serialización de datos de usuario.
Separa los modelos de entrada (peticiones) de los de salida (respuestas) por seguridad.
"""

from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from datetime import datetime

class UserCreate(BaseModel):
    """Esquema para validar los datos recibidos durante el registro de un usuario."""
    username: str = Field(
        ..., 
        min_lenght=3, 
        max_length=50,
        description="Nombre de usuario único en la plataforma"
        )
    email: EmailStr = Field(
        ..., 
        description="Correo electrónico válido del usuario"
    )
    password: str = Field(
        ..., 
        min_length=12,
        description="Contraseña en texto plano (se cifrará antes de almacenarse)"     
        )

class UserLogin(BaseModel):
    """Esquema para validar las credenciales en el inicio de sesión."""
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    """
    Esquema de respuesta pública del usuario.
    Omite intencionadamente el campo 'hashed_password' para no exponerlo en la API.
    """
    id: str
    username: str
    email: EmailStr
    created_at: datetime


class Token(BaseModel):
    """Esquema estándar de respuesta para autenticación mediante JWT (Bearer)."""
    access_token: str
    token_type: str