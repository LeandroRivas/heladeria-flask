from pathlib import Path

from flask import Blueprint, abort, current_app, redirect, render_template, request, url_for
from MySQLdb import Error

from conexion import mysql
from logica.crear import guardar_imagen, validar_datos

edicion = Blueprint("edicion", __name__)


def _obtener_helado(helado_id):
    cursor = None
    try:
        cursor = mysql.connection.cursor()
        cursor.execute("SELECT * FROM helados WHERE id = %s", (helado_id,))
        return cursor.fetchone()
    except Error:
        current_app.logger.exception("No se pudo consultar el helado %s", helado_id)
        abort(503, description="No se pudo consultar la base de datos de la heladería.")
    finally:
        if cursor is not None:
            cursor.close()


@edicion.route("/editar/<int:helado_id>", methods=["GET", "POST"])
def editar(helado_id):
    helado = _obtener_helado(helado_id)
    if helado is None:
        abort(404)

    if request.method == "GET":
        return render_template("editar.html", helado=helado, datos=helado)

    datos = request.form
    archivo_imagen = request.files.get("imagen")
    imagen_nueva = None
    imagen_anterior = helado["imagen"]

    try:
        nombre, sabor, presentacion, precio, stock, disponible = validar_datos(datos)
        if archivo_imagen and archivo_imagen.filename:
            imagen_nueva = guardar_imagen(archivo_imagen)
            imagen_final = imagen_nueva
        else:
            imagen_final = imagen_anterior
    except ValueError as error:
        return render_template("editar.html", helado=helado, datos=datos, error=str(error)), 400
    except OSError:
        current_app.logger.exception("No se pudo guardar la nueva imagen")
        return render_template(
            "editar.html",
            helado=helado,
            datos=datos,
            error="No se pudo guardar la nueva imagen.",
        ), 500

    conexion = None
    cursor = None
    try:
        conexion = mysql.connection
        cursor = conexion.cursor()
        sql = """
            UPDATE helados
            SET nombre = %s,
                sabor = %s,
                presentacion = %s,
                precio = %s,
                stock = %s,
                imagen = %s,
                disponible = %s
            WHERE id = %s
        """
        cursor.execute(
            sql,
            (nombre, sabor, presentacion, precio, stock, imagen_final, disponible, helado_id),
        )
        conexion.commit()
    except Error:
        if conexion is not None:
            try:
                conexion.rollback()
            except Error:
                current_app.logger.exception("No se pudo revertir la edición")
        if imagen_nueva:
            (Path(current_app.config["UPLOAD_FOLDER"]) / imagen_nueva).unlink(missing_ok=True)
        current_app.logger.exception("No se pudo actualizar el helado %s", helado_id)
        return render_template(
            "editar.html",
            helado=helado,
            datos=datos,
            error="No se pudo actualizar el helado en MySQL.",
        ), 503
    finally:
        if cursor is not None:
            cursor.close()

    if imagen_nueva and imagen_anterior and imagen_anterior != imagen_nueva:
        (Path(current_app.config["UPLOAD_FOLDER"]) / imagen_anterior).unlink(missing_ok=True)

    return redirect(url_for("consulta.index"))