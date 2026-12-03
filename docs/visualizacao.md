# Painel Streamlit (`visualization/src/`)

## Como executar

```powershell
uv run streamlit run visualization\src\app.py
```

Os caminhos são calculados a partir do próprio arquivo. Por isso o painel também roda de dentro da pasta, com `cd visualization\src` e depois `uv run streamlit run app.py`. Antes, o bot precisa ter gerado pelo menos uma extração em `data/`.

Há também uma versão estática deste painel, para o GitHub Pages, gerada a partir dos mesmos `metrics.py`, `texts.py` e `labels.py`. Ela está descrita em [site.md](site.md).

## Arquivos

| Arquivo | Papel |
|---|---|
| `app.py` | A página: cabeçalho, seletor de extração, opção da equipe DEV, lista de artigos e abas. Não calcula nem desenha nada; chama as seções. |
| `sections/` | Uma parte da página por arquivo, cada um com `render(df)`: `overview.py` (números e destaques), `articles.py` (lista com filtros), `tags.py`, `users.py`, `organizations.py`, `reading_time.py` e `top_vs_all.py` (as abas) |
| `data.py` | Leitura de `data/index.json` e das extrações do bot, leitura das coletas da API (`api_dev_to/data/`, em `load_api_collection`), colunas derivadas e as constantes de grupo (`Organização`, `Independente`, `devteam`). As duas fontes são lidas separadas. |
| `metrics.py` | Agregações: grupos, organizações, usuários, tags, faixas de tempo de leitura e palavras mais frequentes nos títulos. Só pandas, sem Streamlit. |
| `charts.py` | Gráficos em Altair, todos com tooltip |
| `labels.py` | Nome de cada coluna na tela (tabelas e tooltips) e os textos de ajuda. Para renomear uma coluna em todo o painel, mude só aqui. |
| `ui.py` | Peças de Streamlit reaproveitadas: cards de destaque, cabeçalho de seção e `ui.table()`, que mostra um DataFrame com os nomes de `labels.py` e o formato padrão de cada coluna: link "abrir ↗", título largo, medianas sem casas decimais, leitura em "min". `overrides` troca o formato de uma coluna só naquela tabela, como a barra de reações. |
| `style.css` | Fonte do sistema, cor do texto e espaçamentos |
| `.streamlit/config.toml` | Tema claro fixo. Há uma cópia na raiz do repositório porque o Streamlit lê o arquivo do diretório de onde é executado. |

## Dados

- `data.load_index()` lê `data/index.json`. Se o arquivo não existir ou estiver inválido, a página mostra um **erro** com o caminho esperado e o comando para rodar o bot, e para de renderizar (`st.stop()`).
- O seletor **Extração**, no canto superior direito, lista as datas do índice com a mais recente primeiro.
- A opção **Incluir posts da equipe DEV**, logo abaixo, vem **desligada** por padrão.
  - Desligada, ela remove de todo o painel (números, destaques, tabela e gráficos) os artigos da organização `devteam` (The DEV Team): anúncios, threads semanais e "Top 7 Featured". Assim os destaques mostram artigos da comunidade. O cabeçalho informa quantos posts foram ocultados.
  - O filtro é só pela organização, não por tag. A tag `watercooler` também aparece em artigos de conteúdo, que esconder por tag tiraria do painel (conferido na extração de 02/12/2026).
  - Posts de membros da equipe publicados sem a organização, como o "Meme Monday", continuam no painel.
- `data.load_extraction(json)` lê o `data.json` da data escolhida (cacheado com `@st.cache_data`) e acrescenta as colunas abaixo.

| Coluna | Significado |
|---|---|
| `rank` | Posição do artigo na página do dev.to (1 = primeiro card) |
| `group` | `Organização` se o artigo foi publicado "for" uma organização; `Independente` caso contrário |
| `comments_per_reaction` | Comentários ÷ reações. Acima de 1, o artigo teve mais conversa do que aplauso. |
| `tags_text` | Tags juntadas por vírgula, para exibir na tabela |

## Layout (de cima para baixo)

