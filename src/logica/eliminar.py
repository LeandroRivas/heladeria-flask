from pathlib import Path

from flask import Blueprint, abort, current_app, redirect, url_for
from MySQLdb import Error

from conexion import mysql

eliminacion = Blueprint("eliminacion", __name__)


@eliminacion.post("/eliminar/<int:helado_id>")
def eliminar(helado_id):
    conexion = None
    cursor = None
    imagen_a_borrar = None

    try:
        conexion = mysql.connection
        cursor = conexion.cursor()
        cursor.execute("SELECT imagen FROM helados WHERE id = %s", (helado_id,))
        fila = cursor.fetchone()
        if fila is None:
            abort(404)

        imagen_a_borrar = fila["imagen"]
        cursor.execute("DELETE FROM helados WHERE id = %s", (helado_id,))
        conexion.commit()
    except Error:
        if conexion is not None:
            try:
                conexion.rollback()
            except Error:
                current_app.logger.exception("No se pudo revertir la eliminación")
        current_app.logger.exception("No se pudo eliminar el helado %s", helado_id)
        abort(503, description="No se pudo eliminar el helado de la base de datos.")
    finally:
        if cursor is not None:
            cursor.close()

    if imagen_a_borrar:
        nombre_seguro = Path(imagen_a_borrar).name
        if nombre_seguro != ".gitkeep":
            (Path(current_app.config["UPLOAD_FOLDER"]) / nombre_seguro).unlink(missing_ok=True)

    return redirect(url_for("consulta.index"))