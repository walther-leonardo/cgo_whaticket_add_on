# PROGRESO.md — Whaticket add-on

Actualizado: 2026-12-22T14:22:28-05:00 (America/Lima). Avance estimado **85%**; falta prueba visual Chrome, no aprobado para operadores.

## Checkout y respaldo comprobados antes de editar

Carpeta: C:\Users\walth\Documents\PythonProjects\cgo_whaticket_add_on.
Rama feature/whaticket-addon. Al inicio de este hito, árbol limpio y HEAD local **2ae036b** (checkpoint de las ocho correcciones anteriores). Remoto consultado con git ls-remote origin refs/heads/feature/whaticket-addon: **4531633eac151768609f921b7e0083c2fbcdabbd**. El commit local 2ae036b todavía NO está publicado según esta consulta. No se hizo pull, reset ni checkout.
Publicado: https://github.com/walther-leonardo/cgo_whaticket_add_on/commit/4531633eac151768609f921b7e0083c2fbcdabbd

## Hitos verificados

- H0/H1: alcance leído; archivos/Python probados en esta carpeta. .env ignorado; credencial solo local. Escritura Git bloqueada previamente al crear refs/heads/codex/local-implementation con git update-ref (cannot lock ref / unable to create directory). No se repitió la escritura ni se solicitaron permisos Git. Cambios actuales quedan para commit/push manual.
- H2/H3: catálogos oficiales /users y /queues consultados solo en lectura: nombres disponibles. /connections responde api_401; se usa Conexión sin nombre disponible, sin inventar nombres ni usar UUID como etiqueta. Responsable/departamento/destino resueltos por catálogo; degradación explícita si faltan permisos/nombres.
- H4 parcial: estados y errores de red en español, confirmación con nombres, guardia contra selección mientras transfiere. Respuestas de validación ya no repiten entradas sensibles. JavaScript probado con DOM/Chrome storage/red simulados en Node. Chrome real accesible, pero su política bloqueó chrome://extensions. No se usó vía alternativa; carga/renderizado/flujo MV3 real pendientes de intervención de Walther.
- H5: **41 pruebas Python + 5 JavaScript pasan**. Autorización, spoof de usuario/departamento, secretos en validación, otro dispositivo/caducidad, conflictos de responsable/estado/departamento, fallos parciales, respuesta ambigua, resuelto sin reapertura, CSV BOM/formulas, retención exacta de 12 meses y nombres/fallback. Node comprueba alta, aprobación simulada, búsqueda/selección/cancelación sin mutación, confirmación, errores y revocación; no se invocan aperturas de pestaña en el entorno simulado.
- H6 previo preservado: pruebas reales operador/admin/no-op y transferencia de resuelto ya realizadas; responsable/departamento/estado iniciales restaurados entonces, con historial irreversible de transferencias y nueva atención por reapertura. NO se repitieron. Una consulta actual estrictamente GET confirmó que esos tres campos siguen iguales al snapshot inicial privado, y verificó nombres del servicio. Sin mutaciones reales en este hito. En espera: solo simulación; no fabricar ese estado por falta de restauración segura.
- H7 parcial: servicio Uvicorn encendido en segundo plano en **127.0.0.1:8765**, sin access log. /health HTTP 200 por 127.0.0.1 y localhost, fuera del sandbox (desde sandbox agotó tiempo). Proceso lanzador observado 33328, servidor observado 23692. No iniciar otra instancia. Logs locales ignorados service.stdout.log y service.stderr.log. Cloudflare: nueva ruta ya añadida por Walther. Dashboard observado: orden 1 cgc -> http://localhost:8501, orden 2 demanda -> http://localhost:8501, orden 3 whaticket-addon -> http://localhost:8765; defaults. cgc y demanda conservan exactamente los destinos observados antes del alta. Desde Chrome real, /health público muestra {"status":"ok"}. Demanda devuelve 502 (Host Error). Comprobación del origen 8501: ningún listener y conexión rechazada WinError 10061; no se inició ni modificó la app ajena. No se atribuye la disponibilidad de cgc a esta configuración. Desde urllib, los tres hosts devolvieron 403/1010 de Cloudflare: se distingue esa restricción del cliente automatizado del resultado obtenido en Chrome.

## Comandos ejecutados y resultados

- .venv\Scripts\python.exe -m pytest -q: 41 passed; un aviso de deprecación Starlette/httpx.
- node --test tests/popup.test.cjs: 5 pass, 0 fail. Pruebas lógicas, no Chrome instalado.
- git diff --check: sin errores (aviso LF/CRLF). compileall y node --check: OK. Revisión de 23 archivos publicables y diff de historial Git local: sin coincidencias del token ni número privado conocidos; .env no versionado. Esta revisión no equivale a una auditoría universal de secretos.
- Consultas GET oficiales y comprobación local /health con red autorizada. No se llamó /transfer, /assign ni /resolve.

## Archivos para revisar antes del commit manual

server/service.py, server/app.py, extension/popup.js, tests/test_addon.py, tests/popup.test.cjs (nuevo), GUIA_OPERACION.md, README.md y PROGRESO.md. No incluir .env, SQLite, CSV, logs ni temporales privados. Las ocho correcciones ya están en el commit local 2ae036b, pero remoto sigue en 4531633. En este hito solo se modificaron PROGRESO.md y GUIA_OPERACION.md; pendientes de commit y push manual.

## Hito actual: puerto/rutas y espera de carga manual Chrome

Verificado sin duplicar ni detener procesos: listener 127.0.0.1:8765 pertenece al PID 23692 (Python315), hijo del lanzador de venv PID 33328. Ambos muestran la misma invocación: -m uvicorn server.app:app --host 127.0.0.1 --port 8765 --no-access-log. Es la instancia existente del proyecto; WinError 10048 al intentar otra es coherente con puerto ocupado. GET local /health: HTTP 200. No se repitieron transferencias ni se tocó ningún chat en este hito; se conserva la evidencia de restauración anterior, sin nueva lectura de estado del chat en esta sesión.

Reejecutado: .venv\Scripts\python.exe -m pytest -q: 41 passed (un aviso Starlette/httpx); node --test tests/popup.test.cjs: 5 pass/0 fail. Aplicación sin cambios de código. Dashboard leído sin editar rutas. Carga/representación MV3 real aún no acreditada: control de chrome://extensions bloqueado previamente; no se repitió ni se intentó rodearlo.

## Próxima acción que requiere intervención

Walther: abrir manualmente chrome://extensions > Modo desarrollador > Cargar descomprimida > carpeta extension de este checkout (o Recargar si ya estaba instalada). Fijar Tomar chat Whaticket, abrir popup, introducir nombre y Solicitar aprobación; comunicar código por el chat privado para aprobación local como admin. Después comprobar búsqueda/selección/cancelación y errores solo con el número autorizado; evitar repetir transferencias reales. Falta validación visual, no reemplazarla por pruebas Node.

Git: revisar PROGRESO.md y GUIA_OPERACION.md, hacer commit manual y push de feature/whaticket-addon; también publicará 2ae036b que está solo local. No se repitieron solicitudes ni operaciones de escritura sobre .git. Servicio queda encendido. La app de demanda en 8501 requiere atención aparte si se desea usarla; no cambiar rutas para ocultar ese fallo. Sin instalación en operadores ni despliegue mini PC.
