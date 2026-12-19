"""Pruebas de Flask sin necesidad de ejecutar un servidor MySQL."""
import io
from pathlib import Path
import sys
import tempfile
import unittest
from datetime import datetime
from decimal import Decimal
from unittest.mock import MagicMock, PropertyMock, patch

from PIL import Image
from MySQLdb import Error

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from app import crear_app
from conexion import mysql


class PruebasHeladeria(unittest.TestCase):
    def setUp(self):
        self.directorio = tempfile.TemporaryDirectory()
        self.addCleanup(self.directorio.cleanup)
        self.app = crear_app({"TESTING": True, "UPLOAD_FOLDER": self.directorio.name})
        self.app.logger.disabled = True
        self.client = self.app.test_client()
        self.conexion = MagicMock()
        self.cursor = self.conexion.cursor.return_value
        self.cursor.fetchall.return_value = []
        parche = patch.object(type(mysql), "connection", new_callable=PropertyMock,
                             return_value=self.conexion)
        parche.start()
        self.addCleanup(parche.stop)

    def datos_validos(self):
        archivo = io.BytesIO()
        Image.new("RGB", (12, 12), "pink").save(archivo, format="PNG")
        archivo.seek(0)
        return dict(nombre="Helado de fresa", sabor="Fresa", presentacion="Cono",
                    precio="1.50", stock="0", disponible="1", imagen=(archivo, "fresa.png"))

    def test_index_vacio(self):
        respuesta = self.client.get("/")
        self.assertEqual(respuesta.status_code, 200)
        self.assertIn("No hay helados registrados", respuesta.get_data(as_text=True))
        self.cursor.execute.assert_called_once_with("SELECT * FROM helados ORDER BY id DESC")
        self.cursor.close.assert_called_once()

    def test_index_con_registro(self):
        self.cursor.fetchall.return_value = [
            dict(id=1, nombre="Fresa", sabor="Fresa", presentacion="Cono",
                 precio=Decimal("1.50"), stock=3, imagen="fresa.png", disponible=1,
                 registro_helado=datetime(2026, 12, 19))
        ]
        respuesta = self.client.get("/")
        texto = respuesta.get_data(as_text=True)
        self.assertEqual(respuesta.status_code, 200)
        self.assertIn("Fresa", texto)
        self.assertIn("$1.50", texto)
        self.assertIn("/static/upload/fresa.png", texto)

    def test_formulario(self):
        respuesta = self.client.get("/crear")
        self.assertEqual(respuesta.status_code, 200)
        self.assertIn('enctype="multipart/form-data"', respuesta.get_data(as_text=True))
        self.conexion.cursor.assert_not_called()

    def test_registro_valido(self):
        respuesta = self.client.post("/crear", data=self.datos_validos())
        self.assertEqual(respuesta.status_code, 302)
        self.assertEqual(respuesta.headers["Location"], "/")
        sql, valores = self.cursor.execute.call_args.args
        self.assertEqual(sql.count("%s"), 7)
        self.assertEqual(valores[:5], ("Helado de fresa", "Fresa", "Cono", Decimal("1.50"), 0))
        self.assertEqual(valores[6], 1)
        self.assertTrue((Path(self.directorio.name) / valores[5]).is_file())
        self.conexion.commit.assert_called_once()
        self.cursor.close.assert_called_once()

    def test_validacion_de_datos(self):
        for campo, valor in (("precio", "-1"), ("precio", "1.001"), ("stock", "-1"),
                             ("nombre", ""), ("disponible", "2")):
            with self.subTest(campo=campo, valor=valor):
                datos = self.datos_validos()
                datos[campo] = valor
                respuesta = self.client.post("/crear", data=datos)
                self.assertEqual(respuesta.status_code, 400)
        self.conexion.cursor.assert_not_called()
        self.assertEqual(list(Path(self.directorio.name).iterdir()), [])

    def test_imagen_invalida(self):
        datos = self.datos_validos()
        datos["imagen"] = (io.BytesIO(b"no es una imagen"), "falsa.png")
        respuesta = self.client.post("/crear", data=datos)
        self.assertEqual(respuesta.status_code, 400)
        self.conexion.cursor.assert_not_called()

    def test_error_de_base_de_datos(self):
        self.cursor.execute.side_effect = Error("Error de prueba")
        respuesta = self.client.post("/crear", data=self.datos_validos())
        self.assertEqual(respuesta.status_code, 503)
        self.conexion.rollback.assert_called_once()
        self.conexion.commit.assert_not_called()
        self.assertEqual(list(Path(self.directorio.name).iterdir()), [])
        self.cursor.close.assert_called_once()

    def test_error_de_consulta(self):
        self.cursor.execute.side_effect = Error("Error de prueba")
        respuesta = self.client.get("/")
        self.assertEqual(respuesta.status_code, 503)
        self.cursor.close.assert_called_once()


if __name__ == "__main__":
    unittest.main()
