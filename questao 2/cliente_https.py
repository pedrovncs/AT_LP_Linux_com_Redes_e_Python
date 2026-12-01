import socket
import ssl
from pathlib import Path

HOST = "127.0.0.1"
PORTA_HTTP = 80
PORTA_HTTPS = 443
CAMINHO_CERT = Path(__file__).parent / "cert.pem"


def enviar(porta, mensagem, usar_https=False):
    requisicao = f"GET /{mensagem} HTTP/1.1\r\nHost: {HOST}\r\nConnection: close\r\n\r\n".encode("utf-8")

    with socket.create_connection((HOST, porta), timeout=10) as sock:
        if usar_https:
            contexto = ssl.create_default_context(cafile=str(CAMINHO_CERT))
            conn = contexto.wrap_socket(sock, server_hostname=HOST)
            print(f"\n[HTTPS] Enviando '/{mensagem}' para {HOST}:{porta} ({conn.cipher()[1]})")
        else:
            conn = sock
            print(f"\n[HTTP] Enviando '/{mensagem}' para {HOST}:{porta}")

        with conn:
            conn.sendall(requisicao)
            resposta = b""
            while dados := conn.recv(4096):
                resposta += dados

    print(resposta.decode("utf-8", errors="ignore"))


if __name__ == "__main__":
    enviar(PORTA_HTTP, "LO", usar_https=False)
    enviar(PORTA_HTTPS, "GIN", usar_https=True)

