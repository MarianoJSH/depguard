backend/
├── venv/                  # Entorno virtual
├── .env                   # Variables de entorno
├── requirements.txt       # Dependencias
├── main.py                # Punto de entrada de la app y registro de rutas
├── database.py            # Conexión a MongoDB
│
├── models/                # Esquemas de validación (Pydantic)
│   ├── __init__.py
│   ├── user.py            # Modelos para registro, login y respuesta de usuario
│   └── audit.py           # Modelos para auditorías y vulnerabilidades
│
├── routes/                # Endpoints organizados por funcionalidad (APIRouter)
│   ├── __init__.py
│   ├── auth.py            # Rutas de /register y /login
│   └── audit.py           # Ruta para subir package.json y analizar con OSV.dev
│
├── services/              # Lógica de negocio y conexiones externas
│   ├── __init__.py
│   ├── security.py        # Hasheo de contraseñas (bcrypt) y generación de JWT
│   ├── sanitizer.py       # Validación y sanitización del package.json
│   └── osv_service.py     # Peticiones asíncronas a la API de OSV.dev
│
└── utils/                 # Funciones auxiliares y dependencias (ej. get_current_user)
    └── __init__.py