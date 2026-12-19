"""Portal de pedidos con límite configurable y versiones didácticas."""
import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


def estado_por_tiempo(milisegundos):
    if milisegundos < 0:
        raise ValueError("El tiempo no puede ser negativo")
    return "saludable" if milisegundos <= 500 else "revisar"


def limite_por_version(version=None, valor_explicito=None):
    version = version or os.environ.get("APP_VERSION", "1.0")
    if valor_explicito is None:
        valor_explicito = os.environ.get("LIMITE_PEDIDOS")
    if valor_explicito not in (None, ""):
        limite = int(valor_explicito)
    else:
        valores = {"1.0": 10, "2.0": 20}
        if version not in valores:
            raise ValueError(f"Versión no soportada: {version}")
        limite = valores[version]
    if limite < 1:
        raise ValueError("LIMITE_PEDIDOS debe ser mayor que cero")
    return limite


class Manejador(BaseHTTPRequestHandler):
    def responder(self, codigo, contenido):
        datos = json.dumps(contenido).encode("utf-8")
        self.send_response(codigo)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(datos)))
        self.end_headers()
        self.wfile.write(datos)

    def do_GET(self):
        if self.path == "/":
            self.responder(200, {
                "aplicacion": "portal-pedidos",
                "estado": "activo",
                "version": os.environ.get("APP_VERSION", "1.0")
            })
            return
        if self.path == "/salud":
            self.responder(200, {
                "aplicacion": "portal-pedidos",
                "estado": "activo"
            })
            return
        if self.path == "/pedidos/limite":
            try:
                limite = limite_por_version()
            except (ValueError, TypeError) as error:
                self.responder(500, {"error": str(error)})
                return
            self.responder(200, {
                "aplicacion": "portal-pedidos",
                "version": os.environ.get("APP_VERSION", "1.0"),
                "limite": limite
            })
            return
        self.responder(404, {"error": "Ruta no encontrada"})

    def log_message(self, formato, *args):
        print("%s - %s" % (self.address_string(), formato % args))


if __name__ == "__main__":
    puerto = int(os.environ.get("PORT", "8080"))
    ThreadingHTTPServer(("0.0.0.0", puerto), Manejador).serve_forever()
