import os
import pyautogui
import screen_brightness_control as sbc
import ctypes # Para bloquear o Windows
from datetime import datetime
from mss import mss # Biblioteca mais estável para prints

# Desativa a trava de segurança dos cantos para evitar erros no celular
pyautogui.FAILSAFE = False 

def gerar_relatorio_operadora():
    try:
        if not os.path.exists("estabilidade_rede.json"):
            print("❌ Dados insuficientes para o relatório.")
            return

        com_erro = 0
        total_leituras = 0
        
        with open("estabilidade_rede.json", "r") as f:
            linhas = f.readlines()
            total_leituras = len(linhas)
            for linha in linhas:
                if '"status": "OFFLINE"' in linha:
                    com_erro += 1

        # Cálculo de Disponibilidade (SLA) - Conceito de Redes FATEC
        disponibilidade = ((total_leituras - com_erro) / total_leituras) * 100
        
        relatorio = (
            f"--- RELATÓRIO DE ESTABILIDADE DE REDE ---\n"
            f"Período de Monitoramento: {total_leituras} amostras\n"
            f"Quedas Detectadas: {com_erro}\n"
            f"Disponibilidade (SLA): {disponibilidade:.2f}%\n"
            f"Status: {'CRÍTICO' if disponibilidade < 99 else 'ESTÁVEL'}\n"
        )
        
        with open("RECLAMACAO_OPERADORA.txt", "w") as f_out:
            f_out.write(relatorio)
            
        print("📊 Relatório gerado: RECLAMACAO_OPERADORA.txt")
    except Exception as e:
        print(f"❌ Erro ao processar relatório: {e}")

def limpar_ram():
    try:
        # Encerra o Chrome e processos pesados para liberar memória
        # O comando /f força o encerramento e /im identifica pelo nome do executável
        os.system("taskkill /f /im chrome.exe")
        os.system("taskkill /f /im msedge.exe") 
        print("🚀 Memória RAM otimizada com sucesso!")
    except Exception as e:
        print(f"❌ Erro ao limpar RAM: {e}")

def limpar_logs():
    try:
        if os.path.exists("relatorio_rede.json"):
            os.remove("relatorio_rede.json")
            print("🗑️ Arquivo de logs removido com sucesso!")
        else:
            print("ℹ️ Nenhum arquivo de log para remover.")
    except Exception as e:
        print(f"❌ Erro ao limpar logs: {e}")

# Lembre-se de atualizar o executar_pc:
def executar_pc(comando):
    if comando == 'limpar_ram': limpar_ram()
    elif comando == 'limpar_logs': limpar_logs() # NOVA LINHA
    elif comando == 'print': capturar_tela()
    # ... (restante dos comandos)

def capturar_tela():
    try:
        if not os.path.exists("Screenshots"):
            os.makedirs("Screenshots")
        
        agora = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        caminho = f"Screenshots/print_{agora}.png"
        
        with mss() as sct:
            # Captura a tela de forma nativa e mais rápida
            sct.shot(output=caminho)
            
        print(f"📸 Screenshot salva com MSS em: {caminho}")
    except Exception as e:
        print(f"❌ Erro crítico no Print: {e}")

def bloquear_pc():
    try:
        # Comando do Windows para bloquear a sessão
        ctypes.windll.user32.LockWorkStation()
        print("🔒 PC Bloqueado")
    except Exception as e:
        print(f"❌ Erro ao bloquear: {e}")


def mutar_discord():
    try:
        import pygetwindow as gw
        # Tenta trazer o Discord para frente antes de mutar
        janelas = gw.getWindowsWithTitle('Discord')
        if janelas:
            discord = janelas[0]
            discord.activate() # Foca no Discord
            pyautogui.hotkey('ctrl', 'shift', 'm')
            # Opcional: minimizar ou voltar para a janela anterior aqui
        else:
            # Se não achar a janela, tenta o atalho global de qualquer forma
            pyautogui.hotkey('ctrl', 'shift', 'm')
    except Exception as e:
        pyautogui.hotkey('ctrl', 'shift', 'm')


def executar_pc(comando):
    if comando == 'limpar_ram': limpar_ram()
    elif comando == 'print': capturar_tela()
    elif comando == 'lock': bloquear_pc()
    elif comando == 'vol_up': pyautogui.press('volumeup', presses=5)
    elif comando == 'vol_down': pyautogui.press('volumedown', presses=5)
    elif comando == 'brilho_up': sbc.set_brightness('+10')
    elif comando == 'brilho_down': sbc.set_brightness('-10')
    elif comando == 'discord': pyautogui.hotkey('ctrl', 'shift', 'm')
    elif comando == 'play': pyautogui.press('playpause')
    elif comando == 'gerar_relatorio': 
        # Chama a função que lê o 'estabilidade_rede.json'
        gerar_relatorio_operadora()
    