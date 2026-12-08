## Colección de Auditorías / Análisis (audits)

Para la Entrega 1, aunque el CRUD completo de proyectos se abordará en la Entrega 2, necesitamos almacenar temporalmente o vincular los resultados del análisis de dependencias subidas (como el package.json) contra la API de OSV.dev.

**_id**: ObjectId (Identificador único de la auditoría).

**user_id**: ObjectId (Referencia al usuario users que realizó la auditoría).

**filename**: String (Nombre del archivo analizado, ej. package.json).

**dependencies_scanned**: Array de objetos (Lista de librerías detectadas con su nombre y versión).

**vulnerabilities_found**: Array de objetos (Resultado devuelto por OSV.dev con las vulnerabilidades detectadas, CVEs, severidad y versiones afectadas).

**created_at**: Timestamp / Datetime (Fecha en la que se ejecutó el análisis).