from flask import Blueprint, abort, current_app, render_template
from MySQLdb import Error

from conexion import mysql

consulta = Blueprint("consulta", __name__)


@consulta.get("/")
def index():
    cursor = None
    try:
        cursor = mysql.connection.cursor()
        cursor.execute("SELECT * FROM helados ORDER BY id DESC")
        helados = cursor.fetchall()
    except Error:
        current_app.logger.exception("No se pudo consultar la base de datos")
        abort(503, description="No se pudo consultar la base de datos de la heladería.")
    finally:
        if cursor is not None:
            cursor.close()

    return render_template("index.html", heladitos=helados)
