# backend/routes/auth.py

"""
Controlador de rutas (Endpoints) para la autenticación de usuarios en DepGuard.
Gestiona el alta de nuevos usuarios y la emisión de tokens de sesión.
"""

from datetime import datetime, timezone
from fastapi import APIRouter, HTTPException, status

from database import database
from models.user import Token, UserCreate, UserLogin, UserResponse
from services.security import create_access_token, hash_password, verify_password

# Definimos el enrutador con prefijo /auth para agrupar los endpoints en Swagger
router = APIRouter(prefix="/auth", tags=["Autenticación"])

# Referencia a la colección 'users' en MongoDB
users_collection = database["users"]

@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Registrar un nuevo usuario"
)

async def register(user_data: UserCreate) -> UserResponse:
    """
    Registra un nuevo usuario en el sistema verificando que ni el correo
    ni el nombre de usuario existan previamente.
    """

    # 1. Validación de unicidad en la base de datos
    existing_user = await users_collection.find_one({
        "$or": [
            {"email": user_data.email},
            {"username": user_data.username}
        ]
    })

    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El correo electrónico o el nombre de usuario ya están registrados."
        )

    # 2. Preparación del documento a insertar (nunca guardar password en texto plano)
    new_user_doc = {
        "username": user_data.username,
        "email": user_data.email,
        "hashed_password": hash_password(user_data.password),
        "created_at": datetime.now(timezone.utc)
    }

    # 3. Inserción asíncrona en MongoDB
    result = await users_collection.insert_one(new_user_doc)

    # 4. Devolución del esquema de respuesta seguro
    return UserResponse(
        id=str(result.inserted_id),
        username=new_user_doc["username"],
        email=new_user_doc["email"],
        created_at=new_user_doc["created_at"]
    )

@router.post(
    "/login",
    response_model=Token,
    summary="Iniciar sesión y obtener token JWT"
)

async def login(credentials: UserLogin) -> Token:
    """
    Autentica a un usuario mediante email y contraseña.
    Si son válidos, devuelve un token JWT de tipo Bearer.
    """

    # 1. Búsqueda del usuario por correo electrónico
    user = await users_collection.find_one({"email": credentials.email})

    # 2. Verificación de existencia y coincidencia de contraseña.
    # Nota de seguridad: Se devuelve un mensaje genérico para evitar enumeración de usuarios.
    if not user or not verify_password(credentials.password, user["hashed_password"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Credenciales de acceso incorrectas.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # 3. Generación del payload y firma del token JWT
    token_payload = {
        "sub": str(user["_id"]),
        "email": user["email"]
    }
    access_token = create_access_token(data=token_payload)

    return Token(access_token=access_token, token_type="bearer")