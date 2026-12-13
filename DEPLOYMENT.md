# MongoDB Atlas y Cloudflare R2

## Variables de entorno en Render

Configura estas variables en **Environment** del servicio web antes de desplegar:

- `MONGODB_URI`: URI de conexión de Atlas (incluye usuario y contraseña con permisos de lectura/escritura).
- `MONGODB_DATABASE`: nombre de la base, por ejemplo `hadar_design`.
- `R2_ACCOUNT_ID`, `R2_BUCKET_NAME`, `R2_ACCESS_KEY_ID` y `R2_SECRET_ACCESS_KEY`.
- `R2_PUBLIC_BASE_URL`: dominio público HTTPS asociado al bucket, por ejemplo `https://media.tudominio.com`.

No subas credenciales al repositorio. En Render, la aplicación falla al arrancar si falta la configuración de Atlas o R2, para evitar que las escrituras terminen en el disco temporal del servicio. En local, si no defines `MONGODB_URI` se usa SQLite y el almacenamiento de archivos local.

## Preparar R2

1. Crea un bucket en Cloudflare R2 y una API token con permisos de lectura y escritura sobre ese bucket.
2. Conecta un dominio público al bucket y configura ese dominio como `R2_PUBLIC_BASE_URL`. Los archivos del escaparate son públicos.
3. Copia el Account ID, el nombre del bucket y las claves de la API token a las variables de Render.

## Atlas

1. Crea un cluster y un usuario de base de datos en MongoDB Atlas.
2. Permite en Network Access las conexiones salientes de Render. Puedes usar `0.0.0.0/0` si tu plan no ofrece IPs salientes fijas; usa un usuario de base de datos con permisos limitados.
3. Copia la URI SRV en `MONGODB_URI` y configura `MONGODB_DATABASE`.
4. Despliega. `build.sh` ejecuta `python manage.py migrate --noinput` para aplicar las migraciones Mongo específicas de las apps admin/auth/contenttypes y de portfolio, creando sus colecciones e índices; después recopila los estáticos. La conexión de red de Atlas debe permitir que Render se conecte durante el build.
5. Crea un usuario de administración nuevo con `python manage.py createsuperuser` desde una consola/shell que tenga estas variables configuradas.

## Importar el SQLite existente y las imágenes

Haz la importación **una vez**, desde tu equipo, después de configurar temporalmente las variables `MONGODB_URI`, `MONGODB_DATABASE` y todas las variables `R2_*` en el entorno local. No ejecutes este comando en Render: el archivo SQLite local no está allí. Conserva una copia de seguridad de SQLite y de `media/`.

Desde la raíz del proyecto, ejecuta:

```powershell
python manage.py migrate --noinput
python manage.py import_sqlite_portfolio
```

El comando lee `db.sqlite3` y los archivos desde `media/`, crea o actualiza proyectos por `slug` y sus secciones, y copia las imágenes al bucket respetando los nombres `covers/` y `sections/`. También acepta ubicaciones personalizadas:

```powershell
python manage.py import_sqlite_portfolio --sqlite D:\backup\db.sqlite3 --media-dir D:\backup\media
```

El importador puede ejecutarse de nuevo: actualiza los proyectos por `slug`, las secciones por proyecto y orden, y no vuelve a subir archivos que ya existan en R2. No copia usuarios, grupos ni contraseñas; crea el superusuario por separado. Revisa el sitio y las URLs de las imágenes antes de dar por terminada la migración. No borres la base SQLite ni los archivos originales hasta confirmar la importación.

El backend oficial de Django para MongoDB está en Public Preview y tiene diferencias con el ORM estándar. Este proyecto usa IDs ObjectId y evita `prefetch_related`, que no está soportado por ese backend.
