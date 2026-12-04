# Burger Rush

Jogo 2D feito em Python com Pygame. Colete itens, desvie dos inimigos e tente vencer!

## Objetivo

- Colete 10 itens para vencer.
- Voce comeca com 3 vidas.
- Colidir com um inimigo faz perder uma vida. Depois do dano, ha um curto periodo de invulnerabilidade.
- A partida termina quando as vidas acabam.

## Controles

| Acao | Teclas |
|---|---|
| Mover | `W`, `A`, `S`, `D` ou setas |
| Iniciar | `Enter` ou `Espaco` |
| Reiniciar apos o fim | `R` |
| Voltar ao menu apos o fim | `M` |

## Requisitos

- Python 3
- Pygame
- Pillow

## Executar pelo codigo-fonte

No terminal, a partir da pasta do projeto, instale as dependencias:

```powershell
py -m pip install -r requirements.txt
```

Inicie o jogo:

```powershell
py main.py
```

## Gerar um executavel no Windows

Instale o PyInstaller:

```powershell
py -m pip install pyinstaller
```

Na pasta do projeto, execute:

```powershell
py -m PyInstaller --noconfirm --onefile --windowed --name "Burger Rush" --add-data "assets;assets" main.py
```

O executavel sera criado em `dist/Burger Rush.exe`. A pasta `build` contem arquivos temporarios da compilacao e pode ser apagada.

## Arquivos principais

- `main.py`: codigo do jogo.
- `assets/`: imagens, animacoes e sons.
- `requirements.txt`: dependencias Python.
- `Burger Rush.spec`: configuracao do PyInstaller.
