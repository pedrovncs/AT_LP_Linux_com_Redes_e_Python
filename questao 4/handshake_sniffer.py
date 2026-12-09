from scapy.all import IP, TCP, Raw, conf, sniff

PORTA = 80
FILTRO = f"tcp and port {PORTA}"
handshakes = set()

def obter_mss(tcp):
    for opcao, valor in tcp.options:
        if opcao == "MSS":
            return f"{valor} bytes"
    return "não informado"

def processar_pacote(pacote):
    if not (pacote.haslayer(IP) and pacote.haslayer(TCP)):
        return

    ip = pacote[IP]
    tcp = pacote[TCP]
    flags = str(tcp.flags)
    conexao = (ip.src, tcp.sport, ip.dst, tcp.dport)

    if flags == "S":
        print(f"\n[HANDSHAKE 1/3 - SYN] {ip.src}:{tcp.sport} -> {ip.dst}:{tcp.dport}")
        print(f"  Flags: {flags} | Seq: {tcp.seq} | Ack: {tcp.ack} | Win: {tcp.window} | MSS: {obter_mss(tcp)}")
    elif flags == "SA":
        handshakes.add((ip.dst, tcp.dport, ip.src, tcp.sport))
        print(f"[HANDSHAKE 2/3 - SYN-ACK] {ip.src}:{tcp.sport} -> {ip.dst}:{tcp.dport}")
        print(f"  Flags: {flags} | Seq: {tcp.seq} | Ack: {tcp.ack} | Win: {tcp.window} | MSS: {obter_mss(tcp)}")
    elif flags == "A" and not pacote.haslayer(Raw) and conexao in handshakes:
        handshakes.discard(conexao)
        print(f"[HANDSHAKE 3/3 - ACK] {ip.src}:{tcp.sport} -> {ip.dst}:{tcp.dport}")
        print(f"  Flags: {flags} | Seq: {tcp.seq} | Ack: {tcp.ack} | Win: {tcp.window}")


if __name__ == "__main__":
    print(f"Capturando Three-Way Handshake ({FILTRO}) em {conf.loopback_name}...")
    print("Pressione Ctrl+C para parar.")
    try:
        sniff(iface=conf.loopback_name, filter=FILTRO, prn=processar_pacote, store=False)
    except KeyboardInterrupt:
        print("\nCaptura encerrada.")
