import math, os, random, subprocess
from PIL import Image, ImageDraw, ImageFont

TITULO = ["O CURUPIRA", "QUER MORAR", "COM ELES!"]
PARTE = "PARTE 1"
nome = "O Curupira em casa - Parte 1"
# (frase, cena): porta, sofa, sofa_curupira, votacao
CENAS = [
    ("Numa noite, alguém bateu na porta.", "porta"),
    ("Era o Curupira, cheio de malas.", "porta"),
    ("A Bia e o Téo levaram um susto.", "sofa"),
    ("Ele disse que a floresta estava barulhenta.", "sofa_curupira"),
    ("E pediu para ficar só uma noite.", "sofa_curupira"),
    ("Mas trouxe roupa para um ano inteiro.", "porta"),
    ("E agora, ele fica ou vai embora?", "votacao"),
    ("Comente e escolha a parte 2!", "votacao"),
]
frases = [f for f, _ in CENAS]
L, A, FPS = 720, 1280, 24
K = (38, 26, 46)
NEGRITO = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
F_TITULO = ImageFont.truetype(NEGRITO, 76)
F_LEGENDA = ImageFont.truetype(NEGRITO, 46)
F_BOTAO = ImageFont.truetype(NEGRITO, 38)


def caixa(d, b, cor, r=14, w=6):
    d.rounded_rectangle(b, radius=r, fill=cor, outline=K, width=w)


def bola(d, b, cor, w=6):
    d.ellipse(b, fill=cor, outline=K, width=w)


def sala(d):
    d.rectangle([0, 0, L, A], fill=(232, 224, 204))
    d.rectangle([0, 800, L, A], fill=(176, 128, 86))
    caixa(d, [430, 180, 660, 470], (150, 205, 245))
    d.line([545, 180, 545, 470], fill=K, width=6)
    d.line([430, 320, 660, 320], fill=K, width=6)
    bola(d, [580, 205, 635, 260], (255, 214, 90), 3)
    for x in (400, 645):
        caixa(d, [x, 165, x + 45, 490], (214, 112, 112))
    caixa(d, [50, 250, 180, 355], (245, 238, 220))
    d.polygon([(115, 330), (85, 295), (100, 280), (115, 295), (130, 280), (145, 295)], fill=(225, 70, 100))
    for i, c in enumerate([(70, 120, 220), (230, 80, 80), (245, 200, 60), (80, 170, 110)]):
        caixa(d, [55 + i * 32, 430, 83 + i * 32, 520], c, 4, 4)
    caixa(d, [40, 515, 260, 535], (140, 95, 60), 3, 4)


def rosto(d, x, y, falando, t, susto=False):
    pisca = (t % 3.1) < 0.12
    for dx in (-36, 36):
        if pisca:
            d.line([x + dx - 16, y, x + dx + 16, y], fill=K, width=7)
        elif susto:
            bola(d, [x + dx - 17, y - 20, x + dx + 17, y + 18], (255, 255, 255), 5)
            d.ellipse([x + dx - 6, y - 6, x + dx + 6, y + 6], fill=K)
        else:
            d.ellipse([x + dx - 10, y - 13, x + dx + 10, y + 13], fill=K)
        d.ellipse([x + dx * 1.7 - 20, y + 22, x + dx * 1.7 + 20, y + 42], fill=(242, 150, 140))
    abre = 6 + abs(math.sin(t * 13)) * 20 if falando else 6
    d.chord([x - 26, y + 30 - abre, x + 26, y + 30 + abre], 0, 180, fill=(120, 35, 55), outline=K, width=5)


def pessoa(d, x, y, camisa, cabelo, longo, t, falando, susto):
    y += math.sin(t * 3 + x) * 5
    if longo:
        caixa(d, [x - 115, y - 110, x + 115, y + 140], cabelo, 80)
    caixa(d, [x - 110, y + 90, x + 110, y + 420], camisa, 60)
    bola(d, [x - 92, y - 90, x + 92, y + 105], (240, 196, 160))
    if longo:
        d.chord([x - 100, y - 115, x + 100, y + 15], 180, 360, fill=cabelo, outline=K, width=6)
    else:
        for i in range(7):
            bola(d, [x - 108 + i * 28, y - 120 + abs(i - 3) * 9, x - 52 + i * 28, y - 55 + abs(i - 3) * 9], cabelo, 4)
    rosto(d, x, y, falando, t, susto)


def curupira(d, x, y, t, falando):
    y += abs(math.sin(t * 4)) * -12
    for i in range(9):
        a = math.pi + i * math.pi / 8
        px, py = x + math.cos(a) * 165, y + math.sin(a) * 175 + math.sin(t * 9 + i) * 10
        d.polygon([(x - 70 + i * 17, y - 30), (px, py), (x - 30 + i * 17, y - 60)], fill=(240, 110, 40), outline=K, width=5)
    caixa(d, [x - 90, y + 90, x + 90, y + 330], (80, 160, 90), 50)
    bola(d, [x - 100, y - 95, x + 100, y + 110], (198, 134, 96))
    rosto(d, x, y, falando, t)
    for dx in (-45, 45):
        caixa(d, [x + dx - 22, y + 320, x + dx + 22, y + 400], (198, 134, 96), 18)
        caixa(d, [x + dx - 22, y + 385, x + dx + 22, y + 455], (150, 95, 65), 18)


def mala(d, x, y, cor):
    caixa(d, [x - 30, y - 45, x + 30, y + 10], None, 14, 9)
    caixa(d, [x - 75, y, x + 75, y + 160], cor, 22)
    for dx in (-35, 35):
        d.line([x + dx, y + 15, x + dx, y + 145], fill=K, width=5)


