# Burger Rush

Jogo 2D feito em Python com Pygame. Colete itens, desvie dos inimigos e tente vencer!

<p align="center">
  <img src="screenshots/menu.png" alt="Tela inicial do Burger Rush" width="305">
  <img src="screenshots/burgerush.gif" alt="Gameplay do Burger Rush" width="320">
</p>

## Objetivo

- Colete 10 itens para vencer.
- Você começa com 3 vidas.
- Colidir com um inimigo faz perder uma vida. Depois do dano, há um curto período de invulnerabilidade.
- A partida termina quando as vidas acabam.

## Controles

| Ação | Teclas |
|---|---|
| Mover | `W`, `A`, `S`, `D` ou setas |
| Iniciar | `Enter` ou `Espaço` |
| Reiniciar após o fim | `R` |
| Voltar ao menu após o fim | `M` |

## Requisitos

- Python 3
- Pygame
- Pillow

## Executar pelo código-fonte

No terminal, a partir da pasta do projeto, instale as dependências:

```powershell
py -m pip install -r requirements.txt
```

Inicie o jogo:

```powershell
py main.py
```

## Gerar um executável no Windows

Instale o PyInstaller:

```powershell
py -m pip install pyinstaller
```

Na pasta do projeto, execute:

```powershell
py -m PyInstaller --noconfirm --onefile --windowed --name "Burger Rush" --add-data "assets;assets" main.py
```

O executável será criado em `dist/Burger Rush.exe`. A pasta `build` contém arquivos temporários da compilação e pode ser apagada.

## Arquivos principais

- `main.py`: código do jogo.
- `assets/`: imagens, animações e sons.
- `requirements.txt`: dependências Python.
- `Burger Rush.spec`: configuração do PyInstaller.
