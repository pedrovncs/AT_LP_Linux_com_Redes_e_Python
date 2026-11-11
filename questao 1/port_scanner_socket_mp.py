import socket
import sys
import ipaddress
from datetime import datetime
from multiprocessing import Pool, cpu_count

subnet = "192.168.1.0/24"
portas = {"FTP1": 20, "FTP2": 21, "SSH": 22, "Telnet": 23, "SMTP": 25, "DNS": 53, "HTTP": 80, "POP3": 110, "IMAP": 143, "HTTPS": 443}
NUM_PROCESSOS = 10
CHUNK_SIZE = 3
TIMEOUT = 0.5


def scan_port(alvo):
    ip, porta = alvo
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            sock.settimeout(TIMEOUT)
            result = sock.connect_ex((ip, porta))
            if result == 0:
                print(f"{ip} - Porta {porta}: Aberta")
    except Exception as ex:
        print(f"Erro em {ip} - Porta {porta}: {ex}")


if __name__ == '__main__':
    try:
        network = ipaddress.ip_network(subnet, strict=False)
        alvos = [(str(host), porta) for host in network.hosts() for porta in portas.values()]
    except ValueError:
        print(f"Sub-rede inválida: {subnet}")
        sys.exit()

    print(f"Escaneando sub-rede {subnet} | Modo: Multiprocessing ({NUM_PROCESSOS} processos, {cpu_count()} núcleos) | Timeout: {TIMEOUT}s")
    time_init = datetime.now()

    try:
        with Pool(processes=NUM_PROCESSOS) as pool:
            pool.map(scan_port, alvos, chunksize=CHUNK_SIZE)
    except KeyboardInterrupt:
        print("\nCtrl+C digitado")
        sys.exit()

    total = datetime.now() - time_init
    print(f"Port Scanning completo em: {total}")
