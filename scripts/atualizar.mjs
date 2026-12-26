// Atualiza data.json com o conteúdo mais recente da Ascen Cripto.
// Roda na GitHub Action de hora em hora (Node 22). Uso local: node scripts/atualizar.mjs
// Regra: se uma fonte falhar, mantém o valor anterior daquela seção.

import { readFile, writeFile, mkdir, readdir, unlink } from 'node:fs/promises';

const ARQ = new URL('../data.json', import.meta.url);
const CANAL = 'UC9ht2vXJkPvEAn41qbaFVDA';            // @AscenCripto
const VIDEOS_LONGOS = 'UULF' + CANAL.slice(2);        // só vídeos longos (sem Shorts)
const SHORTS = 'UUSH' + CANAL.slice(2);               // só Shorts
const PLAYLIST_CAST = 'PLGFtzIPkYqnk';                // Ascen Cast
const FEED_NEWS = 'https://ascencriptonewsletter.substack.com/feed';
const PAG_RESEARCH = 'https://ascencripto.com.br/research';

const UA = { 'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36', 'accept': 'application/rss+xml, application/xml;q=0.9, text/html;q=0.8, */*;q=0.5', 'accept-language': 'pt-BR,pt;q=0.9' };

const ent = (s = '') => s
  .replace(/<!\[CDATA\[([\s\S]*?)\]\]>/g, '$1')
  .replace(/&amp;/g, '&').replace(/&lt;/g, '<').replace(/&gt;/g, '>')
  .replace(/&quot;/g, '"').replace(/&#39;|&#x27;|&apos;/g, "'")
  .replace(/&#(\d+);/g, (_, n) => String.fromCharCode(+n))
  .trim();
const tag = (xml, t) => { const m = xml.match(new RegExp(`<${t}[^>]*>([\\s\\S]*?)</${t}>`)); return m ? ent(m[1]) : ''; };

// Capa da newsletter: pede ao CDN do Substack uma versão de 480 px (a original passa de 2 MB).
const leve = u => { const m = u.match(/substackcdn\.com\/image\/fetch\/[^/]*\/(https?%3A.*)$/); return m ? `https://substackcdn.com/image/fetch/w_480,c_limit,f_auto,q_auto:good,fl_progressive:steep/${m[1]}` : u; };

async function texto(url) {
  // O YouTube devolve 503 de vez em quando (mais de madrugada): tenta até 3 vezes antes de desistir.
  for (let tentativa = 1; ; tentativa++) {
    const r = await fetch(url, { headers: UA });
    if (r.ok) return r.text();
    if (tentativa === 3 || !(r.status === 429 || r.status >= 500)) throw new Error(`${url} -> HTTP ${r.status}`);
    await new Promise(ok => setTimeout(ok, tentativa * 5000));
  }
}

async function videosYouTube(playlist) {
  const xml = await texto(`https://www.youtube.com/feeds/videos.xml?playlist_id=${playlist}`);
  return xml.split('<entry>').slice(1).map(e => ({
    id: tag(e, 'yt:videoId'),
    titulo: tag(e, 'title'),
    data: tag(e, 'published'),
  })).filter(v => v.id);
}

// "TOKENIZAÇÃO NO DIA A DIA | MATHEUS FARIAS | ASCEN CAST #14"
function episodio(v) {
  const partes = v.titulo.split('|').map(s => s.trim());
  const num = (v.titulo.match(/#\s?(\d+)/) || [])[1] || '';
  const tema = partes[0] || v.titulo;
  const convidado = partes.length >= 3 ? partes[1].toLowerCase().replace(/(^|\s|-)(\p{L})/gu, (_, a, b) => a + b.toUpperCase()).replace(/ (E|Da|De|Do|Das|Dos) /g, (x) => x.toLowerCase()) : '';
  return { id: v.id, numero: num, tema, convidado, data: v.data };
}

// O Substack bloqueia (HTTP 403) pedidos vindos dos servidores do GitHub. Por isso há caminhos de reserva:
// 1) feed RSS direto; 2) API pública do arquivo do Substack; 3) leitor de RSS rss2json.com.
const limpaTit = t => t.replace(/^[^\p{L}\p{N}]+/u, '').trim();
async function newsletter() {
  const erros = [];
  try {
    const xml = await texto(FEED_NEWS);
    const itens = xml.split('<item>').slice(1).map(i => ({
      titulo: limpaTit(tag(i, 'title')),
      resumo: tag(i, 'description'),
      link: tag(i, 'link'),
      data: new Date(tag(i, 'pubDate')).toISOString(),
      imagem: leve((i.match(/<enclosure[^>]+url="([^"]+)"/) || [])[1] || ''),
    })).filter(i => i.link);
    itens.sort((a, b) => b.data.localeCompare(a.data));
    if (itens[0]) return itens[0];
  } catch (e) { erros.push('rss: ' + e.message); }
  try {
    const r = await fetch('https://ascencriptonewsletter.substack.com/api/v1/archive?sort=new&limit=3', { headers: UA });
    if (!r.ok) throw new Error('HTTP ' + r.status);
    const p = (await r.json()).filter(x => x.canonical_url)[0];
    if (p) return { titulo: limpaTit(p.title || ''), resumo: p.subtitle || p.description || '', link: p.canonical_url, data: new Date(p.post_date).toISOString(), imagem: leve(p.cover_image || '') };
  } catch (e) { erros.push('api: ' + e.message); }
  try {
    const r = await fetch('https://api.rss2json.com/v1/api.json?rss_url=' + encodeURIComponent(FEED_NEWS));
    if (!r.ok) throw new Error('HTTP ' + r.status);
    const j = await r.json();
    const p = (j.items || [])[0];
    if (p) return { titulo: limpaTit(p.title || ''), resumo: (p.description || '').replace(/<[^>]+>/g, '').slice(0, 300), link: p.link, data: new Date(p.pubDate.replace(' ', 'T') + 'Z').toISOString(), imagem: leve((p.enclosure && p.enclosure.link) || p.thumbnail || '') };
  } catch (e) { erros.push('rss2json: ' + e.message); }
  throw new Error(erros.join(' | '));
}

// Desde 17/12/2026 os cards do site apontam para a página de cada relatório (/research/<slug>), não mais para o Drive.
// Em cada card, a capa e a data (<time datetime>) vêm ANTES do link; o título está no texto alternativo da capa.
async function research() {
  const html = await texto(PAG_RESEARCH);
  const achados = [];
  let inicio = 0;
  for (const m of html.matchAll(/<a\b[^>]*href="(?:https:\/\/ascencripto\.com\.br|\.)?\/research\/([a-z0-9-]+)"[^>]*>/g)) {
    const card = html.slice(inicio, m.index);
    inicio = m.index + m[0].length;
    const capa = [...card.matchAll(/<img\b[^>]*>/g)].map(x => x[0]).filter(x => /alt="Capa do relatório /.test(x)).pop();
    const dia = [...card.matchAll(/<time datetime="(\d{4}-\d{2}-\d{2})/g)].map(x => x[1]).pop();
    if (!capa || !dia) continue;
    const titulo = ent(capa.match(/alt="Capa do relatório ([^"]+)"/)[1]);
    const img = (capa.match(/https:\/\/framerusercontent\.com\/images\/[A-Za-z0-9]+\.(?:png|jpe?g|webp)/) || [])[0];
    achados.push({ titulo, data: `${dia}T15:00:00.000Z`, link: `${PAG_RESEARCH}/${m[1]}`, imagem: img ? img + '?scale-down-to=1024' : '' }); // meio-dia em São Paulo
  }
  if (!achados.length) throw new Error('nenhum relatório encontrado na página do Research');
  achados.sort((a, b) => b.data.localeCompare(a.data));
  return achados[0];
}

const anterior = JSON.parse(await readFile(ARQ, 'utf8').catch(() => '{}'));
const novo = { ...anterior };
const erros = [];
let fontes = 0;

// Desde quando cada fonte está falhando. Falha curta (YouTube 503, TikTok 429) se resolve sozinha e não gera alerta;
// fonte parada há mais de 48 h deixa a rodada vermelha, e o GitHub avisa por e-mail.
const ARQ_FALHAS = new URL('falhas.json', import.meta.url);
const LIMITE_HORAS = 48;
const falhasAntes = JSON.parse(await readFile(ARQ_FALHAS, 'utf8').catch(() => '{}'));
const falhas = {};

async function passo(nome, fn) {
  fontes++;
  try { novo[nome] = await fn(); }
  catch (e) { erros.push(`${nome}: ${e.message}`); falhas[nome] = falhasAntes[nome] || new Date().toISOString(); }
}

await passo('video', async () => {
  const vs = (await videosYouTube(VIDEOS_LONGOS)).filter(v => !/ascen cast/i.test(v.titulo));
  if (!vs.length) throw new Error('feed sem vídeos');
  return { id: vs[0].id, titulo: vs[0].titulo, data: vs[0].data };
});
await passo('cast', async () => {
  const eps = (await videosYouTube(PLAYLIST_CAST)).filter(v => /ascen cast/i.test(v.titulo));
  if (!eps.length) throw new Error('playlist sem episódios');
  return eps.slice(0, 4).map(episodio);
});
await passo('shorts', async () => {
  const vs = await videosYouTube(SHORTS);
  if (!vs.length) throw new Error('feed de Shorts vazio');
  return vs.slice(0, 6).map(v => ({ id: v.id, titulo: v.titulo.replace(/\s*#\S+/g, '').trim(), data: v.data }));
});
await passo('tiktok', async () => {
  // A página pública de incorporação do perfil traz os vídeos em JSON. Fixados vêm primeiro, por isso ordena pelo id
  // (os 32 bits altos do id do TikTok são o horário de publicação). Capas são baixadas porque os links expiram.
  const r = await fetch('https://www.tiktok.com/embed/@ascen.cripto', { headers: { 'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36' } });
  if (!r.ok) throw new Error(`TikTok HTTP ${r.status}`);
  const h = await r.text();
  const m = h.match(/id="__FRONTITY_CONNECT_STATE__"[^>]*>([\s\S]*?)<\/script>/);
  if (!m) throw new Error('TikTok sem dados');
  const acha = o => { if (o && typeof o === 'object') { if (Array.isArray(o.videoList)) return o.videoList; for (const v of Object.values(o)) { const x = acha(v); if (x) return x; } } return null; };
  const lista = (acha(JSON.parse(m[1])) || []).filter(v => v.id && v.coverUrl && !v.privateItem);
  if (!lista.length) throw new Error('TikTok sem vídeos');
  lista.sort((a, b) => (BigInt(b.id) > BigInt(a.id) ? 1 : -1));
  const pasta = new URL('../assets/tt/', import.meta.url);
  await mkdir(pasta, { recursive: true });
  const vids = [];
  for (const v of lista.slice(0, 8)) {
    const c = await fetch(v.coverUrl);
    if (!c.ok) continue;
    await writeFile(new URL(`${v.id}.jpg`, pasta), Buffer.from(await c.arrayBuffer()));
    const titulo = (v.desc || '').replace(/#\S+/g, '').replace(/^[^\p{L}\p{N}]+/u, '').replace(/\s+-\s*$/, '').replace(/\s+/g, ' ').trim();
    vids.push({ id: v.id, titulo, data: new Date(Number(BigInt(v.id) >> 32n) * 1000).toISOString(), imagem: `assets/tt/${v.id}.jpg` });
  }
  if (!vids.length) throw new Error('TikTok sem capas');
  for (const f of await readdir(pasta)) if (!vids.some(v => f.startsWith(v.id))) await unlink(new URL(f, pasta));
  return vids;
});
await passo('newsletter', newsletter);
// Instagram: só roda quando existir o segredo IG_TOKEN (API oficial da Meta). As imagens são baixadas para o repositório,
// porque os links de mídia do Instagram expiram.
if (process.env.IG_TOKEN) await passo('instagram', async () => {
  const url = `https://graph.instagram.com/me/media?fields=id,caption,media_type,media_url,thumbnail_url,permalink,timestamp&limit=6&access_token=${process.env.IG_TOKEN}`;
  const r = await fetch(url);
  if (!r.ok) throw new Error(`Instagram HTTP ${r.status}`);
  const itens = (await r.json()).data || [];
  const pasta = new URL('../assets/ig/', import.meta.url);
  await mkdir(pasta, { recursive: true });
  const posts = [];
  for (const it of itens) {
    const img = it.media_type === 'VIDEO' ? it.thumbnail_url : it.media_url;
    if (!img) continue;
    const bin = Buffer.from(await (await fetch(img)).arrayBuffer());
    await writeFile(new URL(`${it.id}.jpg`, pasta), bin);
    posts.push({ id: it.id, link: it.permalink, legenda: (it.caption || '').split('\n')[0].slice(0, 140), tipo: it.media_type, data: it.timestamp, imagem: `assets/ig/${it.id}.jpg` });
  }
  for (const f of await readdir(pasta)) if (!posts.some(p => f.startsWith(p.id))) await unlink(new URL(f, pasta));
  return posts;
});
await passo('research', research);

const mudou = JSON.stringify({ ...novo, atualizado: undefined }) !== JSON.stringify({ ...anterior, atualizado: undefined });
if (mudou || !anterior.atualizado) novo.atualizado = new Date().toISOString();
await writeFile(ARQ, JSON.stringify(novo, null, 2) + '\n');

console.log(mudou ? 'data.json atualizado' : 'sem novidades');
await writeFile(ARQ_FALHAS, JSON.stringify(falhas, null, 2) + '\n');

if (erros.length) console.error('Falhas (valor anterior mantido):\n- ' + erros.join('\n- '));
const paradas = Object.keys(falhas).filter(n => Date.now() - new Date(falhas[n]) > LIMITE_HORAS * 36e5);
if (paradas.length) console.log(`::error::Fonte parada há mais de ${LIMITE_HORAS} h: ${paradas.map(n => `${n} (desde ${falhas[n].slice(0, 10)})`).join(', ')}`);
if (erros.length === fontes) console.log('::error::Todas as fontes falharam nesta rodada');
if (paradas.length || erros.length === fontes) process.exitCode = 1;
