# Heladería Flask — actividad ACT-008

Proyecto colaborativo de Fundamentos de Ingeniería de Software. Se sigue la práctica de gestión de helados del tema 25 (Python + Flask + MySQL). Este código fue preparado con asistencia de IA; cada integrante debe entenderlo, verificarlo y realizar sus aportes reales.

## Alcance

- Configuración de Flask y conexión a MySQL.
- Creación del esquema SQL de la heladería.
- Consulta de helados registrados.
- Registro de helados con validaciones y carga de imágenes.

- Edición y eliminación de helados con confirmación.
- Plantilla común, Bootstrap 5.3.3 local, selector de presentación y JavaScript separado.

## Estructura

```
heladeria-flask/
├── .gitignore
├── requirements.txt
├── README.md
├── app.py
├── src/
│   ├── .env.example
│   ├── app.py
│   ├── conexion.py
│   ├── bd/
│   │   └── bd.sql
│   ├── logica/
│   │   ├── __init__.py
│   │   ├── index.py
│   │   ├── crear.py
│   │   ├── editar.py
│   │   └── eliminar.py
│   ├── templates/
│   │   ├── index.html
│   │   ├── crear.html
│   │   ├── editar.html
│   │   └── base/
│   │       └── layout.html
│   └── static/
│       ├── css/
│       │   └── bs5/
│       │       ├── LICENSE
│       │       ├── css/bootstrap.min.css
│       │       └── js/bootstrap.bundle.min.js
│       ├── js/
│       │   └── acciones.js
│       └── upload/
└── tests/
    └── test_registro_consulta.py
```

## Instalación en Windows

1. Instala Python 3, Visual Studio Code, Git y MySQL Server (MySQL Workbench es opcional para administrar la base).
2. Abre la carpeta del repositorio en Visual Studio Code. En la terminal PowerShell, ubicada en la raíz del proyecto, ejecuta:

```powershell
py -m venv dependencias
.\dependencias\Scripts\python.exe -m pip install -r requirements.txt
```

Si el comando `py` no existe, utiliza `python` en su lugar. El uso directo del ejecutable del entorno virtual evita cambiar las políticas de ejecución de PowerShell.

3. Inicia el servicio MySQL, abre MySQL Workbench con una cuenta administradora y ejecuta el archivo `src/bd/bd.sql`.

4. En MySQL Workbench crea un usuario de aplicación. Elige una contraseña propia y reemplaza el texto de ejemplo:

```sql
CREATE USER IF NOT EXISTS 'heladeria_app'@'localhost'
  IDENTIFIED BY 'REEMPLAZA_POR_TU_CONTRASENA';
GRANT SELECT, INSERT, UPDATE, DELETE ON heladeria.helados TO 'heladeria_app'@'localhost';
```

Si el usuario ya existe, utiliza la contraseña con la que fue creado. No compartas la contraseña en Git. Los permisos UPDATE y DELETE son necesarios para editar y eliminar.

5. Crea el archivo de configuración local:

```powershell
Copy-Item src/.env.example src/.env
```

Abre `src/.env` y escribe la contraseña que elegiste. Si tu configuración MySQL es distinta, modifica también servidor, usuario o base de datos.

6. Inicia la aplicación desde la raíz:

```powershell
.\dependencias\Scripts\Activate.ps1
python app.py
```

Si prefieres no activar el entorno virtual, usa `.\dependencias\Scripts\python.exe app.py`. Bootstrap se sirve desde los archivos locales, sin depender de internet.

Abre http://127.0.0.1:5000/ en tu navegador. Detén el servidor con Ctrl+C. El servidor de Flask es de desarrollo local, no un servicio de producción.

## Cómo probar manualmente

1. En la página principal debe aparecer un listado vacío si todavía no hay registros.
2. Entra a "Registrar nuevo helado".
3. Escribe, por ejemplo: nombre Helado de fresa, sabor Fresa, presentación Cono, precio 1.50, stock 10, estado Disponible. Selecciona una imagen JPG, PNG o WebP.
4. Pulsa Guardar helado. Debes volver al listado y ver los datos del nuevo registro.
5. Comprueba que el registro existe en MySQL:

```sql
USE heladeria;
SELECT * FROM helados;
```

6. Prueba con precio negativo, stock negativo o una imagen inválida. El programa debe rechazar los datos.

## Pruebas automatizadas

Desde la raíz, con las dependencias instaladas:

```powershell
.\dependencias\Scripts\python.exe -m unittest discover -s tests -v
```

Las pruebas utilizan una conexión simulada para verificar las rutas, los datos enviados a SQL, los formularios y la carga de imágenes. No sustituyen la prueba de conexión y persistencia con un servidor MySQL real.

## Qué explica cada archivo

- `app.py` (raíz): inicia la aplicación con `python app.py`.
- `src/app.py`: crea la aplicación Flask, configura MySQL mediante variables de entorno y registra las rutas.
- `conexion.py`: crea una instancia MySQL compartida por los módulos.
- `bd.sql`: crea la base de datos y la tabla helados.
- `index.py`: ejecuta SELECT y envía los resultados a index.html.
- `crear.py`: recibe el formulario, valida los campos, guarda la imagen y ejecuta INSERT con siete parámetros.
- `index.html`: muestra los datos de los helados mediante Jinja.
- `crear.html`: muestra el formulario y envía texto e imágenes con multipart/form-data.
- `editar.py` y `eliminar.py`: actualizan y eliminan registros.
- `templates/base/layout.html`: define la estructura HTML y los recursos compartidos.
- `static/js/acciones.js`: gestiona el modal de eliminación, muestra el nombre del helado seleccionado y asigna la URL al formulario de confirmación.
- `static/css/bs5/`: contiene Bootstrap 5.3.3 y su licencia MIT.

## Trabajo en equipo

El integrante 1 implementó la consulta y el registro. El integrante 2 implementó la edición, la eliminación con modal de confirmación y el diseño Bootstrap. Los aportes se integraron mediante el Pull Request #1. Los commits anteriores se conservan en el historial de GitHub.

Para descargar los cambios, ejecuta `git pull origin main`. No subas `.env`, el entorno virtual ni imágenes de prueba locales.

## Cambios respecto al ejemplo de clase

- INSERT utiliza siete marcadores SQL para los siete valores.
- El formulario de registro usa multipart/form-data.
- El sabor utiliza VARCHAR(30) para establecer un límite claro.
- El precio y el inventario se validan tanto en el servidor como en la base.
- Los nombres de imágenes son generados por el servidor y se verifica su contenido.
- Se utilizan Blueprints para que las rutas se puedan ampliar sin importar app.py circularmente.
