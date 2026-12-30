from flask import Flask, render_template_string, jsonify
import socket
import psutil
import time
import json
import os
from datetime import datetime
from comandos_pc import executar_pc
from comandos_tv import comando_samsung

app = Flask(__name__)

def status_sistema():
    # 1. Telemetria de Hardware (CPU/RAM)
    cpu = psutil.cpu_percent(interval=0.1)
    ram = psutil.virtual_memory().percent
    
    # 2. Monitor de Estabilidade de Rede (FATEC Edition)
    try:
        # Pega estatísticas de tráfego (Download e Upload)
        net_1 = psutil.net_io_counters()
        time.sleep(0.5) # Intervalo curto para medir taxa de transferência
        net_2 = psutil.net_io_counters()
        
        v_down = (net_2.bytes_recv - net_1.bytes_recv) / 1024 / 0.5 # KB/s
        v_up = (net_2.bytes_sent - net_1.bytes_sent) / 1024 / 0.5   # KB/s
        
        # Teste de Conexão Ativa (Ping rápido no DNS do Google)
        socket.create_connection(("8.8.8.8", 53), timeout=1)
        status_conexao = "ONLINE"
    except (OSError, Exception):
        v_down, v_up, status_conexao = 0, 0, "OFFLINE"

    # 3. Registro para Relatório de SLA (Data Science)
    log_entry = {
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "download_kbps": round(v_down, 2),
        "upload_kbps": round(v_up, 2),
        "status": status_conexao,
        "cpu_uso": cpu
    }
    
    with open("estabilidade_rede.json", "a") as f:
        f.write(json.dumps(log_entry) + "\n")

    return {
        "cpu": cpu,
        "ram": ram,
        "status": status_conexao,
        "rede": f"🔽 {v_down:.1f} | 🔼 {v_up:.1f} KB/s"
    }

