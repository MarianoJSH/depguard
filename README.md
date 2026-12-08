# 🛡️ DepGuard — Gestor Web de Auditoría de Vulnerabilidades en Dependencias (SCA)

**DepGuard** es una aplicación web orientada a la seguridad en el desarrollo de software (*Software Composition Analysis* o SCA) 
que permite a desarrolladores y equipos de IT analizar los ficheros de dependencias de sus proyectos antes de pasar a producción para 
detectar vulnerabilidades conocidas (CVEs) en tiempo real.

> **Proyecto Intermodular / TFG — 2º Desarrollo de Aplicaciones Web (DAW)**  
> **Autor:** Mariano José Suárez Hidalgo

---

## Funcionalidades Principales (Incremento 1 - MVP)

* **Autenticación Segura:** Registro e inicio de sesión de usuarios con contraseñas cifradas y protección de rutas mediante tokens **JWT (Bearer)**.
* **Sanitización de Dependencias:** Procesamiento y validación de archivos `package.json` mediante filtrado por lista blanca antes de su análisis.
* **Detección en Tiempo Real:** Integración asíncrona con la API pública de **[OSV.dev](https://osv.dev/)** (*Open Source Vulnerabilities*) para identificar
* fallos de seguridad conocidos (identificadores GHSA/CVE).
* **Persistencia e Informes:** Almacenamiento de usuarios y reportes de auditoría en **MongoDB** y visualización detallada en una interfaz web oscura.

---

## Stack Tecnológico

* **Frontend:** React (Vite), TailwindCSS, Lucide Icons
* **Backend:** Python 3, FastAPI, Uvicorn, Pydantic, HTTPX, Passlib & PyJWT
* **Base de Datos:** MongoDB (driver asíncrono Motor)
* **Fuente de Vulnerabilidades:** API de OSV.dev

---

## 📁 Estructura del Proyecto

```text
depguard/
├── backend/
│   ├── models/         # Esquemas Pydantic para usuarios y auditorías
│   ├── routes/         # Endpoints de autenticación (/auth) y escaneo (/audit)
│   ├── services/       # Lógica de seguridad JWT, sanitización y cliente OSV.dev
│   ├── database.py     # Conexión asíncrona a MongoDB con Motor
│   ├── main.py         # Punto de entrada de FastAPI y configuración CORS
│   └── requirements.txt
└── frontend/
    ├── src/
    │   ├── api/        # Cliente HTTP para comunicación con FastAPI
    │   ├── components/ # Carga de archivos y tabla de resultados
    │   ├── pages/      # Vistas de autenticación y panel principal
    │   └── App.jsx
    └── package.json
```
---

## ⚙️ Instalación y Puesta en Marcha

### 1. Requisitos previos
* Python 3.10+
* Node.js 18+
* Instancia local de MongoDB ejecutándose en `mongodb://localhost:27017/`

### 2. Configurar el Backend
```bash
cd backend
python -m venv venv

# Activar entorno virtual (Windows)
venv\Scripts\activate
# Activar entorno virtual (macOS / Linux)
source venv/bin/activate

pip install -r requirements.txt
```

Crea un archivo `.env` dentro de `backend/` con las siguientes variables:
```env
MONGO_URI=mongodb://localhost:27017/
DATABASE_NAME=depguard_db
SECRET_KEY=tu_clave_secreta_super_segura
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

Arranca el servidor:
```bash
uvicorn main:app --reload
```
La documentación interactiva de la API estará disponible en `http://127.0.0.1:8000/docs`.

### 3. Configurar el Frontend
En una nueva terminal:
```bash
cd frontend
npm install
npm run dev
```
Abre la aplicación en `http://localhost:5173`

---

## 🗺️ Próximos Pasos (Roadmap)
* Soporte para análisis de dependencias de Python (`requirements.txt`).
* Historial persistente de auditorías consultable y gestionable desde el panel web (CRUD completo).
* Filtrado y ordenación de vulnerabilidades por nivel de severidad (CVSS).
