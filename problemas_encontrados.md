# Problemas encontrados y soluciones aplicadas

## Registro de incidencias

### 1. Problema al import la "fastapi" en sanitizer.py
- Fecha: [17/11/2026]
- Descripción:
  - El archivo sanitizer.py me mostró el mensaje de error: "Hint: "status" is not accessed" "(import) status: Any" en el import de fastapi.
- Causa:
  - VS Code está usando el interprete global de Python, en vez de usar el interprete del entorno virtual "venv" donde instalé fastapi.
- Solución aplicada:
  - Tuve que ejecutar la Paleta de Comandos, ejecutar el comando "Python: Select Interpreter" y marcar la ruta en la carpeta "backend", dentro de "venv" y "Scripts" del archivo "python.exe".
- Resultado:
  - Se resolvió el error que me estaba generando VS Code.
- Evidencias / notas:
  - Comando para cambiar interprete de Python: Python: Select Interpreter

### 2. [Título del problema]
- Fecha: [dd/mm/yyyy]
- Descripción:
  - [Explica brevemente qué ocurrió, qué comportamiento inesperado apareció o qué error apareció.]
- Causa:
  - [Indica la causa raíz o lo que provocó el problema.]
- Solución aplicada:
  - [Describe la solución que implementaste o la corrección que aplicaste.]
- Resultado:
  - [Explica si se resolvió, si quedó pendiente o si se necesita revisión posterior.]
- Evidencias / notas:
  - [Añade logs, capturas, enlaces, comandos o referencias relevantes.]

## Plantilla rápida para reutilizar

### [Título del problema]
- Fecha: [dd/mm/yyyy]
- Descripción:
  - [Qué ocurrió]
- Causa:
  - [Por qué ocurrió]
- Solución aplicada:
  - [Cómo se corrigió]
- Resultado:
  - [Estado final]
- Evidencias / notas:
  - [Detalles adicionales]

## Checklist para cada problema
- [ ] He descrito claramente el problema.
- [ ] He identificado la causa raíz.
- [ ] He documentado la solución aplicada.
- [ ] He indicado el resultado final.
- [ ] He añadido evidencias o enlaces útiles.
