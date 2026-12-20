import os
from pathlib import Path

from dotenv import load_dotenv
from flask import Flask

from conexion import mysql

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")


def crear_app(config=None):
    app = Flask(__name__)

    # Los datos de conexión se leen del entorno, no del código.
    app.config.from_mapping(
        MYSQL_HOST=os.getenv("servidor", "localhost"),
        MYSQL_USER=os.getenv("usuario", "heladeria_app"),
        MYSQL_PASSWORD=os.getenv("password", ""),
        MYSQL_DB=os.getenv("database", "heladeria"),
        MYSQL_CURSORCLASS=os.getenv("resultado", "DictCursor"),
        UPLOAD_FOLDER=str(BASE_DIR / "static" / "upload"),
        MAX_CONTENT_LENGTH=5 * 1024 * 1024,
    )

    if config:
        app.config.update(config)

    Path(app.config["UPLOAD_FOLDER"]).mkdir(parents=True, exist_ok=True)
    mysql.init_app(app)

    # Rutas de consulta y registro.
    from logica.index import consulta
    app.register_blueprint(consulta)
    from logica.crear import registro
    app.register_blueprint(registro)
    from logica.editar import edicion
    app.register_blueprint(edicion)
    from logica.eliminar import eliminacion
    app.register_blueprint(eliminacion)
    
    @app.errorhandler(413)
    def archivo_demasiado_grande(error):
        return "La solicitud supera el límite de 5 MB.", 413

    return app


app = crear_app()

if __name__ == "__main__":
    # Servidor de desarrollo local.
    app.run()
