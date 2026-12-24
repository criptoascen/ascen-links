"""Gera as páginas pessoais (p/<slug>/index.html) a partir do index.html da Ascen:
reaproveita o CSS e o script (contador, ícones, vídeos) e troca o conteúdo e as cores."""
import re, json, pathlib, sys
RAIZ = pathlib.Path(__file__).resolve().parent.parent
base = (RAIZ / 'ascen.html').read_text()
css = re.search(r'<style>(.*?)</style>', base, re.S).group(1)
js = re.search(r'<script>\n\{(.*)\}\n</script>', base, re.S).group(1)

# Script tolerante a blocos ausentes (as páginas pessoais não têm todos)
trocas = [
  ("if (d.video) {", "if (d.video && $('video')) {"),
  ("} else $('sec-video').remove();", "} else $('sec-video')?.remove();"),
  ("if (d.cast && d.cast.length) {", "if (d.cast && d.cast.length && $('cast-video')) {"),
  ("} else $('sec-cast').remove();", "} else $('sec-cast')?.remove();"),
  ("if (d.tiktok && d.tiktok.length) {", "if (d.tiktok && d.tiktok.length && $('vt-trilho')) {"),
  ("} else $('sec-vt').remove();", "} else $('sec-vt')?.remove();"),
  ("if (d.instagram && d.instagram.length) {", "if (d.instagram && d.instagram.length && $('instagram')) {"),
  ("if (d.newsletter) {", "if (d.newsletter && $('news-link')) {"),
  ("if (d.research) {", "if (d.research && $('res-data')) {"),
  ("} else $('res-capa-link').remove();", "} else $('res-capa-link')?.remove();"),
  ("$('ano').textContent", "if ($('ano')) $('ano').textContent"),
  ("$('form-news').addEventListener", "$('form-news')?.addEventListener"),
  ("$('abrir-contato').addEventListener", "$('abrir-contato')?.addEventListener"),
  ("$('form-contato').addEventListener", "$('form-contato')?.addEventListener"),
  ("const form = e.target, dados = Object.fromEntries(new FormData(form));", "const form = e.target, dados = Object.fromEntries(new FormData(form)); dados.mensagem = '[via página de ' + PAGINA.titulo + '] ' + (dados.mensagem || '');"),
  ("const url = 'https://links.ascencripto.com.br/';", "const url = PAGINA.url;"),
  ("await navigator.share({ title: 'Ascen Cripto', url })", "await navigator.share({ title: PAGINA.titulo, url })"),
  ("f.append(c.campos.chave, chave);", "f.append(c.campos.chave, PAGINA.prefixo + chave);"),
  ("const UTM = 'utm_source=links&utm_medium=bio&utm_campaign=links-ascen';", "const UTM = PAGINA.utm;"),
]
for a, b in trocas:
    assert a in js, a
    js = js.replace(a, b)

MARCAS = re.search(r'(<section id="marcas" class="rv">.*?</section>)', base, re.S).group(1)
ICO_LI = {
  'ascen': '<img src="/assets/badge-256.png" alt="" width="34" height="34">',
  'formacao': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M22 10 12 5 2 10l10 5 10-5Z"/><path d="M6 12v5c3 2 9 2 12 0v-5"/></svg>',
}
CAST_AUTO = re.search(r'(<section id="sec-cast" class="rv">.*?</section>)', base, re.S).group(1).replace('<div id="cast-lista" style="margin-top:12px"></div>', '<div id="cast-lista" hidden></div>').replace('Todos no YouTube', 'YouTube').replace('Ouvir no Spotify', 'Spotify')
VT = re.search(r'(<section id="sec-vt" class="rv">.*?</section>)', base, re.S).group(1)
PRODUTOS = re.search(r'(<section class="rv">\s*<div class="olho">Produtos e serviços</div>.*?</section>)', base, re.S).group(1)

def ico_link(k, href, rotulo, ico):
    alvo = '' if href.startswith('mailto:') else ' target="_blank" rel="noopener"'
    return f'<a data-k="{k}" href="{href}"{alvo} aria-label="{rotulo}" data-ico="{ico}"></a>'

REDES_ASCEN = ''.join(ico_link('ascen-' + k, h, r, i) for k, h, r, i in [
  ('site', 'https://ascencripto.com.br/?utm_source=links&utm_medium=bio&utm_campaign=links-ascen', 'Site da Ascen Cripto', 'website'),
  ('instagram', 'https://www.instagram.com/ascen.cripto/', 'Instagram da Ascen', 'instagram'),
  ('youtube', 'https://www.youtube.com/@AscenCripto?sub_confirmation=1', 'YouTube da Ascen', 'youtube'),
  ('x', 'https://x.com/ascencripto', 'X da Ascen', 'x'),
  ('linkedin', 'https://www.linkedin.com/company/ascen-cripto', 'LinkedIn da Ascen', 'linkedin'),
  ('tiktok', 'https://www.tiktok.com/@ascen.cripto', 'TikTok da Ascen', 'tiktok'),
  ('telegram', 'https://t.me/ascencripto', 'Telegram da Ascen', 'telegram'),
  ('comunidade', 'https://chat.whatsapp.com/H9ZSOXIqtsI3YuynpOT6Y2', 'Comunidade Ascen no WhatsApp', 'users'),
])

YT = '<svg class="marca" viewBox="0 0 24 24" fill="#FF0033" aria-hidden="true"><path d="M23.498 6.186a3.016 3.016 0 0 0-2.122-2.136C19.505 3.545 12 3.545 12 3.545s-7.505 0-9.377.505A3.017 3.017 0 0 0 .502 6.186C0 8.07 0 12 0 12s0 3.93.502 5.814a3.016 3.016 0 0 0 2.122 2.136c1.871.505 9.376.505 9.376.505s7.505 0 9.377-.505a3.015 3.015 0 0 0 2.122-2.136C24 15.93 24 12 24 12s0-3.93-.502-5.814zM9.545 15.568V8.432L15.818 12l-6.273 3.568z"/></svg>'
SETA = '<svg class="seta-b" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12h14M13 6l6 6-6 6"/></svg>'

