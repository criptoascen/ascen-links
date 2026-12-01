"""Gera a imagem de compartilhamento (1200x630) de uma página pessoal.
Uso: python3 scripts/og_pessoal.py <foto_rosto> "<Nome>" "<subtítulo>" assets/og-<slug>.jpg"""
import sys, base64, asyncio, pathlib
from playwright.async_api import async_playwright
foto, nome, sub, saida = sys.argv[1:5]
raiz = pathlib.Path(__file__).resolve().parent.parent
b64 = lambda p: base64.b64encode(open(p, 'rb').read()).decode()
html = f'''<html><head><link href="https://fonts.googleapis.com/css2?family=Gelasio:wght@700&family=Hanken+Grotesk:wght@400;500&display=swap" rel="stylesheet">
<style>body{{margin:0;width:1200px;height:630px;overflow:hidden;font-family:"Hanken Grotesk",sans-serif;
background:radial-gradient(ellipse 60% 70% at 50% 38%,#1c3a5a 0%,#0e2036 55%,#081526 100%);position:relative}}
.wm{{position:absolute;right:-60px;bottom:-175px;width:430px;opacity:.06}}
.glow{{position:absolute;left:0;right:0;bottom:0;height:140px;background:linear-gradient(transparent,rgba(242,112,33,.08))}}
.c{{position:absolute;left:0;right:0;top:104px;text-align:center}}
.av{{width:236px;height:236px;border-radius:50%;padding:5px;background:linear-gradient(135deg,#FF6600,#C9A96E);display:inline-block;box-shadow:0 12px 40px rgba(0,0,0,.45)}}
.av img{{width:236px;height:236px;border-radius:50%;object-fit:cover;display:block}}
h1{{font-family:Gelasio,serif;color:#FF6600;font-size:58px;margin:26px 0 8px;letter-spacing:.5px}}
p{{color:#dfe6ee;font-size:24px;margin:0}}
.m{{margin-top:26px;display:inline-flex;align-items:center;gap:12px;color:#C9A96E;letter-spacing:4px;font-size:18px;font-weight:500}}
.m img{{width:30px;height:30px;border-radius:6px}}</style></head><body>
<img class="wm" src="data:image/png;base64,{b64(raiz/'assets/marca-dagua.png')}"><div class="glow"></div>
<div class="c"><span class="av"><img src="data:image/jpeg;base64,{b64(foto)}"></span><h1>{nome}</h1><p>{sub}</p>
<div class="m"><img src="data:image/png;base64,{b64(raiz/'assets/badge-256.png')}">ASCEN CRIPTO</div></div></body></html>'''
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg = await b.new_page(viewport={'width': 1200, 'height': 630})
        await pg.set_content(html, wait_until='networkidle'); await pg.wait_for_timeout(500)
        await pg.screenshot(path=saida, type='jpeg', quality=88)
        await b.close()
asyncio.run(main())
