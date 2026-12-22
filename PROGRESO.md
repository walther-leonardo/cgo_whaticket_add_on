# PROGRESO.md — Whaticket add-on

Actualizado: 2026-12-22T18:43:22-05:00 (America/Lima). Avance estimado **90%**; piloto en equipo de Walther, sin autorización de instalación en operadores.

## Checkout y Git

Carpeta C:\Users\walth\Documents\PythonProjects\cgo_whaticket_add_on. Último commit local observado: **f578683**, checkpoint manual. Árbol limpio al comenzar este hito. No se hizo pull, reset ni checkout. Última consulta remota del hito anterior: feature/whaticket-addon en 4531633; no se volvió a consultar el remoto en esta sesión, por lo que no se afirma que f578683 esté publicado.

Escritura .git bloqueada previamente al crear refs/heads/codex/local-implementation con git update-ref: cannot lock ref / unable to create directory. No se repitieron operaciones ni solicitudes de permiso de escritura Git. Este hito modifica solo PROGRESO.md y GUIA_OPERACION.md, pendientes de commit/push manual.

## Hito actual: instalación aprobada y prueba visual real

- Walther cargó manualmente la extensión 0.1.0 y proporcionó privadamente el código de solicitud. Capturas muestran instalación y pantalla pendiente. Código e identificadores privados NO copiados al repositorio.
- CLI approve ejecutada con rol admin: resultado Aprobado. La CLI consultó el usuario activo contra API oficial. SQLite comprobado: approved, admin, vínculo al usuario autorizado correcto y queue_id NULL (conserva departamento).
- En Chrome real, se abrió exclusivamente el popup instalado desde su botón de barra de herramientas, mediante automatización nativa de Windows. No se usaron controles de chrome://extensions ni se eludió el bloqueo previo de la página de administración.
- Pantalla Instalación aprobada observada. Entrada inválida produjo Introduce un móvil peruano de 9 dígitos. Búsqueda con el número propio autorizado devolvió un chat; responsable y departamento se muestran con nombres, estado En atención. Conexión indica Sin nombre disponible por restricción del catálogo (401), sin inventar nombre.
- Selección mostró contacto, responsable/departamento actuales y destino del admin conservando el departamento actual, con botones Tomar chat y Volver. Se pulsó Volver y se comprobó que desaparece la confirmación. NO se pulsó Tomar chat.
- Inventario de pestañas antes/después: los mismos tres IDs de pestaña, sin apertura nueva. Búsqueda y selección se realizaron sobre el número autorizado; no se tocaron chats de clientes.
- La instalación queda aprobada. Revocación visual real pendiente: no se revocó la instalación recién aprobada para evitar exigir reinstalación. Autorización/revocación del servicio y UI simulada siguen cubiertas por la suite.

## Evidencia acumulada preservada

- Suite última ejecución previa: .venv\Scripts\python.exe -m pytest -q: **41 passed**, aviso Starlette/httpx. node --test tests/popup.test.cjs: **5 pass**, cero fallos. Cubren identidad/queue spoof, pendientes/revocación, snapshot por dispositivo/caducidad, concurrencia, ambiguos/fallos parciales, resueltos, CSV BOM/formulas, retención exacta de 12 meses y nombres. No se repitió la suite en este hito sin cambios de código; sí se realizaron las pruebas reales de interfaz anteriores.
- Transferencias reales abierta/operador/admin/no-op/resuelta verificadas en hitos previos. Responsable/departamento/estado restaurados entonces; historial irreversible de transferencias y reapertura permanece. NO se repitieron transferencias en este hito. La búsqueda actual muestra el mismo responsable/departamento/estado restaurados. Toma/éxito final en Chrome no se prueba para evitar nuevas mutaciones. Chats en espera: solo simulación por falta de restauración segura.
- Servicio existente en 127.0.0.1:8765. Listener previamente identificado PID 23692, hijo del lanzador 33328, Uvicorn de este proyecto. No se inició ni detuvo otro proceso. Evitar iniciar otro Uvicorn (WinError 10048).
- Cloudflare verificado en el hito anterior: whaticket-addon -> http://localhost:8765; /health público mostró status ok en Chrome. cgc y demanda conservan http://localhost:8501 y su orden. Demanda dio 502 y origen 8501 rechazó conexión (sin listener); no se modificó esa aplicación ni se atribuyó su disponibilidad a la nueva ruta. urllib recibió 403/1010 mientras Chrome sí accedió al add-on. No se repitieron estas verificaciones en este hito.
- .env/SQLite/CSV/logs ignorados. Revisión previa de archivos publicables e historial local sin coincidencias del token/número privado conocidos. Este checkpoint no incluye código de solicitud, IDs de instalación ni número de prueba.

## Archivos y próximos pasos

Revisar PROGRESO.md y GUIA_OPERACION.md antes de commit/push manual. Aplicación sin cambios de código en este hito. Aprobación solo en SQLite local ignorada. Siguiente revisión: validar revocación visual con una instalación descartable o decidir cuándo revocar/reinstalar la actual; no hacerlo sin avisar. Revisar permisos connections:view si se desean nombres de conexión; actualmente fallback explícito. Mantener límites de concurrencia ya documentados (sin operación condicional atómica upstream).

Fase local lista para revisión de Walther con las limitaciones anteriores; ninguna instalación en operadores ni despliegue mini PC. No declarar flujo visual de transferencia/revocación completo hasta observarlo.
