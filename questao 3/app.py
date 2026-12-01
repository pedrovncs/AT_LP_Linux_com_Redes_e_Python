import time
from datetime import datetime
from flask import Flask
import psutil

app = Flask(__name__)
app.json.sort_keys = False

def para_gb(valor_bytes):
    return round(valor_bytes / (1024 ** 3), 2)

def para_mb(valor_bytes):
    return round(valor_bytes / (1024 ** 2), 2)

@app.route("/")
def index():
    return {
        "endpoints": [
            "/cpus",
            "/memoria",
            "/discos",
            "/processos",
            "/processos/top5",
            "/redes",
            "/sistema",
        ]
    }, 200

@app.route("/cpus")
def cpus():
    freq = psutil.cpu_freq()
    return {
        "nucleos_fisicos": psutil.cpu_count(logical=False),
        "nucleos_logicos": psutil.cpu_count(logical=True),
        "uso_total_percent": psutil.cpu_percent(interval=0.5),
        "uso_por_nucleo_percent": psutil.cpu_percent(interval=0.2, percpu=True),
        "frequencia_mhz": round(freq.current, 2) if freq else None,
    }, 200

@app.route("/memoria")
def memoria():
    ram = psutil.virtual_memory()
    try:
        swap = psutil.swap_memory()
        swap_info = {
            "total_gb": para_gb(swap.total),
            "usada_gb": para_gb(swap.used),
            "livre_gb": para_gb(swap.free),
            "uso_percent": swap.percent,
        }
    except RuntimeError as ex:
        swap_info = {"indisponivel": str(ex)}

    return {
        "ram": {
            "total_gb": para_gb(ram.total),
            "disponivel_gb": para_gb(ram.available),
            "usada_gb": para_gb(ram.used),
            "uso_percent": ram.percent,
        },
        "memoria_virtual_swap": swap_info,
    }, 200

@app.route("/discos")
def discos():
    lista = []
    for particao in psutil.disk_partitions():
        try:
            uso = psutil.disk_usage(particao.mountpoint)
        except PermissionError:
            continue
        lista.append({
            "dispositivo": particao.device,
            "ponto_montagem": particao.mountpoint,
            "sistema_arquivos": particao.fstype,
            "total_gb": para_gb(uso.total),
            "usado_gb": para_gb(uso.used),
            "livre_gb": para_gb(uso.free),
            "uso_percent": uso.percent,
        })
    return {"discos": lista}, 200

@app.route("/processos")
def processos():
    lista = []
    for proc in psutil.process_iter(["pid", "name", "status", "memory_percent"]):
        try:
            info = proc.info
            lista.append({
                "pid": info["pid"],
                "nome": info["name"],
                "status": info["status"],
                "memoria_percent": round(info["memory_percent"] or 0.0, 2),
            })
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue
    return {"total": len(lista), "processos": lista}, 200

@app.route("/processos/top5")
def processos_top5():
    ativos = []
    for proc in psutil.process_iter(["pid", "name", "memory_percent"]):
        try:
            if proc.info["pid"] == 0:
                continue
            proc.cpu_percent(interval=None)
            ativos.append(proc)
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue

    time.sleep(0.3)

    medidos = []
    for proc in ativos:
        try:
            medidos.append({
                "pid": proc.info["pid"],
                "nome": proc.info["name"],
                "cpu_percenAT_LPt": round(proc.cpu_percent(interval=None), 2),
                "memoria_percent": round(proc.info["memory_percent"] or 0.0, 2),
            })
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue

    def pegar_cpu(processo):
        return processo["cpu_percent"]

    top5 = sorted(medidos, key=pegar_cpu, reverse=True)[:5]
    return {"top5_cpu": top5}, 200

@app.route("/redes")
def redes():
    io = psutil.net_io_counters()
    stats = psutil.net_if_stats()
    interfaces = {}

    for nome, enderecos in psutil.net_if_addrs().items():
        ips = [addr.address for addr in enderecos if addr.family.name == "AF_INET"]
        status = stats.get(nome)
        interfaces[nome] = {
            "ativa": status.isup if status else False,
            "velocidade_mbps": status.speed if status else 0,
            "ipv4": ips,
        }

    return {
        "trafego_total": {
            "enviado_mb": para_mb(io.bytes_sent),
            "recebido_mb": para_mb(io.bytes_recv),
            "pacotes_enviados": io.packets_sent,
            "pacotes_recebidos": io.packets_recv,
        },
        "interfaces": interfaces,
    }, 200


@app.route("/sistema")
def sistema():
    boot = datetime.fromtimestamp(psutil.boot_time())
    uptime = str(datetime.now() - boot).split(".")[0]
    bateria = psutil.sensors_battery()
    try:
        usuarios = [u.name for u in psutil.users()]
    except PermissionError:
        usuarios = []

    return {
        "inicio_sistema": boot.strftime("%Y-%m-%d %H:%M:%S"),
        "tempo_atividade": uptime,
        "usuarios_logados": usuarios,
        "bateria": {
            "percent": round(bateria.percent, 1),
            "carregando": bateria.power_plugged,
        } if bateria else "Nenhuma bateria encontrada",
    }, 200

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
