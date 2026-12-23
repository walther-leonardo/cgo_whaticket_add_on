# Guía de operación — piloto local verificado

Repositorio: C:\Users\walth\Documents\PythonProjects\cgo_whaticket_add_on.
Pruebas del botón real y revocación visual completadas. Antes de instalar en operadores, revisión final de Walther. No se publicó en Chrome Web Store ni se desplegó en mini PC.

## Arranque y parada

La instancia del piloto ya está encendida en 127.0.0.1:8765. Antes de iniciar otra, comprobar http://127.0.0.1:8765/health. Si responde status ok, no ejecutar otro Uvicorn. WinError 10048 indica puerto ocupado: identificar listener y línea de comando antes de detener algo. Los PID del checkpoint son históricos, no usarlos sin volver a comprobarlos.

En una instalación nueva o después de parar deliberadamente el servicio:

```powershell
Set-Location C:\Users\walth\Documents\PythonProjects\cgo_whaticket_add_on
# Solo si todavía no existe el entorno:
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
notepad .env
.venv\Scripts\python.exe -m server.cli check-api
.venv\Scripts\python.exe -m uvicorn server.app:app --host 127.0.0.1 --port 8765 --no-access-log
```

Token solo en .env: WHATICKET_TOKEN o WHATICKET_API_TOKEN (esta última tiene precedencia). No copiar a operadoras ni imprimirlo. Los ejecutables explícitos evitan tener que activar venv; opcional .venv\Scripts\Activate.ps1. Detener arranque manual con Ctrl+C. Para el proceso en segundo plano, identificar antes propietario/puerto/comando; no cerrar todos los procesos python. Una sola instancia/worker. Mantener laptop despierta y túnel activo.

## Aprobaciones que hará Walther en el servidor


Ejecutar en PowerShell de la laptop/servidor, dentro del repositorio. No copiar el token ni .env a las operadoras. El nombre solicitado es una etiqueta: el código del popup debe coincidir exactamente con id en pending. Verificar presencialmente esa instalación y la identidad de la persona. No aprobar por nombre solamente. Varias instalaciones de una misma persona requieren aprobaciones independientes.

```powershell
Set-Location C:\Users\walth\Documents\PythonProjects\cgo_whaticket_add_on
.venv\Scripts\python.exe -m server.cli pending
.venv\Scripts\python.exe -m server.cli devices
.venv\Scripts\python.exe -m server.cli devices | Select-String "'status': 'approved'"
```

En devices: id es el código/identificador de la instalación, name es la etiqueta solicitada, status es pending/approved/revoked, user_id es la cuenta real de Whaticket, role es operator/admin y queue_id es el destino obligatorio del operador (NULL para admin). La instalación actual de Walther ya aprobada se consulta en devices; no aparecerá en pending. No reapruebarla ni revocarla para practicar.

Consultar catálogo oficial sin mostrar token:

```powershell
.venv\Scripts\python.exe -c "from dotenv import load_dotenv; from server.whaticket_client import Whaticket; load_dotenv('.env'); print(*[{'user_id':u['id'],'nombre':u['name'],'activo':u['isActive'],'departamentos':u['queues']} for u in Whaticket().request('GET','/users')['users']], sep='\n')"
```

La salida es privada: no copiar identificadores reales a documentos públicos. Elegir user_id de la persona activa y el id de su único elemento en departamentos. Si tiene cero o más de un departamento, la CLI no aprueba como operator; revisar configuración/perfil real con Walther, sin escoger arbitrariamente uno. Esto aplica a cualquier usuario con varios departamentos, aunque su nombre parezca el de una operadora.

```powershell
$solicitud = 'REEMPLAZAR_CODIGO_DEL_POPUP'
$usuario = 'REEMPLAZAR_ID_WHATICKET_DE_LA_OPERADORA'
$departamento = 'REEMPLAZAR_ID_DE_SU_UNICO_DEPARTAMENTO'
.venv\Scripts\python.exe -m server.cli approve $solicitud --user-id $usuario --role operator --queue-id $departamento
.venv\Scripts\python.exe -m server.cli devices
```

Para un admin, el ejemplo equivalente a la instalación actual es (solo ejecutar para una solicitud nueva pendiente y una persona con perfil real admin):

```powershell
$solicitud = 'REEMPLAZAR_CODIGO_NUEVO_PENDIENTE'
$usuario = 'REEMPLAZAR_ID_WHATICKET_DEL_ADMIN'
.venv\Scripts\python.exe -m server.cli approve $solicitud --user-id $usuario --role admin
```

Admin no lleva queue-id: toma para sí y conserva el departamento del chat. La cuenta web abierta en Chrome no sustituye este vínculo. Tras aprobar, la persona pulsa Consultar aprobación o cierra/abre el popup.

Revocar exclusivamente el equipo comprobado (no revoca los demás equipos de la misma persona):

```powershell
.venv\Scripts\python.exe -m server.cli revoke 'REEMPLAZAR_ID_INSTALACION_A_REVOCAR'
.venv\Scripts\python.exe -m server.cli devices
```

El dispositivo revocado no se reaprueba con approve: reinstalar genera nueva credencial y exige nueva aprobación. Solicitudes pendientes vencen a las 24 horas. Guardar SQLite de forma privada; copia de respaldo de SQLite con servicio detenido antes de una migración. No crear pantalla administrativa ni entregar acceso al servidor a las operadoras.


