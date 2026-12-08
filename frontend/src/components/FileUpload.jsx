/**
 * @fileoverview Componente encargado de la selección, validación previa en cliente
 * y subida del archivo package.json hacia el endpoint de auditoría.
 */

import { useState } from "react";
import { UploadCloud, FileCode, AlertCircle } from "lucide-react";
import { uploadPackageJson } from "../api/client";

/** Tamaño máximo permitido en cliente (500 KB) como primera barrera defensiva */
const MAX_FILE_SIZE_BYTES = 500 * 1024;

/**
 * Zona interactiva de carga de archivos de dependencias.
 *
 * @param {Object} props
 * @param {string} props.token - Token JWT necesario para autorizar la subida.
 * @param {function(Object): void} props.onAuditComplete - Callback que recibe el resultado JSON de la auditoría.
 * @returns {JSX.Element}
 */
export default function FileUpload({ token, onAuditComplete }) {
  const [selectedFile, setSelectedFile] = useState(null);
  const [isUploading, setIsUploading] = useState(false);
  const [errorMessage, setErrorMessage] = useState("");

  /**
   * Valida en el navegador que el archivo seleccionado sea estrictamente un package.json
   * y no supere el límite de tamaño antes de realizar tráfico de red.
   *
   * @param {React.ChangeEvent<HTMLInputElement>} event
   */
  const handleFileSelection = (event) => {
    const file = event.target.files?.[0];
    setErrorMessage("");

    if (!file) return;

    // Primera capa de validación (la validación definitiva reside en el backend)
    if (file.name !== "package.json") {
      setErrorMessage("Por seguridad, solo se admiten archivos llamados exactamente 'package.json'.");
      setSelectedFile(null);
      return;
    }

    if (file.size > MAX_FILE_SIZE_BYTES) {
      setErrorMessage("El archivo supera el tamaño máximo permitido (500 KB).");
      setSelectedFile(null);
      return;
    }

    setSelectedFile(file);
  };

  /**
   * Envía el archivo validado al servidor y notifica al componente padre cuando termina.
   */
  const handleUploadSubmit = async () => {
    if (!selectedFile) return;

    setIsUploading(true);
    setErrorMessage("");

    try {
      const auditReport = await uploadPackageJson(selectedFile, token);
      onAuditComplete(auditReport);
    } catch (error) {
      setErrorMessage(error.message);
    } finally {
      setIsUploading(false);
    }
  };

  return (
    <section className="bg-slate-900 border border-slate-800 rounded-xl p-6">
      <h2 className="text-lg font-semibold text-white mb-2">
        Nueva Auditoría de Dependencias
      </h2>
      <p className="text-slate-400 text-sm mb-4">
        Sube tu archivo <code className="text-emerald-400">package.json</code> para analizar sus librerías
        contra la base de datos de vulnerabilidades OSV.dev.
      </p>

      {/* Área de selección de fichero */}
      <div className="border-2 border-dashed border-slate-700 rounded-xl p-8 text-center hover:border-emerald-500/50 transition">
        <UploadCloud className="w-12 h-12 text-slate-500 mx-auto mb-3" />
        <label className="cursor-pointer inline-block">
          <span className="bg-slate-800 hover:bg-slate-700 text-white px-4 py-2 rounded-lg text-sm font-medium transition">
            Seleccionar package.json
          </span>
          <input
            type="file"
            accept=".json,application/json"
            onChange={handleFileSelection}
            className="hidden"
          />
        </label>

        {/* Indicador visual del archivo cargado en memoria */}
        {selectedFile && (
          <div className="mt-4 flex items-center justify-center gap-2 text-emerald-400 text-sm">
            <FileCode className="w-4 h-4" />
            <span>
              {selectedFile.name} ({(selectedFile.size / 1024).toFixed(2)} KB)
            </span>
          </div>
        )}
      </div>

      {/* Mensaje de error de validación o de red */}
      {errorMessage && (
        <div
          role="alert"
          className="mt-4 flex items-center gap-2 bg-red-500/10 border border-red-500/50 text-red-400 text-sm p-3 rounded-lg"
        >
          <AlertCircle className="w-4 h-4 shrink-0" />
          <span>{errorMessage}</span>
        </div>
      )}

      {/* Botón de acción principal */}
      <div className="mt-4 flex justify-end">
        <button
          type="button"
          onClick={handleUploadSubmit}
          disabled={!selectedFile || isUploading}
          className="bg-emerald-600 hover:bg-emerald-500 disabled:bg-slate-800 disabled:text-slate-500 text-white font-medium px-6 py-2.5 rounded-lg transition cursor-pointer disabled:cursor-not-allowed"
        >
          {isUploading ? "Analizando con OSV.dev..." : "Ejecutar Auditoría"}
        </button>
      </div>
    </section>
  );
}