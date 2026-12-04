import glob
import os
import random
import sys
from PIL import Image, ImageSequence
import pygame

if getattr(sys, "frozen", False):
    BASE_DIR = getattr(sys, "_MEIPASS", os.path.dirname(sys.executable))
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))

ASSETS_DIR = os.path.join(BASE_DIR, "assets")

LARGURA = 800
ALTURA = 600
FPS = 60
META_ITENS = 10
VIDAS_INICIAIS = 3
TAMANHO_JOGADOR_SPRITE = (88, 88)
TAMANHO_COMIDA_SPRITE = (54, 54)
TAMANHO_COMIDA_COLISAO = (32, 32)


def carregar_imagem(nome_arquivo, tamanho):
    caminho = os.path.join(ASSETS_DIR, nome_arquivo)
    if os.path.isfile(caminho):
        img = pygame.image.load(caminho).convert_alpha()
        return pygame.transform.scale(img, tamanho)
    return None


def carregar_animacao_gif(nome_arquivo, tamanho):
    caminho = os.path.join(ASSETS_DIR, "mon3_ani", nome_arquivo)
    frames = []
    duracoes = []
    with Image.open(caminho) as gif:
        for quadro in ImageSequence.Iterator(gif):
            duracoes.append(max(1, int(quadro.info.get("duration", 100))))
            imagem = quadro.convert("RGBA")
            cor_fundo = imagem.getpixel((0, 0))[:3]
            pixels = imagem.load()
            for y in range(imagem.height):
                for x in range(imagem.width):
                    if pixels[x, y][:3] == cor_fundo:
                        pixels[x, y] = (0, 0, 0, 0)
            surface = pygame.image.fromstring(imagem.tobytes(), imagem.size, "RGBA")
            frames.append(pygame.transform.scale(surface, tamanho))
    return frames, duracoes


def carregar_som(nome_arquivo):
    caminho = os.path.join(ASSETS_DIR, nome_arquivo)
    if os.path.isfile(caminho):
        try:
            return pygame.mixer.Sound(caminho)
        except pygame.error:
            return None
    return None


def carregar_spritesheet_horizontal(caminho_arquivo, num_frames, tamanho_frame):
    """Recorta uma tira horizontal com N frames e redimensiona cada frame."""
    if not os.path.isfile(caminho_arquivo):
        return []
    sheet = pygame.image.load(caminho_arquivo).convert_alpha()
    larg_total, alt_total = sheet.get_size()
    larg_frame = larg_total // num_frames
    frames = []
    for i in range(num_frames):
        sub = sheet.subsurface(pygame.Rect(i * larg_frame, 0, larg_frame, alt_total))
        frames.append(pygame.transform.scale(sub, tamanho_frame))
    return frames


def carregar_animacoes_inimigos(tamanho_frame=(46, 46), num_frames=12):
    """Carrega animações de inimigos a partir de arquivos 01-soap.png, 05-fire.png etc. em assets/."""
    animacoes = []
    padrao = os.path.join(ASSETS_DIR, "[0-9][0-9]-*.png")
    for caminho in sorted(glob.glob(padrao)):
        frames = carregar_spritesheet_horizontal(caminho, num_frames, tamanho_frame)
        if frames:
            animacoes.append(frames)
    return animacoes


def iniciar_musica_fundo():
    """Toca música de fundo em loop se existir musica.mp3 ou musica.ogg em assets/."""
    for nome in ("chip.ogg", "musica.mp3", "musica.ogg", "musica.ogg.ogg", "fundo.mp3", "fundo.ogg"):
        caminho = os.path.join(ASSETS_DIR, nome)
        if os.path.isfile(caminho):
            try:
                pygame.mixer.music.load(caminho)
                pygame.mixer.music.set_volume(0.35)
                pygame.mixer.music.play(-1)  # -1 = loop infinito
                return
            except pygame.error:
                pass


