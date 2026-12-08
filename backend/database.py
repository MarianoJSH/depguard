# Archivo de configuración de la base de datos
# Pensado para conectar a MongoDB
# Se hace uso de Motor para establecer los parámetros que permitirán conectar con la BBDD

import os
from motor.motor_asyncio import AsyncIOMotorClient
from dotenv import load_dotenv

load_dotenv()

MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017/")
DATABASE_NAME = os.getenv("DATABASE_NAME", "depguard_db")

client = AsyncIOMotorClient(MONGO_URI)
database = client[DATABASE_NAME]