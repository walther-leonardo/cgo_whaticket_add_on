# Guía de operación — piloto pendiente de validación real

Repositorio local: `C:\Users\walth\Documents\PythonProjects\cgo_whaticket_add_on`.
No instalar en equipos de operadores todavía. Servicio probado con API simulada y con un chat real propio autorizado. Interfaz Chrome y Cloudflare pendientes.

## Arranque en PowerShell

```powershell
Set-Location C:\Users\walth\Documents\PythonProjects\cgo_whaticket_add_on
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
notepad .env
.venv\Scripts\python.exe -m server.cli check-api
.venv\Scripts\python.exe -m server.app
```

El entorno `.venv` ya fue creado en esta sesión; no es necesario recrearlo. Python usado: 3.15.2. Los comandos utilizan el ejecutable explícito y no necesitan activar el entorno. Opcional: `.venv\Scripts\Activate.ps1`.
Configurar el token únicamente en `.env`. No pegarlo en comandos, capturas, chats ni GitHub. `check-api` consulta GET /me sin imprimir sus datos; GET /me ya fue validado con el token local, sin imprimir el secreto. Se acepta WHATICKET_TOKEN (usado aquí) o WHATICKET_API_TOKEN; esta última tiene precedencia si ambas existen. Validar permisos `tickets:view`, `tickets:viewAll`, `tickets:viewPending`, `tickets:transfer`, `tickets:acceptPending`, `users:view`, `queues:view` en Whaticket. El rol aprobado es una decisión local de Walther: revisar presencialmente el perfil real antes de aprobar admin.

Puerto 8765 comprobado libre y `/health` devolvió HTTP 200. El servidor de comprobación fue detenido. Para parar un arranque manual, Ctrl+C. Ejecutar una sola instancia y un solo worker; el bloqueo de transferencias es local al proceso. Mantener la laptop despierta. No usar `--reload` durante el piloto.

## Cloudflare y extensión

El popup de producción apunta a `https://whaticket-addon.waltherlabs.com`. No es un sitio web ni abre Whaticket.
En el dashboard: túnel `waltherlabs` > Routes > Add route > Published application > subdominio `whaticket-addon`, dominio `waltherlabs.com` > Service URL `http://localhost:8765` > guardar. Esto requiere intervención de Walther y el servicio corriendo en esta laptop. No modificar `cgc.waltherlabs.com` ni `demanda.waltherlabs.com`.
Después comprobar `/health` del nuevo hostname y comprobar ambas rutas existentes. Ninguna de las tres rutas fue verificada en esta sesión; no se modificó el túnel.

En Chrome de Walther: abrir manualmente `chrome://extensions`, activar modo desarrollador, Cargar descomprimida, seleccionar `extension` dentro del repositorio. Fijar desde el menú de extensiones. Para actualizar: recargar en esa misma pantalla y cerrar/abrir el popup. El flujo de Chrome todavía no fue probado.
Para una prueba exclusiva por localhost, antes de cargar la extensión cambiar temporalmente `BASE` en popup.js a `http://127.0.0.1:8765` y el único `host_permissions` a `http://127.0.0.1:8765/*`. Revertir ambos al hostname público al terminar. No agregar permisos de pestañas ni scripts de contenido.

## Alta y revocación

Introducir nombre, solicitar aprobación, mostrar código presencialmente a Walther. Nombre solicitado no autentica al usuario. Cada instalación tiene un secreto propio y aprobación independiente. Las solicitudes vencen en 24 horas; si vencieron, quitar/reinstalar la extensión para generar otra credencial. Máximo global de 20 altas nuevas por hora.

```powershell
.venv\Scripts\python.exe -m server.cli pending
.venv\Scripts\python.exe -m server.cli approve CODIGO --user-id ID_REAL --role operator --queue-id ID_REAL_DEPARTAMENTO
.venv\Scripts\python.exe -m server.cli approve CODIGO --user-id ID_REAL --role admin
.venv\Scripts\python.exe -m server.cli devices
.venv\Scripts\python.exe -m server.cli revoke CODIGO
.venv\Scripts\python.exe -m server.cli export-audit --output auditoria.csv
```

Sustituir marcadores por valores privados reales. Aprobación comprueba usuario activo y, para operador, exactamente un departamento correspondiente. Admin conserva departamento del chat. Ejecutar CLI únicamente en la laptop; no hay administración HTTP. CSV UTF-8 con BOM; depuración de eventos anteriores a 12 meses al abrir la base/exportar. CSV ya exportados no se borran.

## Prueba controlada y errores

Usar exclusivamente el número propio autorizado, ya registrado. Guardar privadamente dueño, departamento y estado inicial. Buscar, seleccionar, comprobar destino y confirmar. Verificar resultado API y restaurar estado inicial con comprobación antes de concluir. Prueba ejecutada en el número propio autorizado: operador mueve departamento, admin conserva departamento y no-op verificados. Responsable/departamento/estado iniciales restaurados por API. La prueba de resuelto cerró sin despedida/encuesta; transferencia conservó cerrado. Reapertura final crea historial irreversible; no se afirma restauración histórica. No tocar chats de clientes.

OpenAPI oficial: `openapi.json`, descargado de https://api.whaticket.com/api/v1/openapi.json. Búsqueda con cursor por updatedAt/id y filtro exacto local. Resueltos habilitados tras comprobar en el chat autorizado que /transfer conserva cerrado. El servicio exige ese mismo estado en lectura final; nunca usa /assign para tomar un resuelto. No se usan mensajes/reapertura como atajo. En espera, /assign cambia a abierto; mover departamento exige luego /transfer. Confirmar que este comportamiento oficial satisface el uso operativo durante la prueba real.

Ante fallo de mutación/timeout o verificación incompleta, el resultado es `partial_or_unverified`. Puede haber quedado un cambio: detenerse y revisar API antes de reintentar; no hay compensación automática. Las confirmaciones duran cinco minutos, están vinculadas al dispositivo y se consumen antes de mutar. La relectura detecta cambios previos, pero la API no ofrece una condición atómica para impedir cambios externos entre lectura y escritura. Fallo de búsqueda: consultar código estable y disponibilidad/permisos; no imprimir respuestas upstream que podrían contener información privada.
Mensaje a copiar: «No se pudo verificar la transferencia. Referencia: [código]». No incluir teléfono, credencial o contenido del chat.

## Verificación y migración

```powershell
.venv\Scripts\python.exe -m pytest -q
```

33 pruebas pasaron; aviso de deprecación del cliente httpx de Starlette, sin fallos. CLI approve validada contra API real para instalaciones temporales de operador/admin, luego revocadas. Falta verificar interfaz Chrome, Cloudflare y transferencia real de un chat en espera; no existe ruta documentada para devolver un chat abierto a espera sin introducir otros efectos. El servicio no tiene todavía una validación completa de todos los errores de esquema upstream; revisar antes del uso por operadores.

Tras revisión de Walther, para mini PC: detener servicio, respaldar SQLite y .env de forma privada, trasladar servicio/base/configuración; mantener el mismo hostname, verificar aprobación persistida o reapruebar si no se migra la base. Ajustar origen del túnel cuidadosamente y comprobar las tres rutas. Este despliegue queda fuera de esta fase.
