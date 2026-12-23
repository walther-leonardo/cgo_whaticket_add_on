# PROGRESO.md — Whaticket add-on

Actualizado: 2026-12-23T11:27:01-05:00 (America/Lima). Piloto funcional local comprobado; **95%**, revisión final y respaldo del último checkpoint pendientes. No instalar en operadores todavía.

## Repositorio y Git

C:\Users\walth\Documents\PythonProjects\cgo_whaticket_add_on, rama feature/whaticket-addon. HEAD local comprobado c2bd27c. Remoto coincidía en c2bd27c en consulta del hito anterior; no se repitió la consulta en este hito. Cambios locales: .gitignore, GUIA_OPERACION.md y PROGRESO.md. Sin pull/reset/checkout ni escritura sobre .git. Se conserva el bloqueo previo de git update-ref refs/heads/codex/local-implementation HEAD (cannot lock ref / unable to create directory); sin reintentos ni permisos repetidos.

## Hito cerrado: revocación visual independiente

- Walther dio privadamente el código de otra instalación con etiqueta descartable. SQLite comprobó solicitud pending y original approved/admin antes de actuar. No se publican códigos, credenciales ni identificadores privados.
- CLI approve para la descartable como admin, con validación del usuario activo por API: Aprobado. Popup real del perfil separado de Chrome mostró Instalación aprobada.
- CLI revoke ejecutada SOLO para la instalación descartable: Revocado. Desde el mismo popup, una búsqueda del número propio autorizado mostró **Instalación no autorizada**, sin resultados.
- SQLite final: descartable revoked; original approved/admin, vínculo original intacto. No se revocó ni reinstaló la original. No se hicieron transferencias ni se tocó otro chat en este hito.
- La prueba se realizó con otra instalación en perfil Chrome separado, aunque el nombre de extensión y su ruta/ID sean iguales. La identidad del dispositivo depende del secreto propio de almacenamiento del perfil, no del ID de extensión. La carpeta generada .local-test-extension sigue ignorada, no publicable y no necesaria para repetir la prueba ya cerrada.

## Evidencias acumuladas

- Servicio, SQLite y CLI: altas pendientes, aprobación real operator/admin, revocación independiente, exportación CSV BOM/formulas, retención de 12 meses y permisos/snapshots comprobados. Sin pantalla administrativa ni dependencias nuevas.
- Popup real Chrome: carga manual por Walther, alta, aprobación, error de número inválido, búsqueda exacta, nombres de responsable/departamento/destino, selección, confirmación y cancelación. Toma real autorizada desde el botón mostró Chat asignado y verificado; lectura independiente API confirmó destino/departamento/estado. Luego se restauraron responsable/departamento/estado iniciales y se verificaron por API. Historial de transferencia permanece. No hubo cierre/reapertura en esa última prueba.
- Pruebas anteriores de transferencia de resuelto conservaron closed. Su preparación/reapertura sí dejó historial irreversible; no se afirma restauración histórica total. Nunca se tocaron chats de clientes. El popup no envía mensajes ni usa resolve/assign para tomar un resuelto.
- Sin pestañas nuevas durante el flujo verificado. Datos de token solo servidor/.env; secretos de instalación solo en su perfil, hash en servidor.
- Última suite ejecutada en el hito anterior, sin cambios de código después: .venv\Scripts\python.exe -m pytest -q = **41 passed**, aviso Starlette/httpx; node --test tests/popup.test.cjs = **5 pass/0 fail**. No se repitió innecesariamente en este hito de CLI/configuración/UI. Pruebas reales de aprobación/revocación y estados finales descritas arriba.
- Servicio existente en 127.0.0.1:8765; listener previamente identificado 23692, padre 33328. No se duplicó ni detuvo. Cloudflare verificado antes: whaticket-addon -> localhost:8765, /health público en Chrome con status ok; cgc y demanda conservan localhost:8501 y orden relativo. Demanda estaba en 502 por ausencia de listener 8501; no se atribuyó al add-on ni se modificó esa aplicación. No se repitieron esos chequeos en este hito.

## Límites y revisión antes de otros equipos

- Chats en espera: solo pruebas simuladas, sin fabricar ese estado en el chat propio por falta de restauración segura.
- Catálogo /connections devuelve 401; responsable/departamento/destino tienen nombres mediante /users y /queues, conexión muestra fallback explícito sin inventar nombre. Revisar permiso connections:view si se requieren nombres de conexión.
- Ventana de concurrencia entre lectura y escritura upstream, sin operación condicional atómica oficial. Una instancia/worker local y detección de cambios previos; fallos parciales/ambiguos detienen el flujo y piden revisión.
- Cada operadora debe ser usuario activo con exactamente un departamento. Confirmar por código presencial y catálogo oficial, no por nombre solicitado. Admin se aprueba sin queue-id. Procedimiento completo con marcadores en GUIA_OPERACION.md.
- Mantener laptop/servicio/túnel encendidos, respaldo privado de SQLite y .env; revisar guía y aprobar piloto antes de instalar en operadores. Mini PC fuera de esta fase.

## Próxima acción

Walther revisará .gitignore, GUIA_OPERACION.md y PROGRESO.md y hará commit/push manual del checkpoint. No publicar .env, SQLite, CSV, logs, capturas privadas ni .local-test-extension. Después comprobar SHA remoto antes de afirmar respaldo. Pruebas funcionales acordadas del botón y revocación visual cerradas; queda revisión final de límites y entrega por Walther. No más mutaciones reales necesarias para ese cierre.
