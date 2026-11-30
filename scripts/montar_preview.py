"""Monta a prévia local da página de links (abre com duplo clique, sem servidor).

Gera, na pasta do projeto:
  - pagina-preview.html : a página com dados e ícones embutidos (não depende de fetch)
  - Preview - Links Ascen.html : moldura com celular (iPhone Pro) e desktop lado a lado
Uso: python scripts/montar_preview.py
"""
import json
import pathlib

RAIZ = pathlib.Path(__file__).resolve().parent.parent
html = (RAIZ / "index.html").read_text(encoding="utf-8")
dados = json.loads((RAIZ / "data.json").read_text(encoding="utf-8"))
icones = {p.stem: p.read_text(encoding="utf-8") for p in (RAIZ / "assets" / "icons").glob("*.svg")}

injeta = "<script>window.__PREVIA=true;window.__DADOS=%s;window.__ICONES=%s;</script>" % (
    json.dumps(dados, ensure_ascii=False), json.dumps(icones, ensure_ascii=False))
(RAIZ / "pagina-preview.html").write_text(html.replace("<!--DADOS-->", injeta), encoding="utf-8")

moldura = """<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Prévia · Links Ascen</title>
<link href="https://fonts.googleapis.com/css2?family=Hanken+Grotesk:wght@400;600&display=swap" rel="stylesheet">
<style>
*{box-sizing:border-box;margin:0;padding:0}
body{font-family:"Hanken Grotesk",system-ui,sans-serif;background:#05101c;color:#fff;min-height:100vh}
.barra{position:sticky;top:0;z-index:5;display:flex;align-items:center;justify-content:space-between;gap:16px;padding:14px 24px;background:rgba(5,16,28,.92);backdrop-filter:blur(8px);border-bottom:1px solid rgba(255,255,255,.08)}
.barra b{font-weight:600}.barra span{color:rgba(255,255,255,.55);font-size:13px}
.abas{display:flex;gap:6px;background:rgba(255,255,255,.05);padding:4px;border-radius:999px}
.abas button{font:inherit;font-size:14px;color:#fff;background:none;border:0;padding:8px 16px;border-radius:999px;cursor:pointer}
.abas button.on{background:#FF6600}
.palco{display:flex;justify-content:center;align-items:flex-start;gap:48px;padding:36px 24px 60px;flex-wrap:wrap}
.cel{width:417px;height:876px;border-radius:64px;padding:12px;background:linear-gradient(145deg,#3a3d42,#1b1c1f);box-shadow:0 0 0 2px #55585e,0 40px 90px rgba(0,0,0,.6);position:relative;flex:0 0 auto}
.cel::before{content:"";position:absolute;top:24px;left:50%;width:124px;height:36px;margin-left:-62px;background:#000;border-radius:20px;z-index:3}
.cel iframe{width:393px;height:852px;border:0;border-radius:52px;background:#0A1A2E;display:block}
.desk{flex:1 1 900px;max-width:1280px;border-radius:12px;overflow:hidden;box-shadow:0 30px 80px rgba(0,0,0,.55);border:1px solid rgba(255,255,255,.1)}
.desk .topo{height:36px;background:#1c2530;display:flex;align-items:center;gap:8px;padding:0 14px}
.desk .topo i{width:11px;height:11px;border-radius:50%;background:#3a4652;display:block}
.desk .topo em{font-style:normal;font-size:12px;color:rgba(255,255,255,.6);background:#0f1822;border-radius:6px;padding:4px 12px;margin-left:12px}
.desk iframe{width:100%;height:860px;border:0;display:block}
.legenda{text-align:center;color:rgba(255,255,255,.5);font-size:13px;margin-top:14px}
body.so-cel .desk,body.so-desk .cel{display:none}
</style></head><body>
<div class="barra"><div><b>Prévia · links.ascencripto.com.br</b><br><span>Passe o mouse nos vídeos do Ascen Cast e do último vídeo para ver a prévia.</span></div>
<div class="abas"><button data-m="ambos" class="on">Lado a lado</button><button data-m="so-cel">Celular</button><button data-m="so-desk">Desktop</button></div></div>
<div class="palco">
  <div><div class="cel"><iframe src="pagina-preview.html" title="Celular"></iframe></div><p class="legenda">iPhone Pro · 393 × 852</p></div>
  <div class="desk"><div class="topo"><i></i><i></i><i></i><em>links.ascencripto.com.br</em></div><iframe src="pagina-preview.html" title="Desktop"></iframe></div>
</div>
<script>
document.querySelectorAll('.abas button').forEach(b=>b.onclick=()=>{document.querySelectorAll('.abas button').forEach(x=>x.classList.toggle('on',x===b));document.body.className=b.dataset.m==='ambos'?'':b.dataset.m;});
</script></body></html>"""
(RAIZ / "Preview - Links Ascen.html").write_text(moldura, encoding="utf-8")
print("ok")

