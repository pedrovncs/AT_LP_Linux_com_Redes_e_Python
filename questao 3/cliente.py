import json
import urllib.request

BASE_URL = "http://127.0.0.1:5000"

OPCOES = {
    "1": ("CPUs", "/cpus"),
    "2": ("Memória RAM e Virtual", "/memoria"),
    "3": ("Discos", "/discos"),
    "4": ("Processos", "/processos"),
    "5": ("Processos Top 5 CPU", "/processos/top5"),
    "6": ("Redes", "/redes"),
    "7": ("Sistema", "/sistema"),
}


def consultar(rota):
    url = BASE_URL + rota
    try:
        with urllib.request.urlopen(url, timeout=10) as resposta:
            dados = json.loads(resposta.read().decode("utf-8"))
            print(f"\n{url} (Status {resposta.status})")
            print(json.dumps(dados, indent=2, ensure_ascii=False))
    except Exception as ex:
        print(f"\nErro ao conectar em {url}: {ex}")


if __name__ == "__main__":
    while True:
        print("\nMonitoramento do Sistema")
        for chave, (nome, rota) in OPCOES.items():
            print(f"{chave} - {nome} ({rota})")
        print("0 - Sair")

        escolha = input("\nEscolha uma opção: ").strip()
        if escolha == "0":
            print("Encerrando...")
            break
        elif escolha in OPCOES:
            _, rota = OPCOES[escolha]
            consultar(rota)
        else:
            print("Opção inválida.")
