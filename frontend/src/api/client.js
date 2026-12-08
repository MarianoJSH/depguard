/**
 * @fileoverview Cliente HTTP centralizado para la comunicación con la API REST de DepGuard (FastAPI).
 * Encapsula las peticiones de autenticación y envío de archivos de dependencias,
 * estandarizando el manejo de errores y cabeceras de autorización.
 */

const API_BASE_URL = "http://localhost:8000";

/**
 * Registra un nuevo usuario en la plataforma.
 *
 * @param {string} username - Nombre de usuario único elegido.
 * @param {string} email - Correo electrónico válido del usuario.
 * @param {string} password - Contraseña en texto plano (se cifrará con bcrypt en el servidor).
 * @returns {Promise<Object>} Datos públicos del usuario recién creado.
 * @throws {Error} Si el usuario/correo ya existen o los datos no superan la validación de Pydantic.
 */

export async function registerUser(username, email, password) {
  const response = await fetch(`${API_BASE_URL}/auth/register`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({ username, email, password }),
  });

  if (!response.ok) {
    const errorData = await response.json().catch(() => ({}));
    throw new Error(errorData.detail || "No se pudo completar el registro de usuario.");
  }

  return response.json();
}

/**
 * Autentica a un usuario existente mediante JSON (email y contraseña) y obtiene su JWT.
 *
 * @param {string} email - Correo electrónico registrado del usuario.
 * @param {string} password - Contraseña del usuario.
 * @returns {Promise<{access_token: string, token_type: string}>} Objeto con el token JWT Bearer.
 * @throws {Error} Si las credenciales son inválidas (HTTP 401).
 */
export async function loginUser(email, password) {
  const response = await fetch(`${API_BASE_URL}/auth/login`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({ email, password }),
  });

  if (!response.ok) {
    const errorData = await response.json().catch(() => ({}));
    const detail = Array.isArray(errorData.detail)
      ? errorData.detail[0]?.msg
      : errorData.detail;
    throw new Error(detail || "Credenciales incorrectas.");
  }

  return response.json();
}

/**
 * Envía un archivo package.json al backend para su sanitización y análisis frente a OSV.dev.
 *
 * @param {File} file - Objeto File proveniente del input HTML.
 * @param {string} token - Token JWT activo del usuario autenticado.
 * @returns {Promise<Object>} Reporte de auditoría generado y persistido en MongoDB.
 * @throws {Error} Si el archivo es rechazado por el sanitizador o falla la consulta externa.
 */

export async function uploadPackageJson(file, token) {
  const formData = new FormData();
  formData.append("file", file);

  const response = await fetch(`${API_BASE_URL}/audits/scan`, {
    method: "POST",
    headers: {
      // No se establece Content-Type manualmente; el navegador añade el boundary de multipart/form-data
      Authorization: `Bearer ${token}`,
    },
    body: formData,
  });

  if (!response.ok) {
    const errorData = await response.json().catch(() => ({}));
    throw new Error(errorData.detail || "Error al procesar el archivo de dependencias.");
  }

  return response.json();
}