def pagina(p):
    utm = f"utm_source=links-{p['slug']}&utm_medium=bio&utm_campaign=links-{p['slug']}"
    import urllib.parse
    wa = f"https://wa.me/{p['whatsapp']}" if p.get('whatsapp') else 'https://wa.me/message/5CR5RNL3K3BZD1'
    wa_consult = wa + ('?text=' + urllib.parse.quote(p['msg_consultoria']) if p.get('whatsapp') else '')
    lista = list(p['redes'])
    if not p.get('sem_whatsapp'): lista.insert(0, ['whatsapp', wa, f"WhatsApp de {p['nome'].split()[0]}"])
    # e-mail logo depois do WhatsApp
    lista.sort(key=lambda r: {'whatsapp': 0, 'email': 1}.get(r[0], 2))
    redes = ''.join(ico_link(f"rede-{k}", h, r, k) for k, h, r in lista)
    blocos = []
    for b in p['blocos']:
        t = b['tipo']
        if t == 'consultoria':
            blocos.append(f'''<div class="card destaque pad rv">
  <div class="foto-topo"><img src="/assets/img/{b['foto']}" alt="{p['nome']}" width="1200" height="540"><span class="tag"><b>{p['nome']}</b> · {b['legenda']}</span></div>
  <div class="olho" style="margin:0 0 12px">Consultoria gratuita</div>
  <h2>Uma conversa sobre o seu portfólio, <em>sem&nbsp;custo.</em></h2>
  <p class="p">Cerca de 45 minutos com a Ascen para entender seus objetivos, seu perfil de risco e o que pode ser melhor estruturado na sua carteira.</p>
  <a class="btn btn-1 brilho" data-k="{'destaque-consultoria' if b.get('url') else 'destaque-consultoria-whatsapp'}" href="{b['url'] + '?' + utm + '&utm_content=destaque' if b.get('url') else wa_consult}" target="_blank" rel="noopener">Quero minha consultoria gratuita {SETA}</a>
</div>''')
        elif t == 'produto':
            blocos.append(f'''<section class="rv">
  <div class="olho">{b['olho']}</div>
  <div class="grade-prod">
    <a class="prod prod-largo" data-k="prod-{b['k']}" href="{b['href']}?{utm}" target="_blank" rel="noopener"><span class="pimg"><img src="/assets/prod/{b['img']}" alt="{b['nome']}" loading="lazy"></span><span class="pt"><b>{b['nome']}</b><span>{b['desc']}</span></span></a>
  </div>
</section>''')
        elif t == 'instagram':
            ig = f"https://www.instagram.com/{b['usuario']}/"
            dest = ''.join(f'<span class="ig-dest"><img src="/assets/ig-perfil/{d[0]}" alt="" loading="lazy"><span>{d[1]}</span></span>' for d in b.get('destaques', []))
            bio = '<br>'.join(b['bio'])
            num = f'<span class="ig-num"><span><b>{b["posts"]}</b> posts</span><span><b>{b["seguidores"]}</b> seguidores</span><span><b>{b["seguindo"]}</b> seguindo</span></span>' if b.get('numeros', True) else ''
            blocos.append(f'''<section class="rv">
  <div class="olho">Instagram</div>
  <a class="card ig-card" data-k="ig-perfil" href="{ig}" target="_blank" rel="noopener">
    <span class="ig-glifo" aria-hidden="true"></span>
    <span class="ig-perfil">
      <span class="ig-anel"><img src="/assets/ig-perfil/{b['avatar']}" alt="{p['nome']}" width="86" height="86"></span>
      <span class="ig-dados"><b class="ig-user">@{b['usuario']}{'<svg class="ig-ver" viewBox="0 0 40 40" width="18" height="18" aria-label="Verificado"><path fill="#0095F6" d="M19.998 3.094 14.638 0l-2.972 5.15H5.432v6.354L0 14.64 3.094 20 0 25.359l5.432 3.137v5.905h5.975L14.638 40l5.36-3.094L25.358 40l3.232-5.6h6.162v-6.01L40 25.359 36.905 20 40 14.641l-5.248-3.03v-6.46h-6.419L25.358 0l-5.36 3.094Z"/><path fill="#fff" d="m17.47 27.02-6.06-6.06 2.12-2.12 3.94 3.94 8.1-8.1 2.12 2.12z"/></svg>' if b.get('verificado') else ''}</b><span class="ig-nome">{b['nome_ig']}</span>
        {num}</span>
    </span>
    <span class="ig-bio"><span class="ig-cat">{b['categoria']}</span>{bio}</span>
    <span class="ig-dests">{dest}</span>
    <span class="btn btn-1 ig-btn"><span data-ico="instagram" class="ig-ico"></span>Seguir no Instagram</span>
  </a>
</section>''')
        elif t == 'linkedin':
            def _li_item(i):
                logo = i['logo'] if i['logo'].startswith('/') else '/assets/ig-perfil/' + i['logo']
                data = f'<span class="li-data">{i["data"]}</span>' if i.get('data') else ''
                cls = 'li-item li-dest' if i.get('destaque') else 'li-item'
                selo = '<em class="li-atual">Atual</em>' if i.get('atual') else ''
                return f'<span class="{cls}"><img class="li-logo" src="{logo}" alt="" width="40" height="40" loading="lazy"><span class="li-txt"><b>{i["nome"]}{selo}</b><span>{i["sub"]}</span>{data}</span></span>'
            def _li_sec(sec):
                its = sec['itens']; lim = sec.get('mostrar', len(its))
                vis = ''.join(_li_item(i) for i in its[:lim])
                resto = ''
                if len(its) > lim:
                    resto = f'<details class="li-mais"><summary>… e mais {len(its) - lim}</summary>' + ''.join(_li_item(i) for i in its[lim:]) + '</details>'
                return f'<span class="li-sec"><span class="li-sec-t">{sec["titulo"]}</span>{vis}{resto}</span>'
            secs = b.get('secoes', [])
            if len(secs) > 1:
                itens = f'<span class="li-col">{_li_sec(secs[0])}</span><span class="li-col">' + ''.join(_li_sec(x) for x in secs[1:]) + '</span>'
            else:
                itens = ''.join(_li_sec(x) for x in secs)
            blocos.append(f'''<section class="rv">
  <div class="olho">LinkedIn</div>
  <a class="card li-card" data-k="li-perfil" href="{b['url']}" target="_blank" rel="noopener">
    <span class="li-capa" aria-hidden="true"><span class="li-glifo"><span data-ico="linkedin"></span></span></span>
    <span class="li-corpo">
      <span class="li-anel"><img src="/assets/ig-perfil/{b['avatar']}" alt="{p['nome']}" width="88" height="88"></span>
      <b class="li-nome">{b['nome']}</b>
      <span class="li-titulo">{b['titulo']}</span>
      <span class="li-local">{b['local']}{(' · <b class="li-seg2">' + b['seguidores'] + '</b> seguidores no LinkedIn') if b.get('seguidores') else ''}</span>
      <span class="li-itens">{itens}</span>
      <span class="btn btn-1 ig-btn"><span data-ico="linkedin" class="ig-ico"></span>Conectar no LinkedIn</span>
    </span>
  </a>
</section>''')
        elif t == 'ig-posts':
            ICS = {
              'cur': '<svg viewBox="0 0 24 24"><path d="M12 20.5s-7.5-4.6-9.3-9.2C1.4 8 3.4 4.5 7 4.5c2.1 0 3.6 1.2 5 3 1.4-1.8 2.9-3 5-3 3.6 0 5.6 3.5 4.3 6.8-1.8 4.6-9.3 9.2-9.3 9.2Z"/></svg>',
              'com': '<svg viewBox="0 0 24 24"><path d="M20.7 16.2A9 9 0 1 0 17 19.6L21 21l-.3-4.8Z"/></svg>',
              'env': '<svg viewBox="0 0 24 24"><path d="M22 3 9.2 10.1M22 3l-7 18-3.8-8.9L2 8.6 22 3Z"/></svg>',
              'sal': '<svg viewBox="0 0 24 24"><path d="M19 21l-7-5-7 5V4a1 1 0 0 1 1-1h12a1 1 0 0 1 1 1v17Z"/></svg>',
            }
            av = b.get('avatar', '')
            def _post(i, n):
                play = '<span class="igp-play" aria-hidden="true"></span>' if i.get('video', True) else ''
                multi = '<span class="igp-multi" aria-hidden="true"></span>' if i.get('carrossel') else ''
                return (f'<a class="igp" data-k="ig-post-{n}" href="{i["url"]}" target="_blank" rel="noopener">'
                        f'<span class="igp-top"><img class="igp-av" src="/assets/ig-perfil/{av}" alt="" width="32" height="32" loading="lazy">'
                        f'<span class="igp-who"><b>{i["autores"]}</b><span>{i["local"]}</span></span></span>'
                        f'<span class="igp-capa"><img src="/assets/ig-posts/{i["capa"]}" alt="" loading="lazy">{play}{multi}</span>'
                        f'<span class="igp-leg"><b>{b["usuario"]}</b> {i["legenda"]}</span>'
                        f'<span class="igp-mais"><span class="igp-ig igp-ig-p" aria-hidden="true"></span>Ver no Instagram {SETA}</span></a>')
            posts = ''.join(_post(i, n + 1) for n, i in enumerate(b['posts']) if i.get('url'))
            blocos.append(f'''<section class="rv">
  <div class="olho">{b.get('olho', 'Publicações no Instagram')}{'<span class="setas" data-alvo="igp-' + p['slug'] + '"><button type="button" data-dir="-1" aria-label="Publicações anteriores">←</button><button type="button" data-dir="1" aria-label="Próximas publicações">→</button></span>' if len(b['posts']) > 3 else ''}</div>
  <div class="igp-faixa" id="igp-{p['slug']}">{posts}</div>
</section>''')
        elif t == 'shorts':
            blocos.append(f'''<section class="rv">
  <div class="olho">{b['olho']}</div>
  <div class="card pad sh-card">
    <div class="sh-lado">
      <a class="sh-thumb" data-k="shorts-capa" href="{b['playlist']}" target="_blank" rel="noopener"><span class="sh-tw"><img src="/assets/shorts/{b['capa']}" alt="{b['titulo']}" loading="lazy"><span class="sh-qtd"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 6h12M3 11h12M3 16h8"/><path d="m16 14 5 3-5 3z" fill="currentColor"/></svg>{b['qtd']}</span></span></a>
      <div class="sh-info">
        <p class="sh-yt">{YT}<b>YouTube</b></p>
        <p class="sh-tipo">Playlist de shorts</p>
        <h2 class="sh-h">{b['titulo']}</h2>
        <p class="p">{b['desc']}</p>
        <a class="btn btn-1 brilho sh-btn sh-btn-d" data-k="shorts-playlist" href="{b['playlist']}" target="_blank" rel="noopener">Ver a playlist no YouTube {SETA}</a>
      </div>
    </div>
    <a class="btn btn-1 brilho sh-btn sh-btn-m" data-k="shorts-playlist" href="{b['playlist']}" target="_blank" rel="noopener">Ver a playlist no YouTube {SETA}</a>
  </div>
</section>''')
        elif t == 'tiktok':
            blocos.append(VT)
        elif t == 'artigos':
            def _art(a, n, pref):
                return (f'<a class="art" data-k="{pref}-{n}" href="{a["url"]}" target="_blank" rel="noopener">'
                        f'<span class="art-capa"><img src="/assets/art/{a["img"]}" alt="" loading="lazy"><span class="art-tag">{a["tag"]}</span></span>'
                        f'<span class="art-txt"><b>{a["titulo"]}</b><span class="art-por">por <em>Daniel Ascen</em></span>'
                        f'<span class="art-pe"><span class="art-ler">Ler {SETA}</span></span></span></a>')
            ext = ''.join(_art(a, n + 1, 'art-ext') for n, a in enumerate(b['externos']))
            nl = ''.join(_art(a, n + 1, 'art-nl') for n, a in enumerate(b['newsletter']))
            canais = ''.join(f'<a class="canal" data-k="canal-{c["k"]}" href="{c["url"]}" target="_blank" rel="noopener"><img src="/assets/fav/{c["ico"]}" alt="" width="28" height="28" loading="lazy"><span><b>{c["nome"]}</b><span>{c["desc"]}</span></span><span class="seta">→</span></a>' for c in b['canais'])
            blocos.append(f'''<section class="rv">
  <div class="olho">Artigos</div>
  <h2 class="art-h">Publicado em <em>veículos de referência.</em></h2>
  <div class="art-grade">{ext}</div>
  <h3 class="art-sub">Artigos especiais na <em>newsletter</em></h3>
  <div class="art-grade">{nl}</div>
  <div class="card pad canais"><p class="kicker">Todos os artigos</p>{canais}</div>
</section>''')
        elif t == 'publicacoes':
            def _pub(i, n):
                miolo = f'<span class="pub-ano">{i["ano"]}</span><span><b>{i["titulo"]}</b><span>{i["desc"]}</span></span>'
                if not i.get('url'):
                    return f'<span class="canal pub">{miolo}</span>'
                return f'<a class="canal pub" data-k="pub-{n}" href="{i["url"]}" target="_blank" rel="noopener">{miolo}<span class="seta">→</span></a>'
            itens = ''.join(_pub(i, n + 1) for n, i in enumerate(b['itens']))
            perfis = ''.join(f'<a class="btn btn-2" data-k="pub-{k}" href="{h}" target="_blank" rel="noopener">{r}</a>' for k, r, h in b['perfis'])
            blocos.append(f'''<section class="rv">
  <div class="olho">Publicações acadêmicas</div>
  <div class="card pad canais">{itens}<div class="pub-perfis">{perfis}</div></div>
</section>''')
        elif t == 'livros':
            lv = ''.join(f'<a class="livro" data-k="livro-{n + 1}" href="{l["url"]}" target="_blank" rel="noopener"><span class="livro-img"><img src="/assets/livros/{l["img"]}" alt="{l["titulo"]}" loading="lazy"></span><b>{l["titulo"]}</b><span>{l["sub"]}</span><span class="livro-amz">Ver na Amazon {SETA}</span></a>' for n, l in enumerate(b['itens']))
            blocos.append(f'''<section class="rv">
  <div class="olho">Livros</div>
  <div class="card pad livros-card">
    <div class="livros">{lv}</div>
    <a class="btn btn-2" data-k="livros-todos" href="{b['todos']}" target="_blank" rel="noopener" style="margin-top:16px">Todos os livros na Amazon</a>
  </div>
</section>''')
        elif t == 'agenda':
            blocos.append(f'''<section class="rv" id="sec-agenda">
  <div class="olho">Agenda</div>
  <a class="card pad ag-card" data-k="agenda-calendly" href="{b['url']}" target="_blank" rel="noopener">
    <span class="ag-top"><img src="/assets/team/daniel-v2.jpg" alt="" width="52" height="52" loading="lazy"><span><b>Reunião com Daniel Ascen</b><span class="ag-meta"><span>⏱ 30 min</span><span>📹 Google Meet</span></span></span></span>
    <span class="ag-cal" aria-hidden="true">
      <span class="ag-mes"><span id="ag-mes"></span><span class="ag-nav">‹ ›</span></span>
      <span class="ag-sem"><span>D</span><span>S</span><span>T</span><span>Q</span><span>Q</span><span>S</span><span>S</span></span>
      <span class="ag-dias" id="ag-dias"></span>
    </span>
    <span class="btn btn-1 brilho ag-btn">Escolher um horário {SETA}</span>
  </a>
</section>
<script>
(function(){{try{{var h=new Date(),y=h.getFullYear(),m=h.getMonth(),d0=new Date(y,m,1).getDay(),n=new Date(y,m+1,0).getDate(),hoje=h.getDate();
var meses=['Janeiro','Fevereiro','Março','Abril','Maio','Junho','Julho','Agosto','Setembro','Outubro','Novembro','Dezembro'];
document.getElementById('ag-mes').textContent=meses[m]+' '+y;var o='';for(var i=0;i<d0;i++)o+='<span></span>';
for(var d=1;d<=n;d++){{var w=new Date(y,m,d).getDay(),livre=d>hoje&&w>0&&w<6;o+='<span class="'+(livre?'livre':'')+(d===hoje?' hoje':'')+'">'+d+'</span>';}}
document.getElementById('ag-dias').innerHTML=o;}}catch(e){{}}}})();
</script>''')
        elif t == 'carta':
            paras = ''.join(f'<p>{x}</p>' for x in b['paragrafos'])
            blocos.append(f'''<section class="rv">
  <div class="card carta">
    <p class="carta-k">Carta aberta</p>
    <h2 class="carta-h">Mensagem do <em>Fundador</em></h2>
    <span class="carta-fio"></span>
    {paras}
    <blockquote>{b['destaque']}</blockquote>
    <p class="carta-fim">{b['fim']}</p>
    <div class="carta-ass"><img src="/assets/assinatura-daniel.png" alt="Assinatura de Daniel Ascen" width="300" height="80" loading="lazy"><span>Fundador · Ascen Cripto</span></div>
  </div>
</section>''')
        elif t == 'x':
            bio = ''.join(f'<span>{l}</span>' for l in b['bio'])
            blocos.append(f'''<section class="rv">
  <div class="olho">X</div>
  <a class="card x-card" data-k="x-perfil" href="{b['url']}" target="_blank" rel="noopener">
    <span class="li-capa x-faixa" aria-hidden="true"><span class="li-glifo x-glifo"><span data-ico="x"></span></span></span>
    <span class="x-corpo">
      <span class="x-top"><img class="x-av" src="/assets/ig-perfil/{b['avatar']}" alt="{p['nome']}" width="88" height="88"></span>
      <b class="x-nome">{b['nome']} <svg viewBox="0 0 24 24" width="18" height="18" aria-label="Verificado"><path fill="#1D9BF0" d="M22.25 12c0-1.43-.88-2.67-2.19-3.34.46-1.39.2-2.9-.81-3.91s-2.52-1.27-3.91-.81c-.66-1.31-1.91-2.19-3.34-2.19s-2.67.88-3.33 2.19c-1.4-.46-2.91-.2-3.92.81s-1.26 2.52-.8 3.91C2.63 9.33 1.75 10.57 1.75 12s.88 2.67 2.19 3.34c-.46 1.39-.2 2.9.81 3.91s2.52 1.26 3.91.81c.67 1.31 1.91 2.19 3.34 2.19s2.68-.88 3.34-2.19c1.39.46 2.9.2 3.91-.81s1.27-2.52.81-3.91c1.31-.67 2.19-1.91 2.19-3.34z"/><path fill="#fff" d="m10.54 16.2-3.6-3.6 1.42-1.42 2.18 2.18 4.95-4.95 1.42 1.42z"/></svg></b>
      <span class="x-user">@{b['usuario']}</span>
      <span class="x-bio">{bio}</span>
      <span class="x-num"><span><b>{b['seguindo']}</b> Seguindo</span><span><b>{b['seguidores']}</b> Seguidores</span></span>
      <span class="btn btn-1 ig-btn"><span data-ico="x" class="ig-ico"></span>Seguir no X</span>
    </span>
  </a>
</section>''')
        elif t == 'parceria':
            blocos.append(MARCAS)
        elif t == 'produtos':
            blocos.append(PRODUTOS.replace('utm_source=links&utm_medium=bio&utm_campaign=links-ascen', utm).replace('src="assets/', 'src="/assets/'))
        elif t == 'cast-auto':
            blocos.append(CAST_AUTO)
        elif t == 'video-fixo':
            blocos.append(f'''<section id="sec-vfixo" class="rv">
  <div class="olho">{b['olho']}</div>
  <div class="card">
    <button class="video" id="vfixo-video" data-k="video-fixo-play" aria-label="Assistir ao vídeo"></button>
    <div class="pad">
      <p class="kicker">{b['kicker']}</p>
      <p class="tit-video" style="margin-top:4px">{b['titulo']}</p>
      <p class="meta">{b['com']}</p>
      <div class="duas">
        <a class="btn btn-2" data-k="video-fixo-youtube" href="https://www.youtube.com/watch?v={b['id']}" target="_blank" rel="noopener">{YT}YouTube</a>
        <a class="btn btn-2" data-k="video-canal" href="https://www.youtube.com/@AscenCripto?sub_confirmation=1" target="_blank" rel="noopener">Inscrever-se</a>
      </div>
    </div>
  </div>
</section>''')
        elif t == 'episodio':
            blocos.append(f'''<section id="sec-ep" class="rv">
  <div class="olho">Ascen Cast</div>
  <div class="card">
    <button class="video" id="ep-video" data-k="cast-ep-{b['numero']}" aria-label="Assistir ao episódio"></button>
    <div class="pad">
      <p class="kicker">Episódio #{b['numero']} · {b['data']}</p>
      <p class="tit-video" style="margin-top:4px">{b['titulo']}</p>
      <p class="meta">{b['com']}</p>
      <a class="btn btn-1 brilho" data-k="cast-todos" href="https://www.youtube.com/playlist?list=PLGFtzIPkYqnk" target="_blank" rel="noopener" style="margin-top:14px">Todos os episódios {SETA}</a>
    </div>
  </div>
</section>''')
        elif t == 'ultimo-video':
            blocos.append(f'''<section id="sec-video" class="rv">
  <div class="olho">Último vídeo da Ascen</div>
  <div class="card">
    <button class="video" id="video" data-k="video-play" aria-label="Assistir ao vídeo"></button>
    <div class="pad">
      <p class="tit-video" id="video-tit"></p>
      <p class="meta" id="video-data"></p>
      <a class="btn btn-2" data-k="video-canal" href="https://www.youtube.com/@AscenCripto?sub_confirmation=1" target="_blank" rel="noopener" style="margin-top:14px">{YT}Inscrever-se no canal</a>
    </div>
  </div>
</section>''')
        elif t == 'newsletter':
            blocos.append(f'''<section id="sec-news" class="rv">
  <div class="olho">Newsletter da Ascen</div>
  <div class="card">
    <a class="news" id="news-link" data-k="news-ultima" href="{p.get('newsletter_url', 'https://ascencriptonewsletter.substack.com/')}?{utm}" target="_blank" rel="noopener">
      <img class="capa" id="news-capa" alt="">
      <span><span class="kicker" id="news-data">Última edição</span><h3 id="news-tit" style="margin-top:3px">Ascen Cripto Newsletter</h3></span>
    </a>
    <div class="pad" style="padding-top:16px">
      <p class="news-num"><b>+12 mil</b><span>assinantes recebem toda<br>segunda, quarta e sexta</span></p>
      <p class="p" style="margin:0 0 12px">Notícias e análises do mercado cripto direto no seu e-mail.</p>
      <form class="assinar" id="form-news" action="https://ascencriptonewsletter.substack.com/api/v1/free?nojs=true" method="post" target="_blank">
        <input type="email" name="email" required placeholder="Seu melhor e-mail" autocomplete="email" aria-label="Seu e-mail">
        <button class="btn btn-1" type="submit">Assinar grátis</button>
      </form>
    </div>
  </div>
</section>''')
        elif t == 'ascen':
            blocos.append(f'''<section class="rv">
  <div class="card ascen-card">
    <a class="ascen-logo" data-k="ascen-logo" href="https://links.ascencripto.com.br/?{utm}" target="_blank" rel="noopener"><img src="/assets/logo-horizontal.png" alt="Ascen Cripto" width="600" height="276"></a>
    <p class="ascen-tag">Inteligência em Ativos Digitais</p>
    <p class="ascen-t">Consultoria, newsletter, research, Ascen Cast e produtos. Tudo da Ascen em um só lugar.</p>
    <nav class="redes redes-ascen" aria-label="Redes da Ascen Cripto">{REDES_ASCEN.replace('utm_source=links&utm_medium=bio&utm_campaign=links-ascen', utm)}</nav>
    <a class="btn btn-1 brilho" data-k="ascen-links" href="https://links.ascencripto.com.br/?{utm}" target="_blank" rel="noopener">Todos os links da Ascen {SETA}</a>
  </div>
</section>''')
    tema = ':root{' + ';'.join(f'--{k}:{v}' for k, v in p['tema'].items()) + '}'
    extra = '''
.ascen-card{position:relative;overflow:hidden;text-align:center;padding:26px 20px 22px;border-color:rgba(255,102,0,.35);background:radial-gradient(420px 220px at 50% 0%,rgba(255,102,0,.16),transparent 70%),linear-gradient(180deg,rgba(201,169,110,.06),transparent 60%),var(--navy-up)}
.ascen-card::before{content:"";position:absolute;right:-60px;bottom:-60px;width:230px;height:230px;background:url(/assets/marca-dagua.png) center/contain no-repeat;opacity:.07;pointer-events:none}
.ascen-card>*{position:relative}
.ascen-logo img{width:170px;height:auto;margin:0 auto;filter:drop-shadow(0 8px 24px rgba(255,102,0,.25))}
.ascen-tag{font-family:var(--serif);font-size:19px;margin-top:12px}
.ascen-t{color:var(--txt2);font-size:13.5px;margin-top:4px}
.redes-ascen{margin-top:18px;justify-content:center;flex-wrap:wrap}
.redes-ascen a{color:var(--dourado)}
.ascen-card .btn{margin-top:18px}
.badge.foto{object-fit:cover}
h1{color:var(--laranja)}
.foto-topo{aspect-ratio:20/8;max-height:190px}
[data-k="destaque-consultoria-whatsapp"]{white-space:nowrap;font-size:clamp(13px,4vw,15px);padding-left:16px;padding-right:16px;gap:8px}
.igp-faixa{display:grid;grid-auto-flow:column;grid-auto-columns:calc((100% - 20px) / 3);gap:10px;scroll-behavior:smooth;overflow-x:auto;scroll-snap-type:x mandatory;scrollbar-width:none;padding-bottom:4px}
.igp-faixa::-webkit-scrollbar{display:none}
@media (max-width:560px){.igp-faixa{grid-auto-columns:80%;margin-right:-20px;padding-right:20px}}
.igp{display:flex;flex-direction:column;min-width:0;scroll-snap-align:start;background:#0b1626;border:1px solid var(--linha);border-radius:14px;overflow:hidden;transition:transform .25s,border-color .25s;color:#f5f5f5}
.igp:hover{transform:translateY(-2px);border-color:var(--linha-forte)}
.igp-top{display:flex;align-items:center;gap:9px;padding:10px 10px 9px}
.igp-av{width:32px;height:32px;border-radius:50%;object-fit:cover;flex:0 0 auto;padding:1.5px;background:conic-gradient(from 200deg,#FEDA75,#FA7E1E,#D62976,#962FBF,#D62976,#FA7E1E,#FEDA75)}
.igp-who{display:block;min-width:0;flex:1;line-height:1.25}
.igp-who b{display:block;font-size:12.5px;font-weight:600;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.igp-who span{display:block;font-size:11px;color:#c7ccd3;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.igp-dots{font-size:9px;letter-spacing:1px;color:#c7ccd3}
.igp-capa{display:block;position:relative;aspect-ratio:4/5;overflow:hidden;background:#000}
.igp-capa img{width:100%;height:100%;object-fit:cover;display:block}
.igp-play{position:absolute;left:50%;top:50%;width:44px;height:44px;margin:-22px 0 0 -22px;border-radius:50%;background:rgba(0,0,0,.45);z-index:1}
.igp-play::before{content:"";position:absolute;left:17px;top:13px;border-left:13px solid #fff;border-top:8px solid transparent;border-bottom:8px solid transparent}
.igp-multi{position:absolute;top:9px;right:9px;width:16px;height:16px;border:2px solid #fff;border-radius:3px;box-shadow:-4px 4px 0 -2px rgba(0,0,0,.2)}
.igp-multi::before{content:"";position:absolute;left:-6px;top:3px;width:10px;height:10px;border-left:2px solid #fff;border-bottom:2px solid #fff;border-radius:0 0 0 3px}
.igp-acoes{display:flex;justify-content:space-between;align-items:center;padding:10px 10px 4px}
.igp-acoes span{display:flex;gap:13px}
.igp-acoes svg{width:21px;height:21px;fill:none;stroke:#f5f5f5;stroke-width:1.8;stroke-linejoin:round;stroke-linecap:round}
.igp-a{display:inline-flex!important;align-items:center;gap:4px!important}
.igp-a em{font-style:normal;font-size:12.5px;font-weight:600;color:#f5f5f5}
.igp-leg{display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;overflow:hidden;font-size:13px;line-height:1.45;padding:4px 10px 0}
.igp-leg b{font-weight:600}
.igp-leg i{font-style:normal;color:#8AB4F8}
.igp-mais{display:block;font-size:12px;color:#a8b0ba;padding:6px 10px 12px;margin-top:auto}
@media (min-width:561px){.igp-leg{font-size:12px}.igp-acoes svg{width:17px;height:17px}.igp-acoes>span{gap:9px}.igp-a{gap:3px!important}.igp-a em{font-size:11px}.igp-acoes{padding:10px 9px 4px}}
.igp-ig{flex:0 0 auto;width:20px;height:20px;background:linear-gradient(45deg,#FEDA75,#FA7E1E 30%,#D62976 55%,#962FBF 80%,#4F5BD5);-webkit-mask:url(/assets/icons/instagram.svg) center/contain no-repeat;mask:url(/assets/icons/instagram.svg) center/contain no-repeat}
.igp-ig-p{width:16px;height:16px}
.igp-mais{display:flex!important;align-items:center;gap:7px;font-size:12.5px!important;font-weight:600;color:#f5f5f5!important;padding:10px 10px 12px!important;margin-top:auto;border-top:1px solid var(--linha)}
.igp-mais svg{width:13px;height:13px;margin-left:auto;opacity:.8}
.igp-leg{padding-top:0!important;padding-bottom:0!important;margin:10px 0}
.art-h{font-family:var(--serif);font-size:26px;line-height:1.15;margin:4px 0 14px}
.art-h em,.art-sub em{color:var(--laranja);font-style:italic}
.art-sub{font-family:var(--serif);font-size:20px;margin:22px 0 12px}
.art-grade{display:grid;grid-template-columns:repeat(2,1fr);gap:10px}
.art{display:flex;flex-direction:column;background:var(--navy-up);border:1px solid var(--linha);border-radius:14px;overflow:hidden;transition:transform .25s,border-color .25s;min-width:0}
.art:hover{transform:translateY(-2px);border-color:var(--linha-forte)}
.art-capa{display:block;position:relative;aspect-ratio:16/10;overflow:hidden;background:#0b1626}
.art-capa img{width:100%;height:100%;object-fit:cover;display:block}
.art-tag{position:absolute;left:8px;top:8px;background:var(--laranja);color:#fff;font-size:9.5px;font-weight:700;letter-spacing:.1em;text-transform:uppercase;padding:4px 8px;border-radius:999px}
.art-txt{display:flex;flex-direction:column;flex:1;padding:11px 12px 12px}
.art-txt b{font-size:13.5px;line-height:1.35;font-weight:600;color:#fff}
.art-por{font-size:11.5px;color:var(--txt2);margin-top:6px}
.art-por em{font-style:normal;color:var(--laranja);font-weight:600}
.art-pe{display:flex;justify-content:flex-end;align-items:center;margin-top:auto;padding-top:12px;font-size:11px;color:var(--txt3);letter-spacing:.06em}
.art-ler{display:inline-flex;align-items:center;gap:4px;color:var(--laranja);font-weight:700;text-transform:uppercase}
.art-ler svg{width:12px;height:12px}
@media (min-width:640px){.art-grade{grid-template-columns:repeat(4,1fr)}}
.canais{margin-top:16px}
.canal{display:flex;align-items:center;gap:12px;padding:11px 0;border-bottom:1px solid var(--linha)}
.canal:last-child{border-bottom:0;padding-bottom:0}
.canal img{width:32px;height:32px;border-radius:8px;object-fit:cover;background:#fff;flex:0 0 auto}
.canal>span:not(.seta){flex:1;min-width:0}
.canal b{display:block;font-size:14.5px;font-weight:600}
.canal span span{display:block;font-size:12.5px;color:var(--txt3)}
.canal .seta{color:var(--laranja)}
.pub{align-items:flex-start}
.pub b{line-height:1.35}
.pub>span.pub-ano{flex:0 0 42px;color:var(--dourado);font-size:13px;font-weight:700;padding-top:1px}
.pub-perfis{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-top:16px}
.pub-perfis .btn{width:100%}
.livros{display:grid;grid-template-columns:1fr 1fr;gap:16px}
.livro{display:flex;flex-direction:column;align-items:center;text-align:center;min-width:0}
.livro-img{display:block;width:100%;aspect-ratio:344/600;transition:transform .3s}
.livro:hover .livro-img{transform:translateY(-3px) rotate(-1deg)}
.livro-img img{width:100%;height:100%;object-fit:contain;filter:drop-shadow(0 14px 22px rgba(0,0,0,.45))}
.livro b{font-family:var(--serif);font-size:15.5px;line-height:1.25;margin-top:12px;color:#fff}
.livro>span:not(.livro-img){font-size:12px;color:var(--txt3);margin-top:4px}
.livro .livro-amz{display:inline-flex;align-items:center;gap:5px;color:var(--laranja)!important;font-weight:700;font-size:12.5px!important;margin-top:8px!important}
.livro-amz svg{width:13px;height:13px}
.ag-card{display:block;transition:transform .25s,border-color .25s}
.ag-card:hover{transform:translateY(-2px);border-color:var(--linha-forte)}
.ag-top{display:flex;align-items:center;gap:12px}
.ag-top img{width:52px;height:52px;border-radius:50%;object-fit:cover;border:2px solid var(--laranja)}
.ag-top b{display:block;font-size:16px}
.ag-meta{display:flex;gap:14px;font-size:12.5px;color:var(--txt3);margin-top:3px}
.ag-cal{display:block;margin-top:16px;padding:14px;border-radius:14px;background:rgba(255,255,255,.03);border:1px solid var(--linha)}
.ag-mes{display:flex;justify-content:space-between;font-family:var(--serif);font-size:16px;margin-bottom:10px}
.ag-nav{color:var(--txt3);letter-spacing:6px;font-family:inherit}
.ag-sem,.ag-dias{display:grid;grid-template-columns:repeat(7,1fr);gap:5px;text-align:center}
.ag-sem span{font-size:10.5px;color:var(--txt3);font-weight:700;letter-spacing:.08em}
.ag-dias{margin-top:6px}
.ag-dias span{font-size:12.5px;line-height:32px;border-radius:50%;color:rgba(230,235,241,.35)}
.ag-dias .livre{color:#fff;background:rgba(255,102,0,.14);font-weight:600}
.ag-dias .hoje{outline:1px solid var(--laranja);color:var(--laranja)}
.ag-btn{margin-top:16px}
.agenda-cal{margin:6px 14px 14px;border-radius:14px;overflow:hidden;border:1px solid var(--linha);background:#0f1f33}
.calendly-inline-widget{margin:0}
.carta{position:relative;padding:30px 24px 26px;text-align:left}
.carta::before,.carta::after{content:"";position:absolute;width:18px;height:18px;border:2px solid var(--laranja);opacity:.8}
.carta::before{left:12px;top:12px;border-right:0;border-bottom:0}
.carta::after{right:12px;bottom:12px;border-left:0;border-top:0}
.carta-k{text-align:center;color:var(--laranja);font-size:10.5px;letter-spacing:.2em;text-transform:uppercase;font-weight:700;margin:0}
.carta-h{text-align:center;font-family:var(--serif);font-size:28px;margin:6px 0 0}
.carta-h em{color:var(--laranja);font-style:italic}
.carta-fio{display:block;width:44px;height:2px;background:var(--laranja);margin:12px auto 18px}
.carta p:not(.carta-k):not(.carta-fim){font-size:14.5px;line-height:1.65;color:var(--txt2);margin:0 0 12px;text-align:justify;hyphens:auto;-webkit-hyphens:auto}
.carta p b{color:#fff;font-weight:600}
.carta p .lj{color:var(--laranja);font-weight:600}
.carta blockquote{margin:18px 0 14px;padding:2px 0 2px 16px;border-left:3px solid var(--laranja);font-family:var(--serif);font-size:18px;line-height:1.45;color:#fff}
.carta-fim{font-family:var(--serif);font-style:italic;font-size:18px;color:var(--dourado);margin:0 0 18px}
.carta-ass{border-top:1px solid var(--linha);padding-top:16px;display:flex;flex-direction:column;align-items:flex-end;text-align:right}
.carta-ass img{display:block;width:210px;height:auto;margin:0 0 4px;opacity:.95}
.carta-ass b{display:block;font-size:14px}
.carta-ass span{display:block;font-size:11px;letter-spacing:.14em;text-transform:uppercase;color:var(--txt3);margin-top:2px}
.x-card{display:block;padding:0;overflow:hidden;transition:transform .25s,border-color .25s}
.x-card:hover{transform:translateY(-2px);border-color:var(--linha-forte)}
.x-capa{display:block;aspect-ratio:3/1;overflow:hidden;border-bottom:1px solid var(--linha)}
.x-capa img{width:100%;height:100%;object-fit:cover;display:block}
.x-corpo{display:block;padding:0 20px 20px}
.x-faixa{background:radial-gradient(ellipse 70% 120% at 85% 0%,rgba(255,255,255,.14),transparent 70%),linear-gradient(120deg,#0b1c31,#1b2a3d)}
.x-faixa .x-glifo{background:#000!important;border:1px solid rgba(255,255,255,.25)}
.x-top{display:flex;justify-content:space-between;align-items:flex-end;margin-top:-46px;position:relative}
.x-av{width:88px;height:88px;border-radius:50%;object-fit:cover;border:4px solid var(--navy-up)}
.x-logo{width:30px;height:30px;border-radius:8px;background:#000;display:grid;place-items:center;margin-bottom:6px}
.x-logo svg{width:15px;height:15px}
.x-nome{display:flex;align-items:center;gap:5px;font-size:20px;font-weight:700;margin-top:10px;color:var(--laranja)}
.x-user{display:block;font-size:13.5px;color:var(--txt3)}
.x-bio{display:block;margin-top:12px;font-size:14.5px;line-height:1.5;color:#e6ebf1}
.x-bio span{display:block;margin-bottom:6px}
.x-num{display:flex;gap:18px;margin-top:8px;font-size:13.5px;color:var(--txt3)}
.x-num b{color:#fff;font-weight:700}
.sh-lado{display:grid;grid-template-columns:46% 1fr;gap:22px;align-items:stretch}
.sh-info{display:flex;flex-direction:column;justify-content:space-between;min-width:0}
.sh-thumb{display:block}
.sh-tw{display:block;position:relative;border-radius:16px;overflow:hidden;border:1px solid var(--linha);box-shadow:0 12px 32px rgba(0,0,0,.4);transition:transform .3s}
.sh-thumb:hover .sh-tw{transform:translateY(-2px)}
.sh-tw img{display:block;width:100%;aspect-ratio:274/403;object-fit:cover}
.sh-qtd{position:absolute;right:8px;bottom:8px;display:flex;align-items:center;gap:6px;padding:5px 10px;border-radius:8px;background:rgba(0,0,0,.78);font-size:13px;font-weight:700;color:#fff}
.sh-qtd svg{width:17px;height:17px;fill:none;stroke:currentColor;stroke-width:2;stroke-linecap:round}
.sh-yt{display:flex;align-items:center;gap:10px;font-size:23px;margin:0}
.sh-yt svg{width:38px;height:38px}
.sh-yt b{color:#fff;font-weight:700;letter-spacing:-.01em}
.sh-tipo{font-size:12px;letter-spacing:.14em;text-transform:uppercase;color:var(--dourado);font-weight:600;margin:12px 0 0}
.sh-h{font-family:var(--serif);font-size:34px;line-height:1.08;margin:4px 0 10px;color:var(--laranja)}
.sh-card .p{text-align:left;hyphens:none;-webkit-hyphens:none;font-size:16.5px;line-height:1.5;margin:0}
.sh-btn{margin-top:14px}
.sh-btn-m{display:none}
@media (max-width:480px){.sh-lado{grid-template-columns:50% 1fr;gap:14px;align-items:stretch}.sh-info{justify-content:center}.sh-btn-d{display:none}.sh-btn-m{display:flex;margin-top:16px}.sh-yt{font-size:clamp(15px,4.6vw,20px)}.sh-yt svg{width:clamp(24px,7.4vw,32px);height:clamp(24px,7.4vw,32px)}.sh-tipo{font-size:10px;letter-spacing:.08em;margin-top:8px;white-space:nowrap}.sh-h{font-size:clamp(20px,6vw,27px);margin-bottom:6px}.sh-card .p{font-size:clamp(12.5px,3.65vw,15.5px);line-height:1.42}.sh-qtd{font-size:11.5px;padding:4px 8px}.sh-qtd svg{width:14px;height:14px}}
@media (max-width:380px){.sh-lado{grid-template-columns:48% 1fr;gap:12px}}
.li-card{display:block;position:relative;padding:0;overflow:hidden;transition:border-color .25s,transform .25s}
.li-card:hover{border-color:var(--linha-forte);transform:translateY(-2px)}
.li-capa{display:block;position:relative;height:84px;background:radial-gradient(ellipse 70% 120% at 85% 0%,rgba(10,102,194,.55),transparent 70%),linear-gradient(120deg,#0b1c31,#123a63);border-bottom:1px solid var(--linha)}
.li-capa::after{content:"";position:absolute;inset:0;background:url(/assets/marca-dagua.png) right -30px top -40px/170px no-repeat;opacity:.08}
.li-glifo{position:absolute;top:16px;right:16px;width:30px;height:30px;border-radius:7px;background:#0A66C2;display:grid;place-items:center}
.li-glifo [data-ico]{width:16px;height:16px;display:grid}
.li-glifo svg{width:16px;height:16px}
.li-glifo svg,.li-card .ig-ico svg{fill:#fff}
.li-corpo{display:block;position:relative;padding:0 20px 20px;margin-top:-46px}
.li-anel{display:block;width:92px;height:92px;border-radius:50%;padding:3px;background:linear-gradient(135deg,#0A66C2,#5aa3e6)}
.li-anel img{width:100%;height:100%;border-radius:50%;object-fit:cover;border:3px solid var(--navy-up)}
.li-nome{display:block;font-family:var(--serif);font-size:21px;font-weight:700;margin-top:12px;color:var(--laranja)}
.li-titulo{display:block;font-size:14px;color:#dfe6ee;margin-top:4px;line-height:1.45}
.li-local{display:block;font-size:12.5px;color:var(--txt2);margin-top:4px}
.news-num{display:flex;align-items:center;gap:12px;margin:0 0 10px;padding:10px 14px;border-radius:12px;background:rgba(255,102,0,.09);border:1px solid rgba(255,102,0,.3)}
.news-num b{font-family:var(--serif);font-size:30px;line-height:1;color:var(--laranja);white-space:nowrap}
.news-num span{font-size:12.5px;line-height:1.35;color:#e6ebf1}
.li-col:last-child{align-content:space-between}
.li-seg2{color:var(--laranja);font-weight:700}
.li-seg{display:flex;align-items:center;gap:10px;padding:10px 14px;border-radius:12px;background:rgba(10,102,194,.18);border:1px solid rgba(90,163,230,.45);font-size:13px;color:#e6ebf1}
.li-seg b{font-family:var(--serif);font-size:28px;line-height:1;color:var(--laranja);white-space:nowrap}
.li-seg span{font-size:12px;line-height:1.3}
.li-itens{display:grid;gap:13px;margin-top:12px;padding-top:12px;border-top:1px solid var(--linha)}
.li-sec{display:grid;gap:9px}
.li-col{display:grid;gap:13px;align-content:start;min-width:0}
@media (min-width:480px){.li-itens{grid-template-columns:1fr 1fr;column-gap:18px}}
.li-sec-t{display:block;color:var(--dourado);font-size:11px;letter-spacing:.14em;text-transform:uppercase;font-weight:600}
.li-item{display:flex;align-items:center;gap:12px}
.li-mais{display:grid;gap:9px}
.li-mais summary{list-style:none;cursor:pointer;font-size:12.5px;font-weight:600;color:var(--laranja);padding-left:44px}
.li-mais summary::-webkit-details-marker{display:none}
.li-mais[open] summary{display:none}
.li-mais[open]{gap:9px}
.li-logo{flex:0 0 auto;width:32px;height:32px;border-radius:7px;object-fit:cover;background:#fff}
.li-txt{display:block;font-size:12px;line-height:1.35;color:var(--txt2);min-width:0}
.li-txt b{display:block;color:#fff;font-size:13.5px;font-weight:600}
.li-txt span{display:block}
.li-atual{display:inline-block;margin-left:7px;padding:2px 7px;border-radius:99px;background:rgba(46,139,87,.2);border:1px solid rgba(95,201,140,.45);color:#8FE0B0;font-style:normal;font-size:9.5px;font-weight:700;letter-spacing:.06em;text-transform:uppercase;line-height:1.3;vertical-align:1.5px;white-space:nowrap}
.li-data{font-size:12px;opacity:.8;margin-top:1px}
.ig-card{display:block;position:relative;padding:22px 20px 20px;overflow:hidden;transition:border-color .25s,transform .25s}
.ig-card::before{content:"";position:absolute;right:-70px;top:-70px;width:220px;height:220px;border-radius:50%;background:radial-gradient(circle,rgba(214,41,118,.22),rgba(150,47,191,.10) 45%,transparent 70%);pointer-events:none}
.ig-card:hover{border-color:var(--linha-forte);transform:translateY(-2px)}
.ig-glifo{position:absolute;top:18px;right:18px;width:28px;height:28px;background:linear-gradient(45deg,#FEDA75,#FA7E1E 30%,#D62976 55%,#962FBF 80%,#4F5BD5);-webkit-mask:url(/assets/icons/instagram.svg) center/contain no-repeat;mask:url(/assets/icons/instagram.svg) center/contain no-repeat}
.ig-perfil{display:flex;align-items:center;gap:16px;position:relative;padding-right:30px}
.ig-anel{flex:0 0 auto;width:86px;height:86px;border-radius:50%;padding:3px;background:conic-gradient(from 200deg,#FEDA75,#FA7E1E,#D62976,#962FBF,#D62976,#FA7E1E,#FEDA75)}
.ig-anel img{width:100%;height:100%;border-radius:50%;object-fit:cover;border:3px solid var(--navy-up)}
.ig-dados{flex:1}
.ig-user{display:flex;align-items:center;gap:6px;font-family:var(--serif);font-size:19px;font-weight:700}
.ig-ver{flex:0 0 auto}
.ig-nome{display:block;font-size:13px;color:var(--txt2);margin-top:2px}
.ig-num{display:flex;gap:18px;margin-top:10px;font-size:12px;color:var(--txt2);line-height:1.25}
.ig-num b{display:block;color:#fff;font-weight:700;font-size:15px}
.ig-bio{display:block;position:relative;font-size:14px;line-height:1.55;margin-top:16px;padding-top:14px;border-top:1px solid var(--linha);color:var(--txt2)}
.ig-cat{display:block;color:var(--dourado);font-size:11px;letter-spacing:.14em;text-transform:uppercase;font-weight:600;margin-bottom:6px}
.ig-dests{display:flex;gap:12px;margin-top:16px;overflow-x:auto;scrollbar-width:none;padding-bottom:2px}
.ig-dests::-webkit-scrollbar{display:none}
@media (min-width:520px){.ig-dests{justify-content:space-between}}
.ig-dest{flex:0 0 auto;width:62px;text-align:center}
.ig-dest img{width:58px;height:58px;border-radius:50%;object-fit:cover;margin:0 auto;box-shadow:0 0 0 2px var(--navy-up),0 0 0 3.5px rgba(201,169,110,.55)}
.ig-btn{margin-top:18px;white-space:nowrap}
.ig-ico{width:17px;height:17px;display:grid}
.ig-ico svg{width:17px;height:17px}
.ig-ico svg path,.ig-ico svg rect,.ig-ico svg circle{stroke:#fff}
.ig-ico svg circle[fill]{fill:#fff}
.ig-dest span{display:block;font-size:11px;color:var(--txt2);margin-top:6px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
'''
    css_p = css.replace('url(assets/marca-dagua.png)', 'url(/assets/marca-dagua.png)')
    dados_pagina = json.dumps({'url': p['url'], 'titulo': p['nome'], 'prefixo': p['slug'] + ':', 'utm': utm}, ensure_ascii=False)
    ep_js = ''
    ep = next((b for b in p['blocos'] if b['tipo'] == 'episodio'), None)
    if ep:
        ep_js = f"montaVideo($('ep-video'), '{ep['id']}', {json.dumps(ep['titulo'], ensure_ascii=False)}, {ep.get('inicio', 60)});\n"
    vf = next((b for b in p['blocos'] if b['tipo'] == 'video-fixo'), None)
    if vf:
        ep_js += f"montaVideo($('vfixo-video'), '{vf['id']}', {json.dumps(vf['titulo'], ensure_ascii=False)}, {vf.get('inicio', 0)});\n"
    js_p = js.replace("fetch('data.json'", "fetch('/data.json'").replace("fetch(`assets/icons/", "fetch(`/assets/icons/").replace("${IMG(v.imagem)}", "${IMG('/' + v.imagem)}")
    html = f'''<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{p['nome']} · Links</title>
<meta name="description" content="{p['descricao']}">
<meta name="theme-color" content="{p['tema'].get('navy', '#0A1A2E')}">
<link rel="canonical" href="{p['url']}">
<meta property="og:type" content="profile">
<meta property="og:title" content="{p['nome']} · Ascen Cripto">
<meta property="og:description" content="{p['descricao']}">
<meta property="og:url" content="{p['url']}">
<meta property="og:image" content="https://links.ascencripto.com.br/assets/{p.get('og', 'og-v2.jpg')}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{p['nome']}">
<meta name="twitter:image" content="https://links.ascencripto.com.br/assets/{p.get('og', 'og-v2.jpg')}">
<meta property="og:locale" content="pt_BR">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/favicon.ico" sizes="any">
<link rel="apple-touch-icon" href="/apple-touch-icon.png?v=1">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Gelasio:ital,wght@0,500;0,700;1,500&family=Hanken+Grotesk:wght@400;500;600;700&display=swap" rel="stylesheet">
<style>{css_p}
{tema}
{extra}</style>
</head>
<body>
<div class="fundo" aria-hidden="true"><i></i><i></i><i></i></div>
<div class="wrap">
<header class="rv">
  <button class="compartilhar" id="compartilhar" type="button" aria-label="Compartilhar esta página" data-k="compartilhar"><span data-ico="share-2" style="display:grid;place-items:center;width:18px;height:18px"></span></button>
  <img class="badge foto" src="/assets/{p.get('foto', 'team/' + p['slug'] + '.jpg')}" alt="{p['nome']}" width="96" height="96">
  <h1>{p['nome']}</h1>
  <p class="sub">{p['sub']}</p>
  <div class="fio"></div>
  <nav class="redes" aria-label="Redes sociais">{redes}</nav>
</header>

{chr(10).join(blocos)}

<footer>
  <p>Conteúdo educacional. Não é recomendação de investimento. Criptoativos envolvem risco, inclusive de perda total. A Ascen não custodia fundos de clientes. A decisão é sempre sua.</p>
  <p>© <span id="ano">2026</span> Ascen Cripto</p>
</footer>
</div>
<script>
{{
const PAGINA = {dados_pagina};
{js_p}
{ep_js}}}
</script>
</body>
</html>
'''
    destino = RAIZ / 'p' / p['slug'] / 'index.html'
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(html)
    print('gerado', destino.relative_to(RAIZ))

PESSOAS = json.loads((RAIZ / 'scripts' / 'pessoais.json').read_text())
for p in PESSOAS:
    if len(sys.argv) == 1 or p['slug'] in sys.argv[1:]:
        pagina(p)
