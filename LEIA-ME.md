# Links Ascen (links.ascencripto.com.br)

Página de links própria da Ascen Cripto, substituta do Linktree.

## O que se atualiza sozinho
`scripts/atualizar.mjs` grava `data.json` com:
- último vídeo longo do YouTube (sem Shorts e sem Ascen Cast), feed `UULF` do canal UC9ht2vXJkPvEAn41qbaFVDA;
- últimos 4 episódios do Ascen Cast, playlist PLGFtzIPkYqnk;
- última edição da newsletter, feed do Substack;
- último relatório do Research Free, lido da página ascencripto.com.br/research (link da página do relatório).

A GitHub Action `.github/workflows/atualizar.yml` está agendada de hora em hora (o GitHub atrasa e pula rodadas). Se uma fonte falhar, o valor anterior fica. O e-mail de falha só chega se uma fonte ficar parada por mais de 48 h (`scripts/falhas.json` guarda desde quando) ou se todas caírem juntas.
Rodar na mão: aba Actions do GitHub, "Atualizar conteúdo", Run workflow. Local: `node scripts/atualizar.mjs`.

## Medição
- Todo link da casa leva `utm_source=links&utm_medium=bio&utm_campaign=links-ascen` (a consultoria gratuita ainda leva `utm_content=destaque`).
- Contador de cliques interno: cada clique envia a chave do botão (`data-k`) para um Google Form da Ascen; as respostas ficam só na planilha do time. IDs no bloco `CONFIG` do `ascen.html`.
- Formulário de parcerias: mesmo esquema, outro Google Form. Sem IDs no `CONFIG`, ele abre um e-mail para contato@ascencripto.com.br.

## Editar
- Trocar o destaque do topo: bloco `<!-- Destaque -->` no `ascen.html`.
- Produtos, parceiros e contato: listas no `ascen.html`, cada link com `data-k` próprio (é o nome que aparece no contador).
- Prime volta para a lista quando lançar (fev/2027).
