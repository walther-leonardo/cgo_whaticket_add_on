# Guía de operación — piloto local; Chrome y Cloudflare pendientes

Repositorio local: `C:\Users\walth\Documents\PythonProjects\cgo_whaticket_add_on`.
No instalar en equipos de operadores todavía. Servicio probado con API simulada y con un chat real propio autorizado. Interfaz Chrome y Cloudflare pendientes.

## Arranque en PowerShell

```powershell
Set-Location C:\Users\walth\Documents\PythonProjects\cgo_whaticket_add_on
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
notepad .env
.venv\Scripts\python.exe -m server.cli check-api
.venv\Scripts\python.exe -m uvicorn server.app:app --host 127.0.0.1 --port 8765 --no-access-log
```

El entorno `.venv` ya fue creado en esta sesión; no es necesario recrearlo. Python usado: 3.15.2. Los comandos utilizan el ejecutable explícito y no necesitan activar el entorno. Opcional: `.venv\Scripts\Activate.ps1`.
Configurar el token únicamente en `.env`. No pegarlo en comandos, capturas, chats ni GitHub. `check-api` consulta GET /me sin imprimir sus datos; GET /me ya fue validado con el token local, sin imprimir el secreto. Se acepta WHATICKET_TOKEN (usado aquí) o WHATICKET_API_TOKEN; esta última tiene precedencia si ambas existen. Validar permisos `tickets:view`, `tickets:viewAll`, `tickets:viewPending`, `tickets:transfer`, `tickets:acceptPending`, `users:view`, `queues:view` en Whaticket. El rol aprobado es una decisión local de Walther: revisar presencialmente el perfil real antes de aprobar admin.

Puerto 8765 comprobado libre y `/health` devolvió HTTP 200. En el último checkpoint el servicio quedó encendido en segundo plano; no iniciar otra instancia en el mismo puerto. Consultar PROGRESO.md para los procesos observados. Para parar un arranque manual, Ctrl+C. Ejecutar una sola instancia y un solo worker; el bloqueo de transferencias es local al proceso. Mantener la laptop despierta. No usar `--reload` durante el piloto.

## Cloudflare y extensión

