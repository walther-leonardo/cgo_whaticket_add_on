# PROGRESO.md — Whaticket add-on

Actualizado: 2026-12-19T12:11:41-05:00 (America/Lima).

## Último hito verificado


Este checkpoint reemplaza los pendientes de token/prueba real descritos arriba. Avance estimado: **75%**, no aprobado todavía para operadores.

- Push manual confirmado: rama remota `feature/whaticket-addon` apunta a `a9d55a9d4bb6a7a07734b5a651eb5ba14a74c457`, igual al HEAD local y con los 18 archivos del checkpoint. `main`/HEAD remoto sigue en `15b319a`. Consulta real: `git ls-remote origin` con red autorizada. Enlace: https://github.com/walther-leonardo/cgo_whaticket_add_on/commit/a9d55a9d4bb6a7a07734b5a651eb5ba14a74c457
- `.env` confirmado ignorado y no versionado (`git check-ignore .env`, `git ls-files .env`). Cliente acepta también WHATICKET_TOKEN. No se imprimió ni copió el token al repositorio.
- H2: GET /me exitoso y permisos necesarios disponibles. GET /users, /queues y búsqueda exacta real exitosos. Solo un chat del número propio autorizado; no se mutaron chats de clientes.
- H3/H6: alta API y aprobación CLI de dos instalaciones temporales con API real; operador transfiere al departamento permitido; admin toma conservándolo; no-op devuelve already_owned. Después se restauraron responsable/departamento/estado abierto iniciales mediante lectura API. Instalaciones temporales revocadas; SQLite de prueba privado fuera del repositorio.
- Resueltos: cierre temporal con disableFarewell/disableCsat verdaderos verificado; POST /transfer conservó estado closed y cambió responsable. Reapertura al responsable original y restauración de departamento/estado comprobadas. **El historial de transferencias y la nueva atención creada por reapertura permanecen; no hay restauración histórica total.**
- Servicio habilitado para transferir resueltos con verificación estricta del estado final. No utiliza assign para tomar un resuelto. Prueba real directa del adaptador más prueba simulada de la ruta interna; interfaz Chrome aún sin verificar.
- H5: `.venv\Scripts\python.exe -m pytest -q`: **33 passed**, un aviso Starlette/httpx. Incluye alias del token, resuelto conservado y detección de reapertura inesperada. `git diff --check` sin errores (avisos LF/CRLF). Scripts reales se ejecutan explícitamente, no son parte de la suite automática.
- Scripts genéricos agregados: probe_api.py (lecturas), test_authorized_chat.py (operador/admin/restauración), test_resolved_chat.py (cierre/transferencia/reapertura). Reciben datos privados por argumentos/archivo temporal, no contienen número ni IDs reales. No repetirlos sin revisar precondiciones y efectos históricos. Estado privado mínimo guardado en temporal del sistema, sin mensajes ni token.

Archivos tocados en este hito: server/whaticket_client.py, server/service.py, tests/test_addon.py, .env.example, scripts/*, GUIA_OPERACION.md, README.md y PROGRESO.md.

Git: cambios de este hito todavía sin commit/push. Se conserva el bloqueo previamente comprobado de escritura .git (`git update-ref refs/heads/codex/local-implementation HEAD`); no se repitió ni se pidieron permisos Git. El respaldo remoto verificado corresponde al checkpoint anterior a este hito.

Próxima acción: revisar flujo visual en Chrome de Walther y configurar/verificar Cloudflare con su intervención; no instalar en operadores. Prueba real en espera pendiente: no hay ruta documentada para recrear/restaurar ese estado desde el chat inicialmente abierto. La rama remota de implementación ya está respaldada hasta a9d55a9; subir manualmente este nuevo checkpoint cuando corresponda. Mini PC sigue fuera de esta fase.