## Uso de Chrome

Carga/actualización manual: chrome://extensions > Modo desarrollador > Cargar descomprimida > carpeta extension del repositorio. Si ya está cargada, Recargar y cerrar/abrir el popup. Fijar Tomar chat Whaticket desde el menú de extensiones. El popup usa únicamente https://whaticket-addon.waltherlabs.com, no es un sitio web ni abre pestañas/Whaticket automáticamente.

Primera instalación: introducir nombre, Solicitar aprobación y mostrar código presencialmente. Tras aprobación: Consultar aprobación o reabrir popup. Buscar móvil peruano de 9 dígitos que inicia en 9 o 51 seguido de esos 9 dígitos. Seleccionar chat, revisar responsable, departamento, estado y destino; Tomar chat confirma. Volver cancela sin mutación. Operador se toma el chat y mueve a su único departamento; admin se toma el chat conservando departamento. No permite elegir terceros.

Resueltos: se usa transfer y se verifica que sigan closed; no se usa assign para reabrirlos. En espera: assign cambia a abierto; mover departamento puede requerir una segunda transferencia. Si hay fallo parcial o ambiguo, detenerse y revisar la API antes de reintentar. No hay compensación automática. Confirmaciones duran cinco minutos y están ligadas al dispositivo; si cambió el chat, buscar otra vez. Existe una ventana entre lectura y escritura upstream porque no hay condición atómica oficial.

Responsable, departamento y destino se resuelven mediante /users y /queues. El token del piloto recibió 401 en /connections: se muestra Conexión sin nombre disponible, sin inventar nombres. Revisar permiso connections:view si se necesita ese catálogo; la transferencia no depende de él.

Ante error, copiar solo mensaje y referencia, sin teléfono, token, credencial ni contenido del chat. Ejemplo: No se pudo verificar la transferencia. Referencia: [código].

## Auditoría y pruebas

```powershell
.venv\Scripts\python.exe -m server.cli export-audit --output auditoria.csv
.venv\Scripts\python.exe -m pytest -q
node --test tests/popup.test.cjs
```

CSV UTF-8 con BOM, encabezados estables y protección de fórmulas para Excel. Se depuran eventos anteriores a 12 meses al abrir base/exportar. CSV exportados no se eliminan automáticamente y quedan bajo control de Walther. No publicar CSV, base, .env, logs ni capturas privadas.

Última suite: 41 pruebas Python y 5 JavaScript pasan; un aviso de deprecación Starlette/httpx. Pruebas reales en laptop: alta/aprobación, error de formato, búsqueda, nombres disponibles, selección/cancelación y botón Tomar chat. Popup mostró Chat asignado y verificado; lectura API independiente comprobó destino/departamento/estado y luego la restauración de los tres campos iniciales. Historial de transferencia permanece. No hubo cierre/reapertura en esa última prueba; la preparación de una prueba anterior de resuelto sí dejó nueva atención irreversible.

Revocación visual real: se aprobó una instalación descartable de otro perfil Chrome, se observó aprobada, se revocó solo ella y su búsqueda mostró Instalación no autorizada, sin resultados. Original permanece approved/admin. Misma ruta/ID de extensión en distintos perfiles no implica misma credencial de dispositivo. La carpeta alternativa .local-test-extension está ignorada y no es parte de la distribución. No hace falta repetir la prueba ni revocar la original.

No tocar chats de clientes para verificar instalación. Chats en espera siguen cubiertos únicamente por simulación: no fabricar ese estado en el chat propio sin restauración segura. La revisión final debe aceptar explícitamente esa limitación.

## Cloudflare y disponibilidad

Ruta ya configurada por Walther: túnel waltherlabs, whaticket-addon.waltherlabs.com -> http://localhost:8765. /health público mostró status ok en Chrome. cgc y demanda conservan http://localhost:8501 y su orden relativo. Demanda devolvió 502 cuando no había listener en 8501; no se atribuyó al add-on ni se modificó esa aplicación. Desde urllib se observó 403/1010 Cloudflare mientras el navegador real accedió al add-on.

Si hubiera que recrear SOLO la ruta nueva: waltherlabs > Routes > Add route > Published application > Subdomain whaticket-addon > Domain waltherlabs.com > Path vacío > Service URL http://localhost:8765 > Add route. No duplicarla ahora ni modificar cgc/demanda. Después comprobar /health público y disponibilidad de aplicaciones existentes por separado.

## Revisión y migración futura

Antes de instalar en operadores: revisar PROGRESO.md y esta guía, aceptar límites de espera/catálogo/concurrencia, verificar usuarios con único departamento, respaldo privado y disponibilidad continua del servidor/túnel. La aprobación de cada dispositivo la hace Walther localmente. No se creó pantalla administrativa.

Mini PC queda fuera de esta fase. Para migrar después: detener servicio, respaldar SQLite y .env de forma privada, trasladar servicio/base/configuración y conservar hostname. Si se conserva la base, se conservan aprobaciones; si no, se necesita nueva alta/aprobación. Cambiar origen del túnel cuidadosamente y comprobar las tres rutas. Apagar la laptop interrumpe el piloto.