A página tem três partes:
- o **resumo**, sempre visível (itens 1 a 3);
- a **lista completa de artigos**, fechada num botão expansível "🔎 Explorar todos os artigos — buscar, filtrar e ordenar" (item 4). Ela só aparece para quem quer buscar;
- as **análises em abas** (itens 5 a 10), nesta ordem:
  - **Tags e títulos**: itens 8 e 9. É a aba aberta por padrão;
  - **Usuários**: item 7;
  - **Organizações**: itens 5 e 6;
  - **Tempo de leitura**: item 10;
  - **Top × todos os posts**: item 11.

Cada parte da página é um módulo em `sections/` com uma função `render(df)`. O `main()` do `app.py` só monta o cabeçalho e chama as seções. Para mudar uma aba, mexa só no arquivo dela.

1. **Cabeçalho**: título, quantidade de artigos, data e hora da coleta e fonte.
2. **Números gerais**: artigos, % publicados por organizações, medianas de reações, comentários e tempo de leitura. O painel usa medianas porque poucos artigos muito reagidos puxariam a média para cima.
3. **Destaques**: quatro cards com o **título do artigo em evidência** (link para o artigo), autor no formato `Nome · Organização`, ou só o nome quando o artigo é independente, e a métrica que o destacou.
   - Os quatro cards têm a mesma altura, a do card com o título mais longo, e a métrica fica alinhada no rodapé. Isso é feito por CSS em `style.css`, que só afeta colunas com card (as que têm `h4`).
   - Mais reagido.
   - Mais comentado.
   - Mais conversa por reação: só concorrem os artigos com reações acima da mediana, senão um artigo com 3 reações e 6 comentários ganharia.
   - Leitura mais longa.
4. **Artigos** (dentro do botão expansível): tabela com todos os artigos, pensada para minerar os melhores. O rótulo do botão é fixo: se mudasse (por exemplo, com a contagem), o Streamlit recriaria o elemento e o fecharia ao mexer nos filtros.
   - Filtros: busca no título, tags (o artigo precisa ter **todas** as escolhidas), "Publicado por" (todos, independentes ou uma organização) e ordenação.
   - Colunas: posição, título, link ("abrir ↗"), usuário (nome), perfil (@), organização, reações (com barra), comentários, comentários por reação, leitura e tags.
5. **Organização vs. independente**: tabela com contagem e medianas por grupo, ao lado de um gráfico de pontos (um ponto por artigo, com traço na mediana).
6. **Organizações: volume × engajamento**: dispersão com artigos no top (x), mediana de reações (y) e total de reações (tamanho do ponto). Só organizações com 3+ artigos têm rótulo. Ao lado, a tabela com os valores.
   - Abaixo, uma tabela com os **3 artigos mais reagidos das 5 organizações com mais artigos no top**: organização, título, reações, comentários e link (`metrics.top_articles_of_top_organizations`). Empates no número de artigos são desfeitos pelo total de reações.
7. **Usuários: volume × engajamento**: a mesma estrutura da seção de organizações, por usuário (autor) (`metrics.author_summary`).
   - Só entram no gráfico os usuários com 2+ artigos; com 1 artigo, todos se amontoariam em x = 1.
   - Têm rótulo os 3 usuários com mais artigos e os 3 com mais reações no total.
   - A tabela ao lado lista todos os usuários, com "Publicou por": as organizações em que o usuário publicou, mais "Independente" se também publicou sem organização.
   - Abaixo, os **3 artigos mais reagidos dos 5 usuários com mais artigos no top**: usuário, título, publicado por (organização ou "Independente"), reações, comentários e link (`metrics.top_articles_of_top_authors`). Empates no número de artigos são desfeitos pelo total de reações.
8. **Tags: popularidade × engajamento**: dispersão com artigos com a tag (x, escala logarítmica) e mediana de reações (y).
   - Tags que aparecem em 1 artigo só ficam de fora.
   - Têm rótulo as 3 tags mais frequentes e as 3 que mais engajam (entre as que têm 5+ artigos); as demais aparecem no tooltip e na tabela ao lado.
