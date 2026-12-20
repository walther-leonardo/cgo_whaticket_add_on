# PROGRESO.md — Whaticket add-on

Actualizado: 2026-12-19T12:42:54-05:00 (America/Lima). Avance estimado **80%**; no aprobado aún para operadores.

## Checkout y respaldo comprobados antes de editar

Carpeta: C:\Users\walth\Documents\PythonProjects\cgo_whaticket_add_on.
Rama local feature/whaticket-addon, estado inicial limpio. HEAD local y rama remota coinciden en **4531633eac151768609f921b7e0083c2fbcdabbd**; verificado con git log -1 y git ls-remote origin refs/heads/feature/whaticket-addon. Incluye el checkpoint previo y sus scripts. Se corrige la referencia obsoleta a a9d55a9 y al push pendiente anterior. No se hizo pull, reset ni checkout.
Publicado: https://github.com/walther-leonardo/cgo_whaticket_add_on/commit/4531633eac151768609f921b7e0083c2fbcdabbd

## Hitos verificados

- H0/H1: alcance leído; archivos/Python probados en esta carpeta. .env ignorado; credencial solo local. Escritura Git bloqueada previamente al crear refs/heads/codex/local-implementation con git update-ref (cannot lock ref / unable to create directory). No se repitió la escritura ni se solicitaron permisos Git. Cambios actuales quedan para commit/push manual.
- H2/H3: catálogos oficiales /users y /queues consultados solo en lectura: nombres disponibles. /connections responde api_401; se usa Conexión sin nombre disponible, sin inventar nombres ni usar UUID como etiqueta. Responsable/departamento/destino resueltos por catálogo; degradación explícita si faltan permisos/nombres.
- H4 parcial: estados y errores de red en español, confirmación con nombres, guardia contra selección mientras transfiere. Respuestas de validación ya no repiten entradas sensibles. JavaScript probado con DOM/Chrome storage/red simulados en Node. Chrome real accesible, pero su política bloqueó chrome://extensions. No se usó vía alternativa; carga/renderizado/flujo MV3 real pendientes de intervención de Walther.
- H5: **41 pruebas Python + 5 JavaScript pasan**. Autorización, spoof de usuario/departamento, secretos en validación, otro dispositivo/caducidad, conflictos de responsable/estado/departamento, fallos parciales, respuesta ambigua, resuelto sin reapertura, CSV BOM/formulas, retención exacta de 12 meses y nombres/fallback. Node comprueba alta, aprobación simulada, búsqueda/selección/cancelación sin mutación, confirmación, errores y revocación; no se invocan aperturas de pestaña en el entorno simulado.
- H6 previo preservado: pruebas reales operador/admin/no-op y transferencia de resuelto ya realizadas; responsable/departamento/estado iniciales restaurados entonces, con historial irreversible de transferencias y nueva atención por reapertura. NO se repitieron. Una consulta actual estrictamente GET confirmó que esos tres campos siguen iguales al snapshot inicial privado, y verificó nombres del servicio. Sin mutaciones reales en este hito. En espera: solo simulación; no fabricar ese estado por falta de restauración segura.
- H7 parcial: servicio Uvicorn encendido en segundo plano en **127.0.0.1:8765**, sin access log. /health HTTP 200 por 127.0.0.1 y localhost, fuera del sandbox (desde sandbox agotó tiempo). Proceso lanzador observado 33328, servidor observado 23692. No iniciar otra instancia. Logs locales ignorados service.stdout.log y service.stderr.log. Cloudflare: túnel waltherlabs observado Healthy y dos rutas cgc/demanda; nueva ruta aún no configurada. No se modificó el túnel ni se comprobó aún HTTP remoto de las tres rutas.

## Comandos ejecutados y resultados

- .venv\Scripts\python.exe -m pytest -q: 41 passed; un aviso de deprecación Starlette/httpx.
- node --test tests/popup.test.cjs: 5 pass, 0 fail. Pruebas lógicas, no Chrome instalado.
- git diff --check: sin errores (aviso LF/CRLF). compileall y node --check: OK. Revisión de 23 archivos publicables y diff de historial Git local: sin coincidencias del token ni número privado conocidos; .env no versionado. Esta revisión no equivale a una auditoría universal de secretos.
- Consultas GET oficiales y comprobación local /health con red autorizada. No se llamó /transfer, /assign ni /resolve.

## Archivos para revisar antes del commit manual

server/service.py, server/app.py, extension/popup.js, tests/test_addon.py, tests/popup.test.cjs (nuevo), GUIA_OPERACION.md, README.md y PROGRESO.md. No incluir .env, SQLite, CSV, logs ni temporales privados. Cambios actuales aún sin commit/push; remoto verificado solo hasta 4531633.

## Próxima acción que requiere intervención

Walther añadirá en Cloudflare, túnel waltherlabs > Routes > Add route > Published application, whaticket-addon.waltherlabs.com hacia HTTP localhost:8765 (equivalente probado: 127.0.0.1:8765). No tocar cgc/demanda. Avisar después de guardar para verificar las tres rutas. Luego cargar/recargar extension manualmente en chrome://extensions y completar revisión visual siguiendo GUIA_OPERACION.md. No repetir transferencias reales para demostrar la UI: comprobar búsqueda/selección/cancelación y errores; clic real de transferencia en Chrome queda sin acreditar. Hacer commit/push manual de archivos revisados y confirmar nuevo SHA. Sin instalación en operadores ni despliegue mini PC.
