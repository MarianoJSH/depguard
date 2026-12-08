/**
 * @fileoverview Vista de autenticación unificada (Login y Registro).
 * Gestiona el estado local del formulario, alterna entre ambos modos
 * y persiste el token JWT tras una autenticación exitosa.
 */

import { useState } from "react";
import { ShieldCheck, Lock, User, Mail } from "lucide-react";
import { loginUser, registerUser } from "../api/client";

/**
 * Componente de página para el acceso de usuarios.
 *
 * @param {Object} props
 * @param {function(string): void} props.onLoginSuccess - Callback ejecutado al recibir un JWT válido.
 * @returns {JSX.Element}
 */
export default function AuthPage({ onLoginSuccess }) {
  // Controla si el formulario se muestra en modo Login (true) o Registro (false)
  const [isLoginMode, setIsLoginMode] = useState(true);

  // Estados controlados de los campos del formulario
  const [username, setUsername] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");

  // Estados de retroalimentación visual (carga y mensajes de error)
  const [errorMessage, setErrorMessage] = useState("");
  const [isLoading, setIsLoading] = useState(false);

  /**
   * Procesa el envío del formulario ejecutando el flujo de login o registro + autologin.
   * @param {Event} event
   */
  const handleFormSubmit = async (event) => {
    event.preventDefault();
    setErrorMessage("");
    setIsLoading(true);

    try {
      if (!isLoginMode) {
        // Si es un usuario nuevo, primero creamos su cuenta en MongoDB
        await registerUser(username, email, password);
      }

      // Iniciamos sesión para obtener el token JWT y entrar directamente al panel
      const authData = await loginUser(email, password);
      onLoginSuccess(authData.access_token);
    } catch (error) {
      setErrorMessage(error.message);
    } finally {
      setIsLoading(false);
    }
  };

  /**
   * Alterna entre vista de inicio de sesión y registro limpiando errores previos.
   */
  const toggleAuthMode = () => {
    setIsLoginMode((prevMode) => !prevMode);
    setErrorMessage("");
  };

  let submitButtonLabel;
  if (isLoading) {
    submitButtonLabel = "Procesando...";
  } else if (isLoginMode) {
    submitButtonLabel = "Iniciar sesión";
  } else {
    submitButtonLabel = "Crear cuenta";
  }

  return (
    <div className="min-h-screen bg-slate-950 flex items-center justify-center p-4">
      <div className="max-w-md w-full bg-slate-900 border border-slate-800 rounded-xl p-8 shadow-2xl">
        {/* Cabecera con identidad visual de DepGuard */}
        <div className="flex flex-col items-center mb-6">
          <div className="bg-emerald-500/10 p-3 rounded-full mb-3">
            <ShieldCheck className="w-10 h-10 text-emerald-400" />
          </div>
          <h1 className="text-2xl font-bold text-white">DepGuard</h1>
          <p className="text-slate-400 text-sm mt-1">
            Auditoría de Seguridad en Dependencias (SCA)
          </p>
        </div>

        {/* Alerta de error proveniente de la API o validación */}
        {errorMessage && (
          <div
            role="alert"
            className="bg-red-500/10 border border-red-500/50 text-red-400 text-sm p-3 rounded-lg mb-4"
          >
            {errorMessage}
          </div>
        )}

        <form onSubmit={handleFormSubmit} className="space-y-4">
          {/* Campo: Nombre de usuario */}
          {!isLoginMode && (
          <div>
            <label htmlFor="username" className="block text-sm font-medium text-slate-300 mb-1">
              Usuario
            </label>
            <div className="relative">
              <User className="w-5 h-5 text-slate-500 absolute left-3 top-2.5" />
              <input
                id="username"
                type="text"
                required
                minLength={3}
                value={username}
                onChange={(e) => setUsername(e.target.value)}
                className="w-full bg-slate-950 border border-slate-800 text-white rounded-lg pl-10 pr-4 py-2 focus:outline-none focus:border-emerald-500"
                placeholder="mariano_dev"
              />
            </div>
          </div>
          )}

          {/* Campo: Correo electrónico */}
            <div>
              <label htmlFor="email" className="block text-sm font-medium text-slate-300 mb-1">
                Correo electrónico
              </label>
              <div className="relative">
                <Mail className="w-5 h-5 text-slate-500 absolute left-3 top-2.5" />
                <input
                  id="email"
                  type="email"
                  required
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  className="w-full bg-slate-950 border border-slate-800 text-white rounded-lg pl-10 pr-4 py-2 focus:outline-none focus:border-emerald-500"
                  placeholder="mariano@depguard.com"
                />
              </div>
            </div>

          {/* Campo: Contraseña */}
          <div>
            <label htmlFor="password" className="block text-sm font-medium text-slate-300 mb-1">
              Contraseña
            </label>
            <div className="relative">
              <Lock className="w-5 h-5 text-slate-500 absolute left-3 top-2.5" />
              <input
                id="password"
                type="password"
                required
                minLength={6}
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                className="w-full bg-slate-950 border border-slate-800 text-white rounded-lg pl-10 pr-4 py-2 focus:outline-none focus:border-emerald-500"
                placeholder="••••••••"
              />
            </div>
          </div>

          <button
            type="submit"
            disabled={isLoading}
            className="w-full bg-emerald-600 hover:bg-emerald-500 text-white font-semibold py-2.5 rounded-lg transition disabled:opacity-50 cursor-pointer"
          >
            {submitButtonLabel}
          </button>
        </form>

        {/* Selector inferior para cambiar entre Login y Registro */}
        <div className="mt-6 text-center">
          <button
            type="button"
            onClick={toggleAuthMode}
            className="text-sm text-emerald-400 hover:underline cursor-pointer"
          >
            {isLoginMode
              ? "¿No tienes cuenta? Regístrate aquí"
              : "¿Ya tienes cuenta? Inicia sesión"}
          </button>
        </div>
      </div>
    </div>
  );
}