9. **Palavras mais frequentes nos títulos**: tabela com as 10 palavras mais frequentes e o número de ocorrências de cada uma (`metrics.top_title_words`).
   - A contagem não diferencia maiúsculas; cada palavra aparece na grafia mais comum (ex.: "AI").
   - Ficam de fora as stopwords em inglês (a lista `STOPWORDS` do pacote `wordcloud`) e os números.
   - Palavras com símbolos, como "c++", "c#" e "node.js", ficam inteiras.
   - Não há agrupamento por radical: "Agent" e "Agents" contam separado.
10. **Tempo de leitura × engajamento**: mediana de reações e de comentários por faixa de tempo de leitura (1–3, 4–6, 7–10 e 11+ min; `metrics.reading_time_summary`).
    - São dois gráficos de barras separados, cada um com sua escala, em vez de duas cores num gráfico só, porque o laranja já significa "Independente" no painel.
    - Cada barra mostra o valor. Ao lado, uma tabela com os mesmos números e a quantidade de artigos por faixa.
11. **Top × todos os posts** (`sections/top_vs_all.py`): o top do bot comparado com todos os posts publicados no mesmo período, coletados pela API ([api.md](api.md)).
    - Usa a coleta da API com a **mesma data** da extração escolhida. Se não houver, a aba mostra um aviso com o comando para coletar.
    - As duas fontes só se encontram em memória: `metrics.mark_top` marca quais posts da API estão no top, pelo `id`. Como a API cobre uns 5 dias, só os artigos do top publicados nesse período entram na comparação; a legenda informa quantos.
    - A opção **Incluir posts da equipe DEV** vale também para os posts da API.
    - A opção **Desconsiderar autores com 10 ou mais posts no período** tira da base as contas de volume muito alto (centenas de posts, quase nenhuma reação).
    - **Números gerais:** posts no período, % sem nenhuma reação, o mínimo de reações entre os artigos do top e quantos posts chegaram a esse mínimo.
    - **Organizações, Tags e Tempo de leitura:** gráfico de halteres. Cada linha liga a fatia em todos os posts (ponto cinza) à fatia no top (ponto azul). À direita aparece o **peso no top**: quantas vezes a categoria é mais comum no top do que no geral (1× = igual; abaixo de 1×, aparece menos no top). Ao lado, uma tabela com os mesmos números. Em Organizações, o texto acima do gráfico mostra também a chance de um post de cada grupo entrar no top.
    - **Tags:** só entram tags com 150 ou mais posts no período. Nas mais raras, um ou dois posts no top fazem o peso disparar (7 posts, 6 no top = 263×). O gráfico mostra as 12 de maior peso e as 8 de menor; a tabela mostra todas.
    - **Autores com 10 ou mais posts:** quantos são, quantos posts e reações somam, e os 10 que mais publicaram, com link para o perfil.
    - A altura desses gráficos é definida por linha (`alt.Step`). Com uma altura total fixa, o Streamlit 1.33 apertava as linhas umas sobre as outras.

## Cores e acessibilidade

- Paleta validada com o validador da skill de dataviz (modo claro, todos os pares):
  - azul `#257de0` para série única e "Organização";
  - laranja `#f47230` para "Independente".
- O laranja tem contraste abaixo de 3:1 com o fundo branco. Para compensar, todo gráfico com as duas cores tem legenda ou rótulo de eixo nomeando o grupo, tooltip e uma tabela com os mesmos números.
- Na aba Top × todos os posts, "Todos os posts" é cinza `#8a8a8a` e o top é azul. O cinza é neutro de propósito, porque é o pano de fundo da comparação e não uma categoria. Por isso o validador reprova só a saturação dele. O contraste fica abaixo de 3:1, e por isso o gráfico tem legenda, tooltip e tabela.
- Grade e eixos em cinza claro (`#e7e7e7` / `#c2c2c2`), textos em `#191919` e `#666666`.
- O tema do Streamlit fica fixo em **claro** (`.streamlit/config.toml`), porque a paleta foi validada para fundo claro e os gráficos têm fundo branco.

## Dependências

- O Altair vem junto com o Streamlit.
- O `st.dataframe` usa o `pyarrow`, fixado em `<26` no `pyproject.toml`. O pyarrow 26 exige NumPy 2 sem declarar isso no pacote, e o projeto está em `numpy<2`.