El popup de producción apunta a `https://whaticket-addon.waltherlabs.com`. No es un sitio web ni abre Whaticket.
En el dashboard: túnel `waltherlabs` > Routes > Add route > Published application > subdominio `whaticket-addon`, dominio `waltherlabs.com` > Service URL `http://localhost:8765` > guardar. Esto requiere intervención de Walther y el servicio corriendo en esta laptop. No modificar `cgc.waltherlabs.com` ni `demanda.waltherlabs.com`.
Después comprobar `/health` del nuevo hostname y comprobar ambas rutas existentes. Se observó el túnel Healthy y las dos rutas existentes en el dashboard; todavía no se verificó respuesta HTTP remota de las tres rutas. No se modificó el túnel.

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
node --test tests/popup.test.cjs
```

41 pruebas Python y 5 pruebas JavaScript pasaron; aviso de deprecación del cliente httpx de Starlette, sin fallos. CLI approve validada contra API real para instalaciones temporales de operador/admin, luego revocadas. Falta verificar interfaz Chrome, Cloudflare y transferencia real de un chat en espera; no existe ruta documentada para devolver un chat abierto a espera sin introducir otros efectos. El servicio no tiene todavía una validación completa de todos los errores de esquema upstream; revisar antes del uso por operadores.

Tras revisión de Walther, para mini PC: detener servicio, respaldar SQLite y .env de forma privada, trasladar servicio/base/configuración; mantener el mismo hostname, verificar aprobación persistida o reapruebar si no se migra la base. Ajustar origen del túnel cuidadosamente y comprobar las tres rutas. Este despliegue queda fuera de esta fase.


## Revisión manual pendiente en Chrome

El control automatizado accede a Chrome, pero su política bloqueó chrome://extensions; no se intentó eludirla. Las cinco pruebas de JavaScript usan DOM, almacenamiento y red simulados en Node: no acreditan carga MV3 ni renderizado real.

1. Configurar primero la ruta Cloudflare indicada y avisar al chat para verificarla junto a cgc y demanda. El popup conserva únicamente el host público; no se cambiaron sus permisos.
2. Abrir manualmente chrome://extensions, modo desarrollador, Cargar descomprimida, seleccionar la carpeta extension de este repositorio. Si ya estaba cargada, Recargar. Fijarla desde el menú de extensiones y abrir el popup.
3. Solicitar aprobación y comunicar privadamente el código. Walther puede aprobar por CLI, con su userId real y --role admin. No guardar identificadores privados en documentos públicos.
4. Consultar aprobación y buscar exclusivamente el número autorizado. Comprobar responsable/departamento/destino con nombres, estados en español, seleccionar y cancelar; no pulsar Tomar chat para repetir las transferencias reales ya hechas. La toma/éxito se comprobó en pruebas reales anteriores y en JavaScript simulado; el clic de transferencia en Chrome queda sin acreditar.
5. Buscar una entrada inválida y comprobar error en español. Revocar por CLI el dispositivo de prueba y volver a buscar: debe denegar acceso. Tras revocar, se necesita nueva alta/aprobación para usar esa instalación; no revocar la instalación definitiva por accidente.
6. Durante estos pasos comprobar que el popup no crea pestañas. Las pestañas abiertas manualmente para configurar Chrome o Cloudflare no forman parte del flujo del popup.

Nombres: /users y /queues respondieron con nombres reales; se resuelven responsable, departamento y destino. /connections devolvió 401 con el token actual. Se muestra Conexión sin nombre disponible, nunca se presenta un UUID como nombre. Para obtener nombres de conexión, revisar el permiso oficial connections:view de la credencial y volver a consultar; no es necesario para transferir.

No fabricar un chat en espera mediante cambios reales: el flujo sigue cubierto con simulación por falta de restauración segura. La relectura detecta concurrencia previa; sigue existiendo una ventana entre lectura y escritura sin compare-and-swap oficial.


## Comprobación después del alta de Cloudflare

Nueva ruta observada en dashboard: whaticket-addon.waltherlabs.com -> http://localhost:8765. Chrome muestra /health con status ok. cgc y demanda siguen en http://localhost:8501, sin cambios de destino ni orden relativo. En la última verificación demanda respondió 502 porque el origen 8501 no escuchaba (WinError 10061); no se inició esa aplicación ni se atribuyó su indisponibilidad al add-on. Consultas urllib recibieron 403/1010 del filtro Cloudflare, mientras el navegador real sí mostró el JSON del add-on.

No lanzar un segundo Uvicorn si /health ya responde: WinError 10048 indica que el puerto está ocupado. Identificar primero el listener y su línea de comando. En este checkpoint el PID 23692 escucha en 8765, con padre 33328; ambos corresponden a la misma instancia lanzada del entorno del proyecto. No detener procesos por nombre python ni por PID antiguo sin volver a comprobarlos.

La siguiente prueba requiere cargar/recargar manualmente extension en chrome://extensions y abrir el popup para solicitar aprobación. Comunicar solo el código de solicitud por el chat privado, nunca la credencial. No repetir las transferencias reales ya acreditadas.


## Piloto visual realizado en el Chrome de Walther

La extensión fue cargada manualmente por Walther y aprobada por CLI como admin. Se verificaron en el popup instalado: estado aprobado, entrada inválida, búsqueda del número autorizado, nombres de responsable/departamento, selección con destino admin conservando departamento y Volver sin transferir. No se abrieron nuevas pestañas. No se modificó el chat ni se repitieron transferencias.

La automatización nativa pudo interactuar con el popup ya instalado; la carga/administración de la extensión siguió siendo manual. No confundir esta evidencia con la prueba simulada Node anterior. El clic de transferencia real en Chrome y la revocación visual siguen sin probar. Mantener aprobada la instalación actual; para verificar revocación usar una instalación descartable o coordinar primero su reinstalación, porque la CLI no reaprueba un dispositivo revocado.
