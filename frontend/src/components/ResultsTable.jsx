/**
 * @fileoverview Componente de presentación encargado de renderizar el reporte
 * de vulnerabilidades devuelto por el backend tras consultar OSV.dev.
 */

import { ShieldAlert, CheckCircle2 } from "lucide-react";

/**
 * Determina las clases CSS de Tailwind correspondientes al nivel de severidad CVSS/OSV.
 *
 * @param {string} severity - Nivel de severidad reportado (ej. CRITICAL, HIGH, MODERATE, LOW).
 * @returns {string} Clases de color de fondo, texto y borde.
 */
function getSeverityBadgeStyles(severity) {
  const normalizedSeverity = (severity || "UNKNOWN").toUpperCase();

  if (normalizedSeverity.includes("CRITICAL") || normalizedSeverity.includes("HIGH")) {
    return "bg-red-500/10 text-red-400 border-red-500/30";
  }
  if (normalizedSeverity.includes("MODERATE") || normalizedSeverity.includes("MEDIUM")) {
    return "bg-amber-500/10 text-amber-400 border-amber-500/30";
  }
  return "bg-blue-500/10 text-blue-400 border-blue-500/30";
}

/**
 * Tabla de resultados de una auditoría SCA.
 *
 * @param {Object} props
 * @param {Object|null} props.auditResult - Objeto de respuesta de /audits/scan.
 * @returns {JSX.Element|null}
 */
export default function ResultsTable({ auditResult }) {
  // No renderiza nada hasta que el usuario haya ejecutado al menos un análisis
  if (!auditResult) return null;

  const {
    filename,
    dependencies_scanned = [],
    vulnerabilities_found = [],
  } = auditResult;

  return (
    <section className="bg-slate-900 border border-slate-800 rounded-xl p-6 mt-6">
      {/* Resumen numérico de la auditoría */}
      <div className="flex flex-wrap items-center justify-between gap-4 mb-6">
        <div>
          <h3 className="text-lg font-semibold text-white">
            Resultados del Análisis: <span className="text-emerald-400">{filename}</span>
          </h3>
          <p className="text-sm text-slate-400 mt-1">
            Dependencias analizadas: <strong className="text-slate-200">{dependencies_scanned.length}</strong>{" "}
            | Vulnerabilidades detectadas: <strong className="text-slate-200">{vulnerabilities_found.length}</strong>
          </p>
        </div>
      </div>

      {/* Estado vacío seguro vs Tabla de vulnerabilidades */}
      {vulnerabilities_found.length === 0 ? (
        <div className="bg-emerald-500/10 border border-emerald-500/30 rounded-lg p-6 text-center">
          <CheckCircle2 className="w-10 h-10 text-emerald-400 mx-auto mb-2" />
          <p className="text-emerald-300 font-medium">
            ¡Excelente! No se encontraron vulnerabilidades conocidas en estas dependencias.
          </p>
        </div>
      ) : (
        <div className="overflow-x-auto">
          <table className="w-full text-left border-collapse">
            <thead>
              <tr className="border-b border-slate-800 text-slate-400 text-xs uppercase tracking-wider">
                <th className="py-3 px-4">Paquete</th>
                <th className="py-3 px-4">ID Vulnerabilidad</th>
                <th className="py-3 px-4">Severidad</th>
                <th className="py-3 px-4">Descripción</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800 text-sm">
              {vulnerabilities_found.map((vuln, index) => (
                <tr
                  key={`${vuln.vulnerability_id}-${index}`}
                  className="hover:bg-slate-800/40 transition"
                >
                  <td className="py-3 px-4 font-mono text-emerald-400 font-medium">
                    {vuln.dependency}
                  </td>
                  <td className="py-3 px-4 font-mono text-slate-300">
                    <span className="inline-flex items-center gap-1.5">
                      <ShieldAlert className="w-4 h-4 text-red-400 shrink-0" />
                      {vuln.vulnerability_id}
                    </span>
                  </td>
                  <td className="py-3 px-4">
                    <span
                      className={`px-2.5 py-1 rounded-full text-xs font-medium border ${getSeverityBadgeStyles(
                        vuln.severity
                      )}`}
                    >
                      {vuln.severity || "Media"}
                    </span>
                  </td>
                  <td className="py-3 px-4 text-slate-300">
                    {vuln.summary || "Sin descripción detallada disponible en OSV."}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </section>
  );
}