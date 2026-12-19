# PROGRESO.md — Whaticket add-on

Actualizado: 2026-12-19 (America/Lima). Avance estimado: 60% del alcance total; primera implementación local, NO entrega aprobada.

## Hitos y evidencia

| Hito | Estado | Evidencia |
| --- | --- | --- |
| H0 Alcance | Completo | INSTRUCCIONES_WORK_MODE.md |
| H1 Entorno | Verificado con bloqueo Git | Escritura/lectura/borrado de archivo temporal OK; Python 3.15.2; unittest de humo OK; venv y dependencias instaladas; red autorizada OK |
| H2 Contrato | Parcial | OpenAPI oficial descargado; falta GET /me con token y permisos reales |
| H3 Servicio, aprobación y auditoría | Implementado, pruebas parciales | FastAPI, SQLite, hash de credencial, confirmación ligada a dispositivo, CLI, CSV; pruebas simuladas |
| H4 Popup | Implementado, sin prueba Chrome | MV3 sin tabs/contenido; alta, consulta, búsqueda, selección y confirmación |
| H5 Pruebas simuladas | 31 pasan, cobertura parcial | pytest: lógica, API local, persistencia, revocación, paginación, ambigüedad, fallo de segunda mutación, CSV/retención |
| H6 Prueba real/restauración | Pendiente | Sin token/número/IDs proporcionados en esta ejecución; ninguna mutación real |
| H7 Guía/piloto/revisión | Parcial | GUIA_OPERACION.md; puerto 8765 libre; GET local /health 200; servidor de prueba detenido |

## Capacidades comprobadas por separado

- Archivos: temporal creado, leído y eliminado; implementación escrita en esta carpeta.
- Python/pruebas: `python --version`; unittest de humo; `.venv\Scripts\python.exe -m pytest -q`: **31 passed**, un aviso de deprecación Starlette/httpx. No pytest en intérprete global; sí en .venv.
- Red: sandbox devolvió DNS getaddrinfo failed. Con autorización, Invoke-WebRequest descargó OpenAPI y `git ls-remote origin HEAD` confirmó HEAD remoto `15b319aca1832586bc686eb935dbb7a9a4451ee8`. Dependencias instaladas con autorización de red.
- Git escritura: `git update-ref refs/heads/codex/local-implementation HEAD` falló: `cannot lock ref ... unable to create directory for .git/refs/heads/codex/local-implementation`. Sin reintentos/solicitudes de permisos para .git. No rama nueva ni commit ni push.

## Hecho y decisiones

- Contrato oficial: POST /tickets/{id}/transfer con userId y queueId; POST /assign solo userId y cambia pendiente a abierto. Cambio de departamento para pendiente requiere segunda mutación. Se informa fallo parcial y se detiene si algo no se verifica; sin compensación automática.
- Resueltos deshabilitados: no garantizado conservar estado; /assign reabre. Prueba real pendiente, sin restauración ejecutada.
- Búsqueda exacta, cursor, máximo tres, prioridad activos. El contrato no entrega nombre de conexión/responsable en Ticket: se muestran identificadores disponibles, sin inventar nombres.
- Confirmaciones por dispositivo, cinco minutos, consumo previo a mutación y relectura. Una instancia/worker; bloqueo local entre tomas, sin garantía atómica frente a cambios externos en Whaticket.
- `.env`, SQLite, CSV y entorno ignorados. No credenciales reales ni datos de clientes en fixtures. Token no proporcionado ni inspeccionado.

## Archivos y validación

Nuevos: server/*.py, extension/*, tests/test_addon.py, requirements.txt, .env.example, .gitignore, GUIA_OPERACION.md y openapi.json oficial. README y PROGRESO actualizados.
`python -m server.cli --help` con intérprete .venv: OK. `git diff --check`: OK para cambios rastreados. Arranque real subprocess Uvicorn, /health HTTP 200, cierre verificado; no prueba upstream ni Chrome.

## Git / respaldo

Último commit local comprobado: `15b319a` (checkpoint inicial). Remoto coincide en consulta inicial. Todos los archivos nuevos y cambios de implementación permanecen sin commit, sin respaldo remoto confirmado. La operación bloqueada fue creación de referencia de rama, no se intentó commit/push después.

## Bloqueos y próxima acción

Solicitados privadamente en el chat: ruta local del token, número de prueba autorizado y usuarios/IDs. Esperar esos datos para GET /me, prueba controlada y restauración. Completar pruebas de interfaz Chrome, aprobación CLI con API real, errores upstream de esquema y revisión final. Configurar Cloudflare manualmente solo con servicio listo; no se verificaron hostname nuevo ni las rutas existentes.
No se instaló en operadores ni se desplegó mini PC. Próximo hito: validar credencial/permisos y ejecutar piloto únicamente en equipo de Walther. Releer este checkpoint antes de continuar.
