// Atualiza data.json com o conteúdo mais recente da Ascen Cripto.
// Roda na GitHub Action diária (Node 20+). Uso local: node scripts/atualizar.mjs
// Regra: se uma fonte falhar, mantém o valor anterior daquela seção.

import { readFile, writeFile, mkdir, readdir, unlink } from 'node:fs/promises';

const ARQ = new URL('../data.json', import.meta.url);
const CANAL = 'UC9ht2vXJkPvEAn41qbaFVDA';            // @AscenCripto
const VIDEOS_LONGOS = 'UULF' + CANAL.slice(2);        // só vídeos longos (sem Shorts)
const SHORTS = 'UUSH' + CANAL.slice(2);               // só Shorts
const PLAYLIST_CAST = 'PLGFtzIPkYqnk';                // Ascen Cast
const FEED_NEWS = 'https://ascencriptonewsletter.substack.com/feed';
const PAG_RESEARCH = 'https://ascencripto.com.br/research';

const UA = { 'user-agent': 'Mozilla/5.0 (links.ascencripto.com.br; atualizacao diaria)' };

const ent = (s = '') => s
  .replace(/<!\[CDATA\[([\s\S]*?)\]\]>/g, '$1')
  .replace(/&amp;/g, '&').replace(/&lt;/g, '<').replace(/&gt;/g, '>')
  .replace(/&quot;/g, '"').replace(/&#39;|&#x27;|&apos;/g, "'")
  .replace(/&#(\d+);/g, (_, n) => String.fromCharCode(+n))
  .trim();
const tag = (xml, t) => { const m = xml.match(new RegExp(`<${t}[^>]*>([\\s\\S]*?)</${t}>`)); return m ? ent(m[1]) : ''; };

async function texto(url) {
  const r = await fetch(url, { headers: UA });
  if (!r.ok) throw new Error(`${url} -> HTTP ${r.status}`);
  return r.text();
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

async function newsletter() {
  const xml = await texto(FEED_NEWS);
  const itens = xml.split('<item>').slice(1).map(i => ({
    titulo: tag(i, 'title').replace(/^[^\p{L}\p{N}]+/u, '').trim(),
    resumo: tag(i, 'description'),
    link: tag(i, 'link'),
    data: new Date(tag(i, 'pubDate')).toISOString(),
    imagem: (i.match(/<enclosure[^>]+url="([^"]+)"/) || [])[1] || '',
  })).filter(i => i.link);
  itens.sort((a, b) => b.data.localeCompare(a.data));
  return itens[0];
}

const MESES = { jan: 0, fev: 1, mar: 2, abr: 3, mai: 4, jun: 5, jul: 6, ago: 7, set: 8, out: 9, nov: 10, dez: 11 };
async function research() {
  const html = await texto(PAG_RESEARCH);
  const achados = [];
  const re = /href="(https:\/\/drive\.google\.com\/file\/d\/([A-Za-z0-9_-]+)[^"]*)"/g;
  const links = [...html.matchAll(re)];
  links.forEach((m, k) => {
    // Na página do Framer, título e data ficam DENTRO do link, logo depois do href.
    const fim = k + 1 < links.length ? links[k + 1].index : m.index + 4000;
    const trecho = html.slice(m.index + m[0].length, Math.min(fim, m.index + 4000));
    const textos = trecho.replace(/^[^>]*>/, '').replace(/<[^>]+>/g, '§').split('§').map(s => ent(s)).filter(Boolean);
    const iData = textos.findIndex(s => /^\d{1,2} de [a-zç]{3}\.? de \d{4}$/i.test(s));
    if (iData < 1) return;
    const [d, mes, ano] = textos[iData].replace('.', '').split(' de ');
    const data = new Date(Date.UTC(+ano, MESES[mes.slice(0, 3).toLowerCase()], +d, 15)); // meio-dia em São Paulo
    const tituloRel = textos[iData - 1];
    if (!tituloRel || Number.isNaN(data.getTime())) return;
    const img = (trecho.match(/https:\/\/framerusercontent\.com\/images\/[A-Za-z0-9]+\.(?:png|jpe?g|webp)/) || [])[0];
    achados.push({ titulo: tituloRel, data: data.toISOString(), link: `https://drive.google.com/file/d/${m[2]}/view`, imagem: img ? img + '?scale-down-to=1024' : '' });
  });
  if (!achados.length) throw new Error('nenhum relatório encontrado na página do Research');
  achados.sort((a, b) => b.data.localeCompare(a.data));
  return achados[0];
}

const anterior = JSON.parse(await readFile(ARQ, 'utf8').catch(() => '{}'));
const novo = { ...anterior };
const erros = [];

async function passo(nome, fn) {
  try { novo[nome] = await fn(); }
  catch (e) { erros.push(`${nome}: ${e.message}`); }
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
if (erros.length) { console.error('Falhas (valor anterior mantido):\n- ' + erros.join('\n- ')); process.exitCode = erros.length === 4 ? 1 : 0; }