def main():
    pygame.init()
    try:
        pygame.mixer.init()
    except pygame.error:
        pass

    tela = pygame.display.set_mode((LARGURA, ALTURA))
    pygame.display.set_caption("Burger Rush")
    relogio = pygame.time.Clock()

    fonte_titulo = pygame.font.SysFont("arial", 42, bold=True)
    fonte_texto = pygame.font.SysFont("arial", 22)
    fonte_hud = pygame.font.SysFont("arial", 20, bold=True)
    painel_resultado = pygame.Surface((680, 300), pygame.SRCALPHA)
    painel_resultado.fill((12, 15, 24, 210))

    img_fundo = carregar_imagem("fundo.png", (LARGURA, ALTURA))
    img_jogador = carregar_imagem("jogador.png", TAMANHO_JOGADOR_SPRITE)
    img_item = carregar_imagem("comida.png", TAMANHO_COMIDA_SPRITE)
    animacoes_jogador = {
        "idle": carregar_animacao_gif("mon3_idle.gif", TAMANHO_JOGADOR_SPRITE),
        "attack": carregar_animacao_gif("mon3_attack.gif", TAMANHO_JOGADOR_SPRITE),
    }
    animacoes_jogador_esquerda = {
        nome: ([pygame.transform.flip(frame, True, False) for frame in frames], duracoes)
        for nome, (frames, duracoes) in animacoes_jogador.items()
    }
    animacoes_inimigos = carregar_animacoes_inimigos(tamanho_frame=(46, 46), num_frames=12)

    som_coleta = carregar_som("coleta.wav") or carregar_som("coleta.mp3")
    som_dano = carregar_som("dano.wav") or carregar_som("dano.mp3")
    iniciar_musica_fundo()

    estado = "MENU"  # MENU, JOGANDO, VITORIA, DERROTA

    jogador = pygame.Rect(LARGURA // 2 - 24, ALTURA - 85, 48, 48)
    vel_jogador = 5.5
    jogador_direcao = 1
    jogador_animacao = "idle"
    jogador_frame = 0
    jogador_anim_timer = 0
    jogador_ataque_timer = 0
    vidas = VIDAS_INICIAIS
    itens_coletados = 0
    invencivel_timer = 0

    def pos_aleatoria(larg, alt, margem_topo=65):
        return pygame.Rect(
            random.randint(20, LARGURA - larg - 20),
            random.randint(margem_topo, ALTURA - alt - 20),
            larg,
            alt,
        )

    def novo_inimigo():
        rect = pos_aleatoria(46, 46)
        vx = random.choice([-3.5, -2.8, 2.8, 3.5])
        vy = random.choice([-3.2, -2.5, 2.5, 3.2])
        frames = random.choice(animacoes_inimigos) if animacoes_inimigos else None
        return {
            "rect": rect,
            "vx": vx,
            "vy": vy,
            "frames": frames,
            "frame_idx": random.randint(0, 11),
            "anim_timer": 0,
        }

    item = pos_aleatoria(*TAMANHO_COMIDA_COLISAO)
    inimigos = [novo_inimigo() for _ in range(4)]

    def reiniciar_partida():
        nonlocal vidas, itens_coletados, invencivel_timer, item, inimigos
        jogador.topleft = (LARGURA // 2 - 24, ALTURA - 85)
        vidas = VIDAS_INICIAIS
        itens_coletados = 0
        invencivel_timer = 0
        item = pos_aleatoria(*TAMANHO_COMIDA_COLISAO)
        inimigos = [novo_inimigo() for _ in range(4)]

    rodando = True
    while rodando:
        delta_ms = relogio.tick(FPS)

        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                rodando = False
            if evento.type == pygame.KEYDOWN:
                if estado == "MENU" and evento.key in (pygame.K_RETURN, pygame.K_SPACE):
                    reiniciar_partida()
                    estado = "JOGANDO"
                elif estado in ("VITORIA", "DERROTA") and evento.key == pygame.K_r:
                    reiniciar_partida()
                    estado = "JOGANDO"
                elif estado in ("VITORIA", "DERROTA") and evento.key == pygame.K_m:
                    estado = "MENU"

        if img_fundo:
            tela.blit(img_fundo, (0, 0))
        else:
            tela.fill((22, 26, 36))

        if estado == "MENU":
            painel = pygame.Surface((680, 340), pygame.SRCALPHA)
            painel.fill((12, 15, 24, 210))
            tela.blit(painel, (60, 110))

            titulo = fonte_titulo.render("BURGER RUSH", True, (240, 244, 248))
            sub = fonte_texto.render(
                f"Objetivo: colete {META_ITENS} itens sem perder as {VIDAS_INICIAIS} vidas",
                True,
                (180, 210, 255),
            )
            c1 = fonte_texto.render("Mover: Setas ou WASD", True, (255, 220, 120))
            c2 = fonte_texto.render("Iniciar jogo: ENTER ou ESPAÇO", True, (130, 240, 165))
            c3 = fonte_texto.render("Reiniciar / Menu no fim: R / M", True, (210, 215, 225))

            tela.blit(titulo, titulo.get_rect(center=(LARGURA // 2, 160)))
            tela.blit(sub, sub.get_rect(center=(LARGURA // 2, 220)))
            tela.blit(c1, c1.get_rect(center=(LARGURA // 2, 295)))
            tela.blit(c2, c2.get_rect(center=(LARGURA // 2, 335)))
            tela.blit(c3, c3.get_rect(center=(LARGURA // 2, 375)))

        elif estado == "JOGANDO":
            teclas = pygame.key.get_pressed()
            if teclas[pygame.K_LEFT] or teclas[pygame.K_a]:
                jogador.x -= vel_jogador
                jogador_direcao = -1
            if teclas[pygame.K_RIGHT] or teclas[pygame.K_d]:
                jogador.x += vel_jogador
                jogador_direcao = 1
            if teclas[pygame.K_UP] or teclas[pygame.K_w]:
                jogador.y -= vel_jogador
            if teclas[pygame.K_DOWN] or teclas[pygame.K_s]:
                jogador.y += vel_jogador

            jogador.clamp_ip(pygame.Rect(0, 50, LARGURA, ALTURA - 50))

            jogador_ataque_timer = max(0, jogador_ataque_timer - delta_ms)
            animacao = "attack" if jogador_ataque_timer > 0 else "idle"
            if animacao != jogador_animacao:
                jogador_animacao = animacao
                jogador_frame = 0
                jogador_anim_timer = 0
            animacoes_atuais = (
                animacoes_jogador_esquerda
                if jogador_direcao < 0
                else animacoes_jogador
            )
            frames_jogador, duracoes_jogador = animacoes_atuais[jogador_animacao]
            if frames_jogador:
                jogador_anim_timer += delta_ms
                while jogador_anim_timer >= duracoes_jogador[jogador_frame]:
                    jogador_anim_timer -= duracoes_jogador[jogador_frame]
                    jogador_frame = (jogador_frame + 1) % len(frames_jogador)

            if invencivel_timer > 0:
                invencivel_timer -= 1

            if jogador.colliderect(item):
                itens_coletados += 1
                jogador_ataque_timer = sum(animacoes_jogador["attack"][1])
                if som_coleta:
                    som_coleta.play()
                if itens_coletados >= META_ITENS:
                    estado = "VITORIA"
                else:
                    item = pos_aleatoria(*TAMANHO_COMIDA_COLISAO)
                    if len(inimigos) < 7:
                        inimigos.append(novo_inimigo())

            for ini in inimigos:
                r = ini["rect"]
                r.x += ini["vx"]
                r.y += ini["vy"]

                if r.left <= 0 or r.right >= LARGURA:
                    ini["vx"] *= -1
                    r.clamp_ip(pygame.Rect(0, 50, LARGURA, ALTURA - 50))
                if r.top <= 50 or r.bottom >= ALTURA:
                    ini["vy"] *= -1
                    r.clamp_ip(pygame.Rect(0, 50, LARGURA, ALTURA - 50))

                # Atualiza animação do inimigo (troca de frame a cada 5 ticks)
                if ini["frames"]:
                    ini["anim_timer"] += 1
                    if ini["anim_timer"] >= 5:
                        ini["anim_timer"] = 0
                        ini["frame_idx"] = (ini["frame_idx"] + 1) % len(ini["frames"])

                if invencivel_timer == 0 and jogador.colliderect(r):
                    vidas -= 1
                    invencivel_timer = FPS * 1
                    if som_dano:
                        som_dano.play()
                    if vidas <= 0:
                        estado = "DERROTA"
                        break

            if img_item:
                tela.blit(img_item, img_item.get_rect(center=item.center))
            else:
                pygame.draw.ellipse(tela, (255, 210, 50), item)

            for ini in inimigos:
                if ini["frames"]:
                    tela.blit(ini["frames"][ini["frame_idx"]], ini["rect"])
                else:
                    pygame.draw.rect(tela, (230, 75, 85), ini["rect"], border_radius=6)

            if invencivel_timer == 0 or (invencivel_timer // 6) % 2 == 0:
                if frames_jogador:
                    sprite = frames_jogador[jogador_frame]
                    tela.blit(sprite, sprite.get_rect(center=jogador.center))
                elif img_jogador:
                    tela.blit(img_jogador, img_jogador.get_rect(center=jogador.center))
                else:
                    pygame.draw.rect(tela, (80, 190, 255), jogador, border_radius=8)

            pygame.draw.rect(tela, (15, 18, 26), (0, 0, LARGURA, 50))
            hud = fonte_hud.render(
                f"Itens: {itens_coletados}/{META_ITENS}    |    Vidas: {vidas}",
                True,
                (240, 244, 248),
            )
            tela.blit(hud, (20, 14))

        elif estado == "VITORIA":
            tela.blit(painel_resultado, (60, 150))
            msg = fonte_titulo.render("VOCÊ VENCEU!", True, (110, 240, 150))
            det = fonte_texto.render(
                f"Você coletou todos os {META_ITENS} itens!", True, (230, 235, 245)
            )
            acao = fonte_texto.render(
                "Pressione R para jogar novamente ou M para o menu", True, (255, 220, 120)
            )
            tela.blit(msg, msg.get_rect(center=(LARGURA // 2, 210)))
            tela.blit(det, det.get_rect(center=(LARGURA // 2, 270)))
            tela.blit(acao, acao.get_rect(center=(LARGURA // 2, 340)))

        elif estado == "DERROTA":
            tela.blit(painel_resultado, (60, 150))
            msg = fonte_titulo.render("GAME OVER", True, (245, 95, 105))
            det = fonte_texto.render(
                f"Você coletou {itens_coletados}/{META_ITENS} itens antes de perder as vidas.",
                True,
                (230, 235, 245),
            )
            acao = fonte_texto.render(
                "Pressione R para tentar novamente ou M para o menu", True, (255, 220, 120)
            )
            tela.blit(msg, msg.get_rect(center=(LARGURA // 2, 210)))
            tela.blit(det, det.get_rect(center=(LARGURA // 2, 270)))
            tela.blit(acao, acao.get_rect(center=(LARGURA // 2, 340)))

        pygame.display.flip()

    pygame.mixer.music.stop()
    pygame.quit()


if __name__ == "__main__":
    main()