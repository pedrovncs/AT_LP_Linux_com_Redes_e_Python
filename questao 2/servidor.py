import ssl
import threading
import time
from http.server import HTTPServer, BaseHTTPRequestHandler
from pathlib import Path

HOST = "0.0.0.0"
PORTA_HTTP = 80
PORTA_HTTPS = 443
BASE_DIR = Path(__file__).parent

#comando openssl
#openssl req -x509 -newkey rsa:2048 -keyout key.pem -out cert.pem -days 365 ^ 
# -nodes -subj "/C=BR/ST=RJ/L=Rio de Janeiro/O=Assessment ^ 
# LP/OU=Linux com Redes e Python/CN=localhost" ^
# -addext "subjectAltName=DNS:localhost,IP:127.0.0.1"

class SimpleHTTPRequestHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        protocolo = "HTTPS" if isinstance(self.connection, ssl.SSLSocket) else "HTTP"
        self.send_response(200)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.end_headers()
        self.wfile.write(f"Olá, turma! Conexão {protocolo} estabelecida.".encode("utf-8"))


if __name__ == "__main__":
    http_server = HTTPServer((HOST, PORTA_HTTP), SimpleHTTPRequestHandler)

    https_server = HTTPServer((HOST, PORTA_HTTPS), SimpleHTTPRequestHandler)
    context = ssl.create_default_context(ssl.Purpose.CLIENT_AUTH)
    context.load_cert_chain(certfile=str(BASE_DIR / "cert.pem"), keyfile=str(BASE_DIR / "key.pem"))
    https_server.socket = context.wrap_socket(https_server.socket, server_side=True)

    threading.Thread(target=http_server.serve_forever, daemon=True).start()
    threading.Thread(target=https_server.serve_forever, daemon=True).start()

    print(f"Servidor HTTP rodando em http://{HOST}:{PORTA_HTTP}")
    print(f"Servidor HTTPS rodando em https://{HOST}:{PORTA_HTTPS}")
    print("Pressione Ctrl+C para encerrar.")

    try:
        while True:
            time.sleep(0.5)
    except KeyboardInterrupt:
        print("\nEncerrando servidores...")
    finally:
        http_server.shutdown()
        https_server.shutdown()
        http_server.server_close()
        https_server.server_close()
        print("Servidores encerrados com segurança.")