def contorno(d, xy, texto, fonte, cor, borda=8):
    d.text(xy, texto, font=fonte, fill=cor, anchor="mm", stroke_width=borda, stroke_fill=K)


def legenda(d, frase, progresso):
    palavras = frase.upper().split()
    atual = min(int(progresso * len(palavras)), len(palavras) - 1)
    ini = atual // 3 * 3
    grupo = palavras[ini:ini + 3]
    largura = d.textlength(" ".join(grupo), font=F_LEGENDA)
    fonte = F_LEGENDA if largura < 660 else ImageFont.truetype(NEGRITO, int(46 * 660 / largura))
    x = 360 - d.textlength(" ".join(grupo), font=fonte) / 2
    for i, p in enumerate(grupo):
        d.text((x, 960), p, font=fonte, fill=(255, 214, 60) if ini + i == atual else (255, 255, 255), anchor="lm", stroke_width=7, stroke_fill=K)
        x += d.textlength(p + " ", font=fonte)


def quadro(t, n, frase, cena, progresso, tn):
    img = Image.new("RGB", (L, A))
    d = ImageDraw.Draw(img)
    sala(d)
    if cena == "porta":
        caixa(d, [150, 380, 520, 1010], (130, 86, 58))
        d.rectangle([175, 405, 495, 1005], fill=(40, 52, 92))
        curupira(d, 335, 600, t, True)
        for i, (x, c) in enumerate([(120, (225, 70, 100)), (560, (60, 130, 220)), (340, (60, 165, 100))]):
            if i < 2 or n > 0:
                mala(d, x, 1040 - (i == 2) * 90, c)
    else:
        caixa(d, [20, 680, 700, 1010], (62, 140, 110), 50)
        susto = n == 2
        if cena == "sofa_curupira":
            pessoa(d, 130, 720, (58, 100, 190), (100, 58, 38), False, t, False, False)
            curupira(d, 370, 640, t, True)
            pessoa(d, 600, 730, (140, 55, 160), (35, 26, 45), True, t, False, False)
        else:
            pessoa(d, 230, 680, (58, 100, 190), (100, 58, 38), False, t, n % 2 == 0, susto)
            pessoa(d, 500, 690, (140, 55, 160), (35, 26, 45), True, t, n % 2 == 1, susto)
        caixa(d, [0, 1070, L, 1300], (54, 122, 96), 40)
    if cena == "votacao":
        caixa(d, [70, 1070, 350, 1160], (60, 170, 90), 40)
        caixa(d, [370, 1070, 650, 1160], (220, 80, 80), 40)
        contorno(d, (210, 1115), "FICA", F_BOTAO, (255, 255, 255), 4)
        contorno(d, (510, 1115), "VAI EMBORA", F_BOTAO, (255, 255, 255), 4)
        rnd = random.Random(3)
        for i in range(60):
            x, y = rnd.randrange(L), (rnd.randrange(A) + t * rnd.randrange(120, 320)) % A
            d.rectangle([x, y, x + 12, y + 20], fill=rnd.choice([(255, 214, 60), (80, 180, 120), (230, 90, 120)]))
    z = 1.0 + 0.06 * min(tn / 3, 1) + (0.08 if n % 2 else 0)
    img = img.resize((L, A), box=((L - L / z) / 2, (A - A / z) * 0.6, (L + L / z) / 2, (A - A / z) * 0.6 + A / z))
    d = ImageDraw.Draw(img)
    if t < 2.6:
        for i, linha in enumerate(TITULO):
            contorno(d, (360, 110 + i * 92), linha, F_TITULO, (255, 190, 50) if i != 1 else (90, 180, 255), 12)
    elif t < 4.2:
        contorno(d, (360, 140), PARTE, F_TITULO, (90, 180, 255), 12)
    legenda(d, frase, progresso)
    return img


def duracao(arquivo):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", arquivo]))


def rodar(*args):
    subprocess.run(args, check=True)


def montar():
    duracoes = []
    for n in range(len(frases)):
        rodar("ffmpeg", "-y", "-loglevel", "error", "-i", f"f{n}.mp3", "-af", "apad=pad_dur=0.25", "-ar", "44100", "-ac", "1", f"f{n}.wav")
        duracoes.append(duracao(f"f{n}.wav"))
    with open("lista.txt", "w") as lista:
        lista.writelines(f"file 'f{n}.wav'\n" for n in range(len(frases)))
    rodar("ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-i", "lista.txt", "voz.wav")
    os.makedirs("site", exist_ok=True)
    video = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{L}x{A}", "-r", str(FPS), "-i", "-", "-i", "voz.wav", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", "-movflags", "+faststart", "site/video.mp4"], stdin=subprocess.PIPE)
    t = 0.0
    for n, ((frase, cena), dur) in enumerate(zip(CENAS, duracoes)):
        total = round(dur * FPS)
        for k in range(total):
            video.stdin.write(quadro(t, n, frase, cena, k / total, k / FPS).tobytes())
            t += 1 / FPS
    video.stdin.close()
    if video.wait() != 0:
        raise SystemExit("Falha ao montar o vídeo")
    with open("site/index.html", "w", encoding="utf-8") as pagina:
        pagina.write(f'<meta charset="utf-8"><meta name="viewport" content="width=device-width"><body style="background:#111;color:#fff;text-align:center;font-family:sans-serif"><h2>{nome}</h2><video src="video.mp4?v={os.environ.get("GITHUB_RUN_ID", "1")}" controls playsinline style="max-width:100%;max-height:80vh"></video>')
