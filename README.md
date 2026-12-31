# FaderDeck

Painel que abre no celular e controla o PC (volume, brilho, bloqueio, captura de tela, Discord) e uma TV Samsung. Também mostra CPU e memória e registra a estabilidade da internet.

<img src="imagens/faderdeck-pc.png" width="280" alt="Aba do PC, com uso de CPU e memória e botões de ação"> <img src="imagens/faderdeck-tv.png" width="280" alt="Aba da TV, com atalhos e controle remoto">

Python, Flask e Windows.

## Como abrir

```bash
pip install -r requirements.txt
python main.py
```

Abra no celular o endereço que aparece na janela (porta 5001), na mesma rede Wi-Fi. Para a TV, copie `tv_config.example.json` para `tv_config.json` e preencha o IP e o MAC.

## Atenção

O painel **não tem senha**: qualquer pessoa na mesma rede consegue usar os botões. Use só em casa e não abra a porta para a internet. O botão *Limpar RAM* fecha o Chrome e o Edge na hora.
