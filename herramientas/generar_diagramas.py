"""Genera los diagramas de flujo de SERVAE (diagramas/<id>.webp) a partir del campo `secuencia` de servicios.json.
Uso (desde la carpeta del repo):
  cd herramientas && npm i @fontsource/barlow-condensed @fontsource/manrope   # solo la primera vez
  pip install playwright pillow && python -m playwright install chromium        # solo la primera vez
  python herramientas/generar_diagramas.py            # todos
  python herramientas/generar_diagramas.py 90 91      # solo esas fichas
  python herramientas/generar_diagramas.py --png=png  # además guarda PNG para compartir
"""
import json,sys,html,io,os
from playwright.sync_api import sync_playwright
from PIL import Image
import re
HERE=os.path.dirname(os.path.abspath(__file__))+'/'
REPO=os.path.dirname(HERE.rstrip('/'))+'/'; W=HERE
F=W+'node_modules/@fontsource/'
_h=open(REPO+'index.html',encoding='utf8').read()
LOGO=re.search(r'--logo-cuervo:url\("([^"]+)"\)',_h).group(1); UTVT=re.search(r'--logo-utvt:url\("([^"]+)"\)',_h).group(1)
LADO={'aire':'Lado aire','tierra':'Lado tierra','mixto':'Aire y tierra'}
esc=lambda t:html.escape(t or '')
CSS=f"""
@font-face{{font-family:B;src:url(file://{F}barlow-condensed/files/barlow-condensed-latin-800-italic.woff2);font-weight:800;font-style:italic}}
@font-face{{font-family:B;src:url(file://{F}barlow-condensed/files/barlow-condensed-latin-700-italic.woff2);font-weight:700;font-style:italic}}
@font-face{{font-family:M;src:url(file://{F}manrope/files/manrope-latin-400-normal.woff2);font-weight:400}}
@font-face{{font-family:M;src:url(file://{F}manrope/files/manrope-latin-600-normal.woff2);font-weight:600}}
@font-face{{font-family:M;src:url(file://{F}manrope/files/manrope-latin-700-normal.woff2);font-weight:700}}
@font-face{{font-family:M;src:url(file://{F}manrope/files/manrope-latin-800-normal.woff2);font-weight:800}}
*{{box-sizing:border-box;margin:0}}
body{{width:1200px;font-family:M,sans-serif;background:#07170e}}
#d{{position:relative;overflow:hidden;padding:44px 52px 36px;color:#fff;
 background:radial-gradient(110% 90% at 75% 0%,#1c6a45 0%,#0f3d27 45%,#07170e 100%)}}
#d::before{{content:"";position:absolute;inset:0;opacity:.07;background-image:linear-gradient(#fff 1px,transparent 1px),linear-gradient(90deg,#fff 1px,transparent 1px);background-size:44px 44px}}
.top{{position:relative;display:flex;align-items:center;gap:12px;flex-wrap:wrap}}
.num{{font-family:B;font-weight:800;font-style:italic;font-size:26px;line-height:1;padding:6px 12px 5px;border:2px solid #45C46B;color:#7BE39A;background:rgba(0,0,0,.35);border-radius:4px}}
.chip{{font-size:14px;font-weight:700;padding:6px 13px;border-radius:999px;background:rgba(255,255,255,.1);border:1px solid rgba(255,255,255,.22);color:#E2EFE5}}
.chip.g{{background:#45C46B;color:#04210F;border-color:#45C46B}}
.kick{{position:relative;margin-top:22px;font-weight:800;font-size:13px;letter-spacing:.22em;color:#7BE39A;text-transform:uppercase}}
h1{{position:relative;font-family:B;font-weight:800;font-style:italic;text-transform:uppercase;font-size:58px;line-height:.9;margin-top:6px;max-width:22ch;text-wrap:balance}}
.en{{position:relative;margin-top:10px;color:#A9C3AF;font-size:17px;font-weight:600}}
.para{{position:relative;margin-top:14px;color:#E2EFE5;font-size:17px;line-height:1.5;max-width:62ch}}
.flow{{position:relative;display:grid;gap:30px 64px;margin-top:34px}}
.s{{position:relative;background:#F1F4F0;color:#141814;border-radius:18px;padding:18px 20px 18px;min-height:118px;box-shadow:0 18px 40px -22px rgba(0,0,0,.8);display:flex;flex-direction:column;gap:8px}}
.s .n{{font-family:B;font-weight:800;font-style:italic;font-size:46px;line-height:.8;color:#2BA94E}}
.s .t{{font-weight:800;font-size:19px;line-height:1.25}}
.s .tag{{position:absolute;top:14px;right:14px;font-size:11px;font-weight:800;letter-spacing:.14em;color:#0B4A21;background:#DBF2E1;border-radius:999px;padding:3px 9px}}
.s::after{{content:"";position:absolute;background:#7BE39A}}
.s::before{{content:"";position:absolute;width:0;height:0;border:9px solid transparent}}
.s.r::after{{left:100%;top:50%;width:46px;height:4px;margin-top:-2px;border-radius:2px}}
.s.r::before{{left:calc(100% + 44px);top:50%;margin-top:-9px;border-left:13px solid #7BE39A;border-right:0}}
.s.l::after{{right:100%;top:50%;width:46px;height:4px;margin-top:-2px;border-radius:2px}}
.s.l::before{{right:calc(100% + 44px);top:50%;margin-top:-9px;border-right:13px solid #7BE39A;border-left:0}}
.s.d::after{{top:100%;left:50%;height:16px;width:4px;margin-left:-2px;border-radius:2px}}
.s.d::before{{top:calc(100% + 14px);left:50%;margin-left:-9px;border-top:13px solid #7BE39A;border-bottom:0}}
.s.x::after,.s.x::before{{display:none}}
.foot{{position:relative;display:grid;grid-template-columns:1fr 1fr auto;gap:16px;margin-top:34px;align-items:stretch}}
.box{{background:rgba(0,0,0,.32);border:1px solid rgba(255,255,255,.16);border-radius:16px;padding:14px 18px}}
.box b{{display:block;font-size:12px;letter-spacing:.18em;color:#7BE39A;text-transform:uppercase;margin-bottom:4px}}
.box p{{font-size:15px;line-height:1.45;color:#EAF1EA}}
.brand{{display:flex;align-items:center;gap:12px;padding:10px 16px}}
.coin{{width:58px;height:58px;border-radius:50%;background:url("{LOGO}") center/cover;box-shadow:0 0 0 3px #45C46B}}
.wm{{display:block;width:92px;height:30px;background:url("{UTVT}") left center/contain no-repeat}}
.brand small{{display:block;font-family:B;font-style:italic;font-weight:800;font-size:22px;line-height:1;letter-spacing:.02em}}
.brand em{{display:block;font-style:normal;font-size:11px;color:#A9C3AF;margin-top:3px}}
.legal{{position:relative;margin-top:14px;font-size:12px;color:#8FA898;text-align:right}}
"""
def layout(n):
    cols = n if n<=4 else (3 if n<=6 else 4)
    pos=[];cls=[]
    for i in range(n):
        r,c=divmod(i,cols)
        cc=c if r%2==0 else cols-1-c
        pos.append((r+1,cc+1))
    for i in range(n):
        if i==n-1: cls.append('x');continue
        (r1,c1),(r2,c2)=pos[i],pos[i+1]
        cls.append('d' if r2!=r1 else ('r' if c2>c1 else 'l'))
    return cols,pos,cls
