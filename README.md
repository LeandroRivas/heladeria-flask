# Heladería Flask — actividad ACT-008

Avance del integrante 1 del proyecto de Fundamentos de Ingeniería de Software. Se sigue la práctica de gestión de helados del tema 25 (Python + Flask + MySQL). Este código fue preparado con asistencia de IA; cada integrante debe entenderlo, verificarlo y realizar sus aportes reales.

## Alcance de esta parte

- Configuración de Flask y conexión a MySQL.
- Creación del esquema SQL de la heladería.
- Consulta de helados registrados.
- Registro de helados con validaciones y carga de imágenes.

Pendiente para el integrante 2: edición, eliminación, plantilla común `base/layout.html`, Bootstrap, CSS y JavaScript de confirmación de eliminación. La interfaz de este avance es funcional y básica; aún no es el diseño final.

## Estructura

```
heladeria-flask/
├── .gitignore
├── requirements.txt
├── README.md
├── src/
│   ├── .env.example
│   ├── app.py
│   ├── conexion.py
│   ├── bd/
│   │   └── bd.sql
│   ├── logica/
│   │   ├── __init__.py
│   │   ├── index.py
│   │   └── crear.py
│   ├── templates/
│   │   ├── index.html
│   │   └── crear.html
│   └── static/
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
GRANT SELECT, INSERT ON heladeria.helados TO 'heladeria_app'@'localhost';
```

Si el usuario ya existe, utiliza la contraseña con la que fue creado. No compartas la contraseña en Git. Para integrar la edición y eliminación, el integrante encargado tendrá que ampliar los permisos de su usuario local con UPDATE y DELETE.

5. Crea el archivo de configuración local:

```powershell
Copy-Item src/.env.example src/.env
```

Abre `src/.env` y escribe la contraseña que elegiste. Si tu configuración MySQL es distinta, modifica también servidor, usuario o base de datos.

6. Inicia la aplicación:

```powershell
.\dependencias\Scripts\python.exe src/app.py
```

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

- `app.py`: crea la aplicación Flask, configura MySQL mediante variables de entorno y registra las rutas.
- `conexion.py`: crea una instancia MySQL compartida por los módulos.
- `bd.sql`: crea la base de datos y la tabla helados.
- `index.py`: ejecuta SELECT y envía los resultados a index.html.
- `crear.py`: recibe el formulario, valida los campos, guarda la imagen y ejecuta INSERT con siete parámetros.
- `index.html`: muestra los datos de los helados mediante Jinja.
- `crear.html`: muestra el formulario y envía texto e imágenes con multipart/form-data.

## Integración con el integrante 2

La estructura utiliza Blueprints de Flask (conjuntos de rutas) para evitar importaciones circulares. El compañero puede implementar `logica/editar.py` y `logica/eliminar.py` importando `mysql` desde `conexion`, crear sus Blueprints y registrarlos en `crear_app()` de app.py después de registro y consulta.

Las rutas sugeridas para su parte son GET y POST en `/editar/<int:id>`, y POST en `/eliminar/<int:id>`. La eliminación debe usar un formulario POST (no un enlace GET que modifica datos).

Las plantillas actuales son HTML básico e independiente. Al crear `templates/base/layout.html`, el compañero puede adaptarlas usando `extends` y los bloques de Jinja, conservando los nombres de los campos y las rutas.

Para colaborar, el compañero puede entrar al repositorio, clonarlo y crear su rama con:

```bash
git switch -c editar-eliminar
```

Después de desarrollar y probar realmente sus cambios:

```bash
git add .
git commit -m "Implementar edición de helados"
git push -u origin editar-eliminar
```

Finalmente, pueden revisar su Pull Request e integrarlo en main. No suban `.env`, el entorno virtual ni imágenes de prueba locales. No atribuyan a la otra persona commits que no hizo.

## Cambios respecto al ejemplo de clase

- INSERT utiliza siete marcadores SQL para los siete valores.
- El formulario de registro usa multipart/form-data.
- El sabor utiliza VARCHAR(30) para establecer un límite claro.
- El precio y el inventario se validan tanto en el servidor como en la base.
- Los nombres de imágenes son generados por el servidor y se verifica su contenido.
- Se utilizan Blueprints para que las rutas se puedan ampliar sin importar app.py circularmente.
