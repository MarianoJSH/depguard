/**
 * @fileoverview Componente raíz de DepGuard.
 * Gestiona el ciclo de vida de la sesión del usuario mediante localStorage
 * y controla el acceso entre la vista pública (AuthPage) y el panel privado.
 */

import { useState } from "react";
import { ShieldCheck, LogOut } from "lucide-react";
import AuthPage from "./pages/AuthPage.jsx";
import FileUpload from "./components/FileUpload.jsx";
import ResultsTable from "./components/ResultsTable.jsx";

/** Clave utilizada para persistir el token JWT en el almacenamiento local del navegador */
const TOKEN_STORAGE_KEY = "depguard_jwt_token";

/**
 * Componente raíz de la aplicación React.
 * @returns {JSX.Element}
 */
export default function App() {
  // Inicialización perezosa del estado leyendo el token almacenado si existe
  const [authToken, setAuthToken] = useState(() => localStorage.getItem(TOKEN_STORAGE_KEY));
  const [latestAuditResult, setLatestAuditResult] = useState(null);

  /**
   * Guarda el token JWT tras iniciar sesión y actualiza el estado global.
   * @param {string} newToken
   */
  const handleLoginSuccess = (newToken) => {
    localStorage.setItem(TOKEN_STORAGE_KEY, newToken);
    setAuthToken(newToken);
  };

  /**
   * Elimina la sesión activa y limpia los datos sensibles en memoria.
   */
  const handleLogout = () => {
    localStorage.removeItem(TOKEN_STORAGE_KEY);
    setAuthToken(null);
    setLatestAuditResult(null);
  };

  // Protección de ruta: si no hay token, renderizamos únicamente la pantalla de acceso
  if (!authToken) {
    return <AuthPage onLoginSuccess={handleLoginSuccess} />;
  }

  return (
    <div className="min-h-screen bg-slate-950 text-slate-200">
      {/* Barra de navegación superior */}
      <header className="bg-slate-900 border-b border-slate-800">
        <div className="max-w-5xl mx-auto px-4 py-4 flex items-center justify-between">
          <div className="flex items-center gap-2">
            <ShieldCheck className="w-7 h-7 text-emerald-400" />
            <span className="text-xl font-bold text-white">DepGuard</span>
            <span className="text-xs bg-emerald-500/10 text-emerald-400 border border-emerald-500/30 px-2 py-0.5 rounded-full ml-2">
              MVP v1.0
            </span>
          </div>

          <button
            type="button"
            onClick={handleLogout}
            className="flex items-center gap-2 text-sm text-slate-400 hover:text-white transition cursor-pointer"
          >
            <LogOut className="w-4 h-4" />
            Cerrar sesión
          </button>
        </div>
      </header>

      {/* Área principal de trabajo */}
      <main className="max-w-5xl mx-auto px-4 py-8">
        <FileUpload
          token={authToken}
          onAuditComplete={(report) => setLatestAuditResult(report)}
        />
        <ResultsTable auditResult={latestAuditResult} />
      </main>
    </div>
  );
}