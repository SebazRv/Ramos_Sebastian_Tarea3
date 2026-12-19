import json
import os
import threading
import unittest
from http.server import ThreadingHTTPServer
from urllib.request import urlopen
from unittest.mock import patch

from app.main import Manejador, estado_por_tiempo, limite_por_version


class PruebasLogica(unittest.TestCase):
    def test_respuesta_rapida(self):
        self.assertEqual(estado_por_tiempo(200), "saludable")

    def test_limite_aceptable(self):
        self.assertEqual(estado_por_tiempo(500), "saludable")

    def test_respuesta_lenta(self):
        self.assertEqual(estado_por_tiempo(750), "revisar")

    def test_rechaza_tiempo_negativo(self):
        with self.assertRaises(ValueError):
            estado_por_tiempo(-1)

    def test_version_1_default_10(self):
        self.assertEqual(limite_por_version("1.0", None), 10)

    def test_version_2_default_20(self):
        self.assertEqual(limite_por_version("2.0", None), 20)

    def test_variable_explicita_sobrescribe_default(self):
        self.assertEqual(limite_por_version("2.0", "5"), 5)

    def test_limite_invalido(self):
        with self.assertRaises(ValueError):
            limite_por_version("2.0", "0")


class PruebasHttp(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), Manejador)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.url = f"http://127.0.0.1:{cls.server.server_port}"

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join(timeout=2)

    def get_json(self, path):
        with urlopen(self.url + path, timeout=3) as response:
            return response.status, json.loads(response.read())

    def test_salud(self):
        with patch.dict(os.environ, {"MAINTENANCE_MODE": "false"}):
            status, body = self.get_json("/salud")
        self.assertEqual(status, 200)
        self.assertEqual(body["estado"], "activo")

    def test_limite_pedidos(self):
        with patch.dict(os.environ, {"APP_VERSION": "2.0", "LIMITE_PEDIDOS": "5"}):
            status, body = self.get_json("/pedidos/limite")
        self.assertEqual(status, 200)
        self.assertEqual(body["limite"], 5)


if __name__ == "__main__":
    unittest.main()
