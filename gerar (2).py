import asyncio, datetime, math, os, random, subprocess, textwrap
from PIL import Image, ImageDraw, ImageFont

LENDAS = [
    ("Curupira", (210, 70, 40), ["Ouviu um assovio na mata?", "Cuidado por onde anda.", "É o Curupira, de cabelos de fogo.", "Seus pés são virados para trás.", "Ele confunde quem caça na floresta.", "E você, entraria nessa mata?"]),
    ("Boto", (230, 130, 170), ["Um moço de branco chegou à festa.", "Ele não tira o chapéu.", "Dizem que é o boto cor-de-rosa.", "Dança a noite inteira.", "Antes do sol, volta para o rio.", "E você, dançaria com ele?"]),
    ("Lobisomem", (150, 110, 80), ["Ouviu um uivo na estrada?", "Feche a janela.", "A lua cheia chegou.", "Dizem que um homem vira fera.", "Ele corre até o galo cantar.", "E você, sairia agora?"]),
]
L, A = 720, 1280
FPS = 24
K = (8, 10, 22)
nome, cor, frases = LENDAS[datetime.date.today().toordinal() % len(LENDAS)]
fonte = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf", 40)


def rodar(*args):
    subprocess.run(args, check=True)


def duracao(arquivo):
    saida = subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", arquivo])
    return float(saida)


async def narrar():
    import edge_tts
    for n, frase in enumerate(frases):
        await edge_tts.Communicate(frase, "pt-BR-AntonioNeural", rate="-8%").save(f"f{n}.mp3")


def quadro(t, frase):
    img = Image.new("RGB", (L, A), (18, 22, 54))
    d = ImageDraw.Draw(img)
    random.seed(7)
    for _ in range(80):
        x, y = random.randrange(L), random.randrange(600)
        d.ellipse([x, y, x + 4, y + 4], fill=(230, 230, 200))
    d.ellipse([440, 300, 640, 500], fill=(245, 232, 185), outline=K, width=6)
    for x in range(-60, L, 120):
        h = 200 + (x * 7 % 140)
        d.polygon([(x, 900), (x + 80, 880 - h), (x + 160, 900)], fill=(10, 36, 34))
    d.rectangle([0, 880, L, A], fill=(24, 44, 34))
    y = 760 + math.sin(t * 2) * 14
    d.polygon([(250, y), (470, y), (540, y + 360), (180, y + 360)], fill=(36, 28, 50), outline=K)
    d.ellipse([240, y - 170, 480, y + 60], fill=cor, outline=K, width=8)
    for x in (305, 415):
        d.ellipse([x - 32, y - 90, x + 32, y - 40], fill=(255, 215, 70), outline=K, width=5)
        d.ellipse([x - 8, y - 88, x + 8, y - 42], fill=K)
    d.multiline_text((360, 190), textwrap.fill(frase, 26), font=fonte, fill=(255, 245, 215), anchor="mm", align="center", stroke_width=6, stroke_fill=K)
    return img


def montar():
    duracoes = []
    for n in range(len(frases)):
        rodar("ffmpeg", "-y", "-loglevel", "error", "-i", f"f{n}.mp3", "-af", "apad=pad_dur=0.3", "-ar", "44100", "-ac", "1", f"f{n}.wav")
        duracoes.append(duracao(f"f{n}.wav"))
    with open("lista.txt", "w") as lista:
        lista.writelines(f"file 'f{n}.wav'\n" for n in range(len(frases)))
    rodar("ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-i", "lista.txt", "voz.wav")
    os.makedirs("site", exist_ok=True)
    video = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{L}x{A}", "-r", str(FPS), "-i", "-", "-i", "voz.wav", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", "-movflags", "+faststart", "site/video.mp4"], stdin=subprocess.PIPE)
    t = 0.0
    for frase, dur in zip(frases, duracoes):
        for _ in range(round(dur * FPS)):
            video.stdin.write(quadro(t, frase).tobytes())
            t += 1 / FPS
    video.stdin.close()
    if video.wait() != 0:
        raise SystemExit("Falha ao montar o vídeo")
    with open("site/index.html", "w", encoding="utf-8") as pagina:
        pagina.write(f'<meta charset="utf-8"><meta name="viewport" content="width=device-width">'
                     f'<body style="background:#111;color:#fff;text-align:center;font-family:sans-serif">'
                     f'<h2>{nome}</h2><video src="video.mp4?v={os.environ.get("GITHUB_RUN_ID", "1")}" controls playsinline style="max-width:100%;max-height:80vh"></video>')


if __name__ == "__main__":
    asyncio.run(narrar())
    montar()
