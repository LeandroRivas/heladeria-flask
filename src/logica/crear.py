from decimal import Decimal, InvalidOperation
from pathlib import Path
from uuid import uuid4

from flask import Blueprint, current_app, redirect, render_template, request, url_for
from MySQLdb import Error
from PIL import Image, UnidentifiedImageError

from conexion import mysql

registro = Blueprint("registro", __name__)

FORMATOS_IMAGEN = {"JPEG": ".jpg", "PNG": ".png", "WEBP": ".webp"}


def validar_datos(formulario):
    nombre = formulario.get("nombre", "").strip()
    sabor = formulario.get("sabor", "").strip()
    presentacion = formulario.get("presentacion", "").strip()

    if not nombre or len(nombre) > 80:
        raise ValueError("El nombre es obligatorio y admite hasta 80 caracteres.")
    if not sabor or len(sabor) > 30:
        raise ValueError("El sabor es obligatorio y admite hasta 30 caracteres.")
    if len(presentacion) > 20:
        raise ValueError("La presentación admite hasta 20 caracteres.")

    try:
        precio = Decimal(formulario.get("precio", ""))
        stock = int(formulario.get("stock", ""))
        if (not precio.is_finite() or precio <= 0
                or precio > Decimal("99999999.99")
                or precio != precio.quantize(Decimal("0.01"))):
            raise ValueError
        if stock < 0 or stock > 2147483647:
            raise ValueError
    except (ValueError, InvalidOperation):
        raise ValueError("Ingresa un precio positivo con máximo dos decimales "
                         "y un stock entero entre 0 y 2147483647.")

    disponible = formulario.get("disponible")
    if disponible not in ("0", "1"):
        raise ValueError("Selecciona la disponibilidad del helado.")

    return nombre, sabor, presentacion, precio, stock, int(disponible)


def guardar_imagen(archivo):
    if not archivo or not archivo.filename:
        raise ValueError("Selecciona una imagen del helado.")

    # Se comprueba el contenido real y se usa un nombre generado por el servidor.
    try:
        with Image.open(archivo.stream) as imagen:
            extension = FORMATOS_IMAGEN.get(imagen.format)
            if extension is None:
                raise ValueError("La imagen debe ser JPG, PNG o WebP.")
            imagen.verify()
    except (UnidentifiedImageError, OSError, SyntaxError, Image.DecompressionBombError):
        raise ValueError("La imagen no es válida.")

    archivo.stream.seek(0)
    nombre_archivo = uuid4().hex + extension
    ruta = Path(current_app.config["UPLOAD_FOLDER"]) / nombre_archivo
    try:
        archivo.save(ruta)
    except OSError:
        ruta.unlink(missing_ok=True)
        raise
    return nombre_archivo


@registro.route("/crear", methods=["GET", "POST"])
def crear():
    if request.method == "GET":
        return render_template("crear.html", datos={})

    datos = request.form
    try:
        nombre, sabor, presentacion, precio, stock, disponible = validar_datos(datos)
        imagen = guardar_imagen(request.files.get("imagen"))
    except ValueError as error:
        return render_template("crear.html", datos=datos, error=str(error)), 400
    except OSError:
        current_app.logger.exception("No se pudo guardar la imagen")
        return render_template("crear.html", datos=datos,
                               error="No se pudo guardar la imagen."), 500

    conexion = None
    cursor = None
    try:
        conexion = mysql.connection
        cursor = conexion.cursor()
        sql = """
            INSERT INTO helados
            (nombre, sabor, presentacion, precio, stock, imagen, disponible)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """
        cursor.execute(sql, (nombre, sabor, presentacion, precio, stock, imagen, disponible))
        conexion.commit()
    except Error:
        if conexion is not None:
            try:
                conexion.rollback()
            except Error:
                current_app.logger.exception("No se pudo revertir el registro")
        (Path(current_app.config["UPLOAD_FOLDER"]) / imagen).unlink(missing_ok=True)
        current_app.logger.exception("No se pudo registrar el helado")
        return render_template("crear.html", datos=datos,
                               error="No se pudo registrar el helado en MySQL."), 503
    finally:
        if cursor is not None:
            cursor.close()

    return redirect(url_for("consulta.index"))