def page(s):
    st=s['secuencia'];n=len(st);cols,pos,cls=layout(n)
    cards=''.join(f'<div class="s {cls[i]}" style="grid-row:{pos[i][0]};grid-column:{pos[i][1]}">'
        +(f'<span class="tag">INICIO</span>' if i==0 else f'<span class="tag">FIN</span>' if i==n-1 else '')
        +f'<span class="n">{i+1:02d}</span><span class="t">{esc(t)}</span></div>' for i,t in enumerate(st))
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body><div id="d">
<div class="top"><span class="num">FICHA {s['numero']:03d}</span><span class="chip g">{esc(s['categoria'])}</span><span class="chip">{LADO.get(s['ubicacion']['lado'],'')}</span></div>
<div class="kick">Diagrama de flujo del servicio</div>
<h1>{esc(s.get('titulo') or s['nombreTecnico'])}</h1>
<div class="en">{esc(s['nombreIngles'])}</div>
<p class="para">{esc(s['descripcion'].get('paraQueSirve') or s['descripcion']['queEs'])}</p>
<div class="flow" style="grid-template-columns:repeat({cols},1fr)">{cards}</div>
<div class="foot"><div class="box"><b>¿Quién lo presta?</b><p>{esc(s['responsable']['quienLoPresta'])}</p></div>
<div class="box"><b>¿Dónde ocurre?</b><p>{esc(s['ubicacion']['zonaFisica'])}</p></div>
<div class="box brand"><span class="coin"></span><span><span class="wm"></span><small>SERVAE</small><em>Cuervos UTVT</em></span></div></div>
<div class="legal">Material didáctico · No sustituye la normativa vigente · zer0-hma.github.io/servae</div>
</div></body></html>"""
def run(nums=None, png_dir=None):
    d=json.load(open(REPO+'servicios.json'))
    os.makedirs(REPO+'diagramas',exist_ok=True)
    with sync_playwright() as p:
        b=p.chromium.launch(); pg=b.new_page(viewport={'width':1200,'height':800},device_scale_factor=1.5)
        for s in d:
            if nums and s['numero'] not in nums: continue
            open('/tmp/servae_diagrama.html','w',encoding='utf8').write(page(s))
            pg.goto('file://'+'/tmp/servae_diagrama.html'); pg.evaluate("document.fonts.ready")
            png=pg.locator('#d').screenshot()
            im=Image.open(io.BytesIO(png)).convert('RGB')
            im.save(REPO+f"diagramas/{s['id']}.webp",'WEBP',quality=86,method=4)
            if png_dir: im.save(f"{png_dir}/Ficha {s['numero']:03d} - {s['id']}.png")
            s['diagrama']=f"diagramas/{s['id']}.webp"
            print(s['numero'],im.size,flush=True)
        b.close()
    json.dump(d,open(REPO+'servicios.json','w'),ensure_ascii=False,indent=2)
if __name__=='__main__':
    nums=[int(a) for a in sys.argv[1:] if a.isdigit()] or None
    pd=next((a.split('=',1)[1] for a in sys.argv[1:] if a.startswith('--png=')),None)
    if pd: os.makedirs(pd,exist_ok=True)
    run(nums,pd)
