import bpy, math, subprocess, asyncio, os
import edge_tts

FPS = 12
# (fala, cor da pedra, texto na tela)
CENAS = [
 ("No meu mundo, todo mundo tem um rank de poder.", (0.3,0.3,0.35), "NO MEU MUNDO..."),
 ("Aos quinze anos, cada pessoa toca numa pedra, e ela diz o poder e o nível.", (0.1,0.4,1), "A PEDRA DO PODER"),
 ("Meu melhor amigo tocou. Fogo, rank A! A vila inteira aplaudiu.", (1,0.25,0.02), "FOGO - RANK A"),
 ("Quando eu toquei, a pedra apagou. Riram de mim.", (0.02,0.02,0.02), "SEM PODER - RANK F?"),
 ("Até que ela rachou, e mostrou uma letra que ninguém nunca tinha visto.", (0.6,0.05,1), "RANK ???"),
 ("Comenta qual poder você queria que fosse o meu.", (0.6,0.05,1), "QUAL É O MEU PODER?"),
]

async def falar():
    for i,(t,_,_) in enumerate(CENAS):
        await edge_tts.Communicate(t, "pt-BR-AntonioNeural", rate="+8%").save(f"fala{i}.mp3")
asyncio.run(falar())

def duracao(f):
    return float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f]))

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

def mat(nome, cor, brilho=0.0):
    m = bpy.data.materials.new(nome); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*cor,1)
    em = "Emission Color" if "Emission Color" in b.inputs else "Emission"
    b.inputs[em].default_value = (*cor,1)
    b.inputs["Emission Strength"].default_value = brilho
    return m

def pintar(o, m):
    o.data.materials.append(m); return o

def esfera(loc, r, m):
    bpy.ops.mesh.primitive_uv_sphere_add(location=loc, radius=r)
    bpy.ops.object.shade_smooth()
    return pintar(bpy.context.object, m)

def cone(loc, r1, r2, h, m):
    bpy.ops.mesh.primitive_cone_add(location=loc, radius1=r1, radius2=r2, depth=h)
    return pintar(bpy.context.object, m)

def boneco(x, roupa, cabelo):
    pele = mat("pele",(0.8,0.5,0.35))
    partes = [cone((x,0,0.75),0.45,0.22,1.1,roupa), esfera((x,0,1.65),0.38,pele),
              esfera((x,0.07,1.82),0.37,cabelo)]
    for dx in (-0.13,0.13):
        partes.append(esfera((x+dx,-0.35,1.68),0.05,mat("olho",(0.01,0.01,0.01))))
    return partes

bpy.ops.mesh.primitive_plane_add(size=60); pintar(bpy.context.object, mat("chao",(0.04,0.12,0.05)))
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=0.8, location=(0,0.3,1.0))
pedra = bpy.context.object; pedra.scale = (0.8,0.8,1.4)
mp = mat("pedra",(0.3,0.3,0.35),1.5); pintar(pedra, mp)
for i in range(9):
    a = math.pi*i/8
    cone((5*math.cos(a), 3+2*math.sin(a), 1.2), 0.9, 0, 2.6, mat("arvore",(0.02,0.08,0.06)))

heroi = boneco(-1.35, mat("r1",(0.05,0.15,0.6)), mat("c1",(0.03,0.02,0.01)))
amigo = boneco(1.35, mat("r2",(0.6,0.05,0.03)), mat("c2",(0.5,0.2,0.02)))

luz = bpy.data.lights.new("sol","SUN"); luz.energy = 2
o = bpy.data.objects.new("sol",luz); sc.collection.objects.link(o); o.rotation_euler = (0.7,0.3,0)
brilho = bpy.data.lights.new("aura","POINT"); brilho.energy = 250
o = bpy.data.objects.new("aura",brilho); sc.collection.objects.link(o); o.location = (0,-1,1.8)
sc.world = bpy.data.worlds.new("ceu"); sc.world.use_nodes = True
sc.world.node_tree.nodes["Background"].inputs[0].default_value = (0.01,0.012,0.05,1)

cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam)
sc.camera = cam; cam.data.lens = 40; cam.rotation_euler = (math.radians(89),0,0)

def texto(corpo, z, tam):
    c = bpy.data.curves.new("t","FONT"); c.body = corpo; c.align_x = "CENTER"; c.size = tam
    o = bpy.data.objects.new("t",c); sc.collection.objects.link(o)
    o.parent = cam; o.location = (0, z, -5)
    c.materials.append(mat("txt",(1,1,1),2)); return o

legenda = texto("", 1.55, 0.2)
tempos = [duracao(f"fala{i}.mp3")+0.3 for i in range(len(CENAS))]
os.makedirs("frames", exist_ok=True)
sc.render.engine = "CYCLES"; sc.cycles.samples = 12; sc.cycles.use_denoising = False
sc.render.resolution_x, sc.render.resolution_y = 540, 960

n = 0
for i,(_,cor,tit) in enumerate(CENAS):
    b = mp.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*cor,1)
    b.inputs["Emission Color" if "Emission Color" in b.inputs else "Emission"].default_value = (*cor,1)
    brilho.color = cor; legenda.data.body = tit
    total = round(tempos[i]*FPS)
    for f in range(total):
        p = f/total
        cam.location = (0, -10 + 1.5*p, 2.0)
        pedra.rotation_euler.z = n*0.04
        s = 1 + 0.06*math.sin(n*0.8); pedra.scale = (0.8*s,0.8*s,1.4*s)
        sc.render.filepath = f"//frames/{n:05d}.png"
        sc.render.filepath = os.path.abspath(f"frames/{n:05d}.png")
        bpy.ops.render.render(write_still=True); n += 1
    subprocess.run(["ffmpeg","-y","-i",f"fala{i}.mp3","-af","apad","-t",str(total/FPS),"-ar","44100",f"a{i}.wav"], check=True)

open("lista.txt","w").write("".join(f"file 'a{i}.wav'\n" for i in range(len(CENAS))))
subprocess.run(["ffmpeg","-y","-f","concat","-i","lista.txt","voz.wav"], check=True)
subprocess.run(["ffmpeg","-y","-framerate",str(FPS),"-i","frames/%05d.png","-i","voz.wav",
    "-c:v","libx264","-pix_fmt","yuv420p","-vf","scale=1080:1920,fps=30","-c:a","aac","-shortest","episodio01.mp4"], check=True)
name: Mundo Rank
on: workflow_dispatch
jobs:
  video:
    runs-on: ubuntu-latest
    timeout-minutes: 300
    steps:
      - uses: actions/checkout@v4
      - run: sudo apt-get update && sudo apt-get install -y blender ffmpeg python3-pip
      - run: pip install --break-system-packages --target=deps edge-tts
      - run: PYTHONPATH=$PWD/deps blender -b --python-use-system-env --python-exit-code 1 -P mundo_rank.py
      - uses: actions/upload-artifact@v4
        with:
          name: episodio01
          path: episodio01.mp4