HTML_MENU = """
<!DOCTYPE html>
<html>
<head>
    <meta name="viewport" content="width=device-width, initial-scale=1.0, user-scalable=no">
    <title>Fader Deck Pro</title>
    <style>
        body { background: #0d0d0d; color: white; font-family: sans-serif; text-align: center; margin: 0; }
        .tabs { display: flex; background: #1a1a1a; position: sticky; top: 0; z-index: 100; }
        .tab-btn { flex: 1; padding: 15px; border: none; background: none; color: #888; font-weight: bold; cursor: pointer; }
        .tab-btn.active { color: #00ff88; border-bottom: 3px solid #00ff88; }
        .content { padding: 15px; display: none; }
        .content.active { display: block; }
        
        .stat-card { background: #1a1a1a; padding: 10px; border-radius: 10px; margin-bottom: 5px; border-bottom: 2px solid #00ff88; }
        .net-card { background: #2c3e50; padding: 15px; border-radius: 10px; border-bottom: 2px solid #3498db; margin-bottom: 15px; font-weight: bold; font-size: 14px; }
        
        .grid { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }
        button { padding: 20px 5px; font-size: 16px; border: none; border-radius: 10px; cursor: pointer; color: white; background: #333; font-weight: bold; }
        .btn-blue { background: #5865F2; }
        .btn-red { background: #c0392b; }
        .btn-orange { background: #e67e22; }
    </style>
</head>
<body>
    <div class="tabs">
        <button class="tab-btn active" onclick="openTab('pc')">💻 MEU PC</button>
        <button class="tab-btn" onclick="openTab('tvs')">📺 TVS</button>
    </div>

    <div id="pc" class="content active">
        <div class="stat-card">🖥️ CPU: <span id="cpu-val">--%</span> | 🧠 RAM: <span id="ram-val">--%</span></div>
        <div class="stat-card" style="border-bottom-color: #f39c12;">🛡️ REDE: <span id="status-val">--</span></div>
        <div class="net-card"><span id="rede-val">Carregando Tráfego...</span></div>

        <h4>AÇÕES DE SISTEMA</h4>
        <div class="grid">
             <button class="btn-blue" onclick="cmd('pc/discord')">🎙️ DISCORD</button>
             <button class="btn-orange" onclick="cmd('pc/gerar_relatorio')">📊 RELATÓRIO SLA</button>
        </div>
        <div class="grid" style="margin-top:10px;">
             <button class="btn-red" onclick="cmd('pc/limpar_ram')">🚀 LIMPAR RAM</button>
             <button style="background: #2980b9;" onclick="cmd('pc/lock')">🔒 BLOQUEAR</button>
        </div>
        
        <br>
        <h4>HARDWARE E TELA</h4>
        <div class="grid">
            <button onclick="cmd('pc/vol_down')">🔉 VOL -</button>
            <button onclick="cmd('pc/vol_up')">🔊 VOL +</button>
            <button onclick="cmd('pc/brilho_down')">🔅 TELA -</button>
            <button onclick="cmd('pc/brilho_up')">🔆 TELA +</button>
        </div>
        <br>
        <button style="background: #f39c12; width: 100%;" onclick="cmd('pc/print')">📸 CAPTURAR TELA (PRINT SCREEN)</button>
    </div>

    <div id="tvs" class="content">
        <h4>SAMSUNG QUARTO</h4>
        <div class="grid">
            <button style="background: #E50914;" onclick="cmd('tv/tv_netflix')">🎬 NETFLIX</button>
            <button style="background: #FF0000;" onclick="cmd('tv/tv_youtube')">📺 YOUTUBE</button>
            <button style="background: #00A8E1;" onclick="cmd('tv/tv_prime')">📦 PRIME</button>
            <button style="background: #444;" onclick="cmd('tv/tv_home')">🏠 HOME</button>
        </div>
        <br>

        <div style="display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 5px; background: #1a1a1a; padding: 10px; border-radius: 15px;">
            <div></div><button onclick="cmd('tv/tv_up')">🔼</button><div></div>
            <button onclick="cmd('tv/tv_left')">◀️</button>
            <button style="background:#00ff88; color: black;" onclick="cmd('tv/tv_enter')">OK</button>
            <button onclick="cmd('tv/tv_right')">▶️</button>
            <button onclick="cmd('tv/tv_back')">↩️</button>
            <button onclick="cmd('tv/tv_down')">🔽</button>
        </div>
        <br>

        <div class="grid">
            <button onclick="cmd('tv/tv_vol_down')">🔉 TV -</button>
            <button onclick="cmd('tv/tv_vol_up')">🔊 TV +</button>
            <button style="background: #721c24; grid-column: span 2;" onclick="cmd('tv/tv_off')">🔌 DESLIGAR TV</button>
        </div>
    </div>

    <script>
        function openTab(name) {
            document.querySelectorAll('.content, .tab-btn').forEach(el => el.classList.remove('active'));
            document.getElementById(name).classList.add('active');
            event.currentTarget.classList.add('active');
        }
        function cmd(path) { fetch('/acao/' + path); }
        
        setInterval(() => {
            fetch('/status').then(r => r.json()).then(d => {
                document.getElementById('cpu-val').innerText = d.cpu + "%";
                document.getElementById('ram-val').innerText = d.ram + "%";
                document.getElementById('status-val').innerText = d.status;
                document.getElementById('rede-val').innerText = d.rede;
                
                // Alerta visual para queda de conexão
                if(d.status === "OFFLINE") {
                    document.getElementById('status-val').style.color = "#ff4d4d";
                } else {
                    document.getElementById('status-val').style.color = "#00ff88";
                }
            });
        }, 2000);
    </script>
</body>
</html>
"""

@app.route('/')
def index(): return render_template_string(HTML_MENU)

@app.route('/status')
def status(): return jsonify(status_sistema())

@app.route('/acao/<tipo>/<comando>')
def acao(tipo, comando):
    if tipo == 'pc': executar_pc(comando)
    elif tipo == 'tv': comando_samsung(comando)
    return "OK"

if __name__ == '__main__':
    hostname = socket.gethostname()
    ip_servidor = socket.gethostbyname(hostname)
    print(f"🚀 Fader Deck Online!")
    print(f"Acesse no celular: http://{ip_servidor}:5001")
    app.run(host='0.0.0.0', port=5001)