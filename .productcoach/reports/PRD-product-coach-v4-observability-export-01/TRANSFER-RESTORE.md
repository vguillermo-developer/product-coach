# Restaurar el checkpoint en otro equipo

## 1. Clonar el código y los documentos

```sh
git clone --branch wip/observability-export-handoff-2026-12-18 \
  https://github.com/vguillermo-developer/product-coach.git
cd product-coach
```

Leer `HANDOFF-2026-12-18.md` en este directorio. La rama es WIP: no prueba que
S2 esté terminada ni sustituye review/validación.

## 2. Transferir la copia privada por separado

El equipo original conserva, fuera del repositorio:

- `productcoach-state.tar.gz.enc`: copia íntegra cifrada de `.productcoach/`.
- `state-backup.json`: formato, autenticador y checksums.
- `state-transfer.key`: **clave privada**, no publicar ni añadir a Git.
- `snapshot-inventory.json`: inventario privado de los archivos capturados.

Transportar los archivos cifrados/metadata por un medio de tu elección y la
clave por un canal separado. Mantener permisos restrictivos. No se han subido
estos archivos a GitHub.

El cifrado usa OpenSSL AES-256-CBC con salt, PBKDF2 y 600000 iteraciones, más
HMAC-SHA256 del ciphertext con clave de autenticación separada derivada del
secreto aleatorio. El verificador autentica **antes de descifrar** y compara
cada archivo con el inventario incluido en el archivo autenticado.

Requiere Python 3, OpenSSL con soporte PBKDF2 y `tar`; no usa proveedores, Docker
ni paquetes Python externos.

```sh
python3 .productcoach/reports/PRD-product-coach-v4-observability-export-01/restore_checkpoint.py \
  --archive /RUTA/productcoach-state.tar.gz.enc \
  --metadata /RUTA/state-backup.json \
  --key /RUTA/SEPARADA/state-transfer.key
```

Para extraer, añadir `--extract-to /RUTA/NUEVA/restored-state`. La carpeta no
debe existir; el script no sobrescribe un checkout. Después de verificar, copiar
su `.productcoach/` al clon nuevo conservando archivos ocultos, modos y symlinks.
No mezclarla con trabajo nuevo de otro checkout sin revisar primero diferencias.

El tar conserva dos symlinks usados como fixtures de pruebas. No seguirlos al
copiar/inspeccionar; su presencia no autoriza leer sus destinos.

## 3. Resolver los paths y verificar el runtime

Desde el clon:

```sh
python3 -B .productcoach/local-toolset/manage.py check \
  --project "$PWD" \
  --work-id PRD-product-coach-v4-observability-export-01
```

Los pins usan rutas relativas y el snapshot debe conservar su identidad.
Los logs y packs históricos contienen paths absolutos del equipo original:
conservarlos sin alterar y suministrar la nueva raíz al contexto operativo.
No arrancar registries/Compose/env históricos sin revisión de paths/ownership.
No refrescar ni reinstalar el runtime para intentar reparar una discrepancia.

## Qué no migra automáticamente

Sesiones/conversaciones OpenCode, contexto en memoria, procesos, credenciales
de proveedores, configuración global e imágenes/volúmenes externos del daemon
Docker no forman parte del filesystem copiado. Los IDs de sesión preservados
son referencias, no copias de sesiones. Se conservan las evidencias del
filesystem y la definición del stack; no es una imagen completa del equipo.

El sandbox sigue ignorado en Git deliberadamente: contiene secretos locales y
artefactos que exceden el límite de tamaño de GitHub. No usar `git add -f` sobre
él ni publicar el archivo descifrado o la clave para completar la transferencia.
