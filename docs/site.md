# Site estático (`visualization/web/`)

Versão do painel em HTML, CSS e JavaScript, publicada no GitHub Pages em `https://olucascruz.github.io/dev_to_analysis/`. Mostra o mesmo conteúdo do painel Streamlit, sem servidor.

Todo o cálculo fica no Python. Um gerador escreve JSONs prontos para desenhar, e o navegador só busca esses arquivos e desenha. A única conta feita no navegador é buscar, filtrar e ordenar a lista de artigos, sobre linhas que já vêm prontas.

## Como atualizar os dados

Depois de uma extração nova do bot, ou de uma coleta nova da API:

```powershell
uv run python visualization\src\export_web.py
```

O comando:
- percorre todas as extrações de `data/index.json`, junto com a coleta da API da mesma data, se existir;
- reescreve `visualization/web/data/`;
- gera tudo numa pasta temporária e só então troca pela pasta final, para não deixar o site pela metade se falhar;
- não grava horário de geração nos arquivos. Rodar duas vezes dá os mesmos bytes, então o git só mostra mudança quando os dados mudaram.

Os JSONs gerados vão para o git. Assim, a publicação não precisa rodar Python.

## Como testar localmente

O `fetch` não funciona abrindo o arquivo direto (`file://`). É preciso servir a pasta:

```powershell
uv run python -m http.server 8000 -d visualization\web
```

Depois, abra `http://localhost:8000/`.

Para simular o subcaminho do Pages, sirva `visualization\` e abra `http://localhost:8000/web/`. Todos os caminhos do site são relativos, então funciona igual.

## Como publicar

O workflow `.github/workflows/pages.yml` publica a pasta `visualization/web/` a cada push no `main` que mexa nela. Ele usa `actions/upload-pages-artifact` e `actions/deploy-pages`, e também pode ser disparado à mão na aba Actions.

É preciso configurar uma vez no repositório: **Settings → Pages → Source = GitHub Actions**.

## Dados (`visualization/web/data/`)

```
index.json                            textos do site, abas, extrações disponíveis, a mais recente
<data>/meta.json                      legenda do cabeçalho de cada variante
<data>/<variante>/<página>.json       variante: community (sem a equipe DEV, padrão) ou all
```

As páginas são `overview`, `articles`, `tags`, `users`, `organizations`, `reading-time`, `top-vs-all` e `top-vs-all.no-high-volume`.

Cada opção do painel vira um arquivo gerado antes:
- **Incluir posts da equipe DEV** troca a pasta da variante;
- **Desconsiderar autores com 10 ou mais posts**, na aba Top × todos, troca o arquivo `top-vs-all`.

Cada página é uma lista de **blocos**: `header`, `text`, `kpis`, `cards`, `table`, `chart`, `divider`, `row` (colunas lado a lado) e `stack`. O JSON diz o que mostrar, e o front tem um desenhista para cada tipo de bloco.

Isso difere do plano inicial, que previa um módulo JS por aba. Com blocos, uma aba nova ou alterada só muda o Python; o JS continua o mesmo.

O campo `schema` muda se o formato mudar de um jeito que o front antigo não entenda.

## Gerador (`visualization/src/web_export/`)

| Arquivo | Papel |
|---|---|
| `export_web.py` | Linha de comando: `--out` troca a pasta de saída |
| `build.py` | Percorre as extrações e as variantes e escreve os arquivos e o `index.json` |
| `pages.py` | Uma função por página, que monta os blocos com `metrics`, `texts` e `labels` |
| `blocks.py` | Construtores de cada tipo de bloco; a tabela leva o formato de cada coluna (`labels.column_format`) |
| `chart_data.py` | Dados de cada gráfico já prontos para desenhar: posições, raios, rótulos escolhidos, jitter, ticks e tooltips formatados |
| `formatting.py` | Valores em pt-BR para os tooltips, pelas mesmas regras das tabelas |
| `serialize.py` | Conversão de tipos do numpy, NaN para `null` e escrita atômica |

As regras do que mostrar (destaques, números gerais, pontos com rótulo, linhas do gráfico de tags) ficam em `metrics.py` e os textos em `texts.py`. O Streamlit e o gerador usam as mesmas funções, então os dois painéis não divergem.

## Front (`visualization/web/`)

Módulos ES nativos, sem etapa de build. A única dependência externa é o Chart.js, com versão fixa em `js/vendor.js` e carregado pelo jsDelivr.

| Arquivo | Papel |
|---|---|
| `index.html` | Esqueleto da página: cabeçalho, resumo, lista de artigos e abas |
| `css/tokens.css` | Cores, fontes e espaçamentos. É a mesma paleta do `charts.py`; os gráficos leem essas variáveis. |
| `css/base.css`, `layout.css`, `components.css`, `charts.css` | Reset e tipografia, grade e abas, componentes, área dos gráficos |
| `js/main.js` | Início: lê o `index.json`, monta as partes e liga as opções |
| `js/state.js` | Extração, opções e aba aberta, guardadas na URL: `?data=2026-12-02&equipe-dev=1&aba=usuarios&sem-alto-volume=1` |
| `js/api.js` | Busca dos JSONs, com cache em memória e erro amigável |
| `js/dom.js`, `js/format.js` | Criação de elementos e números em pt-BR |
| `js/blocks/` | Um desenhista por tipo de bloco |
| `js/components/` | Tabela, que ordena ao clicar no cabeçalho, e interruptor |
| `js/charts/` | Tema, plugin de texto (rótulos, valores e pesos) e um módulo por gráfico: `bubble`, `scatter-log`, `bars`, `strip`, `dumbbell` |
| `js/sections/` | Cabeçalho, lista de artigos e abas |

Boas práticas seguidas:
- Os textos dos dados entram como texto (`textContent`), nunca como HTML.
- Os links externos abrem com `rel="noopener noreferrer"`.
- Cada aba só busca o seu JSON quando é aberta. A lista de artigos só carrega quando o expansor é aberto.
- Os gráficos antigos são destruídos antes de desenhar de novo.
- Acessibilidade:
  - abas no padrão WAI-ARIA, com setas, Home e End;
  - interruptores como checkbox com `role="switch"`;
  - cada gráfico tem `aria-label` e uma tabela com os mesmos números ao lado.
- Em telas estreitas, as colunas viram uma só. As tabelas largas rolam dentro da própria caixa.
- A lista de artigos rola dentro de uma caixa de 560 px, com o cabeçalho fixo, e volta ao topo a cada filtro. A altura fica em `ARTICLES_TABLE_HEIGHT`, no `pages.py`.
- As barras de rolagem são finas e arredondadas, nas cores de `tokens.css`.
- Se um arquivo faltar, a seção mostra uma mensagem e o resto da página continua.
