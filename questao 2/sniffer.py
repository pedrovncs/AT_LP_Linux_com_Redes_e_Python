from scapy.all import IP, TCP, Raw, conf, sniff

PORTA_HTTP = 80
PORTA_HTTPS = 443
FILTRO = f"tcp and (port {PORTA_HTTP} or port {PORTA_HTTPS})"


def processar_pacote(pacote):
    if not (pacote.haslayer(IP) and pacote.haslayer(TCP) and pacote.haslayer(Raw)):
        return

    ip = pacote[IP]
    tcp = pacote[TCP]
    payload = bytes(pacote[Raw].load)

    if PORTA_HTTP in (tcp.sport, tcp.dport):
        print(f"\n[HTTP - SEM CRIPTOGRAFIA] {ip.src}:{tcp.sport} -> {ip.dst}:{tcp.dport}")
        print(payload.decode("utf-8", errors="replace"))
    elif PORTA_HTTPS in (tcp.sport, tcp.dport):
        print(f"\n[HTTPS - CRIPTOGRAFADO] {ip.src}:{tcp.sport} -> {ip.dst}:{tcp.dport}")
        print(f"Hex ({len(payload)} bytes): {payload[:80].hex(' ')}")


if __name__ == "__main__":
    print(f"Capturando tráfego ({FILTRO}) em {conf.loopback_name}...")
    print("Pressione Ctrl+C para parar.")
    try:
        sniff(iface=conf.loopback_name, filter=FILTRO, prn=processar_pacote, store=False)
    except KeyboardInterrupt:
        print("\nCaptura encerrada.")