# ---- Versão em arquivo único (para mandar por chat ou e-mail): tudo embutido, inclusive capas remotas ----
import base64, html as _html, re, urllib.request

def data_uri(raw, mime):
    return "data:%s;base64,%s" % (mime, base64.b64encode(raw).decode())

def baixa(url, largura=480):
    """Baixa e reduz a imagem (a capa da newsletter vem em PNG de vários MB)."""
    try:
        import io
        from PIL import Image
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=20) as r:
            im = Image.open(io.BytesIO(r.read())).convert("RGB")
        im.thumbnail((largura, largura))
        out = io.BytesIO(); im.save(out, "JPEG", quality=80, optimize=True)
        return out.getvalue()
    except Exception:
        return None

unico = (RAIZ / "pagina-preview.html").read_text(encoding="utf-8")
for p in sorted((RAIZ / "assets").rglob("*")):
    if p.suffix.lower() in (".png", ".jpg", ".jpeg") and p.name not in ("og-badge.png", "logo-horizontal.png"):
        rel = p.relative_to(RAIZ).as_posix()
        mime = "image/png" if p.suffix.lower() == ".png" else "image/jpeg"
        unico = unico.replace(rel, data_uri(p.read_bytes(), mime))
fav = data_uri((RAIZ / "favicon-32.png").read_bytes(), "image/png")
unico = unico.replace('href="favicon-32.png?v=1"', f'href="{fav}"').replace('href="apple-touch-icon.png?v=1"', f'href="{fav}"')

# Capas do YouTube e da newsletter: troca a URL remota por imagem embutida
remotas = {}
for v in ([dados.get("video")] if dados.get("video") else []) + dados.get("cast", []):
    for q in ("hqdefault", "mqdefault"):
        u = f"https://i.ytimg.com/vi/{v['id']}/{q}.jpg"
        b = baixa(u)
        if b: remotas[u] = data_uri(b, "image/jpeg")
for v in dados.get("shorts", []):
    u = f"https://i.ytimg.com/vi/{v['id']}/oar2.jpg"
    b = baixa(u, 360)
    if b: remotas[u] = data_uri(b, "image/jpeg")
if dados.get("research", {}).get("imagem"):
    b = baixa(dados["research"]["imagem"], 900)
    if b: remotas[dados["research"]["imagem"]] = data_uri(b, "image/jpeg")
if dados.get("newsletter", {}).get("imagem"):
    b = baixa(dados["newsletter"]["imagem"])
    if b: remotas[dados["newsletter"]["imagem"]] = data_uri(b, "image/jpeg")
unico = unico.replace("window.__ICONES=", "window.__IMAGENS=%s;window.__ICONES=" % json.dumps(remotas))
# A página usa window.__IMAGENS quando existir (só na prévia)
unico = unico.replace('src="https://i.ytimg.com/vi/${esc(id)}/hqdefault.jpg"', 'src="${IMG(`https://i.ytimg.com/vi/${id}/hqdefault.jpg`)}"')
unico = unico.replace('src="https://i.ytimg.com/vi/${esc(e.id)}/mqdefault.jpg"', 'src="${IMG(`https://i.ytimg.com/vi/${e.id}/mqdefault.jpg`)}"')
unico = unico.replace("$('news-capa').src = n.imagem", "$('news-capa').src = IMG(n.imagem)")

moldura_unica = moldura.replace('src="pagina-preview.html"', 'srcdoc="' + _html.escape(unico, quote=True) + '"')
moldura_unica = moldura_unica.replace("<title>Prévia · Links Ascen</title>", '<title>Prévia · Links Ascen</title>\n<link rel="icon" href="%s">' % fav)
(RAIZ / "Preview - Links Ascen (arquivo unico).html").write_text(moldura_unica, encoding="utf-8")
print("arquivo unico ok, imagens remotas embutidas:", len(remotas))
