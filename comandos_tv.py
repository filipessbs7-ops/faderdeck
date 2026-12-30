import json
import os
from samsungtvws import SamsungTVWS
from wakeonlan import send_magic_packet # Biblioteca para ligar a TV

PASTA = os.path.dirname(os.path.abspath(__file__))

# IP e MAC da TV ficam em tv_config.json (copie de tv_config.example.json)
try:
    with open(os.path.join(PASTA, "tv_config.json"), encoding="utf-8") as f:
        _config = json.load(f)
except FileNotFoundError:
    _config = {}
IP_QUARTO = _config.get("ip")
MAC_QUARTO = _config.get("mac")
TOKEN_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tv_token.txt")

def comando_samsung(comando):
    if not IP_QUARTO or not MAC_QUARTO:
        print("Configure a TV em tv_config.json")
        return

    token = None
    if os.path.exists(TOKEN_FILE):
        with open(TOKEN_FILE, "r") as f:
            token = f.read()

    try:
        tv = SamsungTVWS(host=IP_QUARTO, port=8002, token=token)
        if comando == 'tv_off':
            try:
                # Tenta verificar se a TV está online
                tv.shortcuts().mute() # Apenas um teste de ping
                tv.send_key('KEY_POWER') # Se respondeu, ela está ligada, então desliga
                print("🔌 Desligando TV...")
            except:
                # Se deu erro, a TV está offline. Enviamos o pacote mágico para ligar
                send_magic_packet(MAC_QUARTO)
                print("⚡ Enviando pacote Wake-on-LAN para ligar a TV!")

# --- COMANDOS DE APPS (MÉTODO REFORÇADO) ---
        if comando == 'tv_netflix':
            # Tenta rodar o app diretamente pelo ID do sistema Tizen
            try: tv.app_run('11101200001') 
            except: tv.run_app('11101200001')
            
        elif comando == 'tv_youtube':
            # Tenta o ID do YouTube
            try: tv.app_run('111299001912')
            except: tv.run_app('111299001912')
            
        elif comando == 'tv_prime':
            # Tenta o ID do tv_prime
            try: tv.app_run('3201512006785')
            except: tv.run_app('3201512006785')

        elif comando == 'tv_home': 
            tv.send_key('KEY_HOME') # Volta para o menu principal
        
        # --- NAVEGAÇÃO E OUTROS (MANTIDOS) ---
        elif comando == 'tv_mute': tv.shortcuts().mute()
        elif comando == 'tv_vol_up': tv.shortcuts().volume_up()
        elif comando == 'tv_vol_down': tv.shortcuts().volume_down()
        elif comando == 'tv_up': tv.shortcuts().up()
        elif comando == 'tv_down': tv.shortcuts().down()
        elif comando == 'tv_left': tv.shortcuts().left()
        elif comando == 'tv_right': tv.shortcuts().right()
        elif comando == 'tv_enter': tv.shortcuts().enter()
        elif comando == 'tv_back': tv.shortcuts().back()
        elif comando == 'tv_off': tv.send_key('KEY_POWER')

        if tv.token and tv.token != token:
            with open(TOKEN_FILE, "w") as f:
                f.write(tv.token)

    except Exception as e:
        print(f"❌ Erro na TV Quarto: {e}")