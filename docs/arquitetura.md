# Arquitetura

## Estrutura de pastas

```
dev_to_analysis/
├─ bot_dev_to/                 # Bot de raspagem (projeto BotCity)
│  ├─ bot.py                   # Ponto de entrada do bot
│  ├─ scraping_data.py         # Rolagem da página e extração dos dados de cada artigo
│  ├─ storage.py               # Salvamento em data/<data>/ e atualização de data/index.json
│  ├─ config/
│  │  └─ bot_config.py         # Configuração do WebBot (Chrome, driver, opções) e DATA_DIR
│  ├─ resources/
│  │  └─ start.png             # Recurso padrão do template BotCity (não usado pelo código)
│  ├─ analysis.ipynb           # Análise exploratória
│  ├─ bot_dev_to.botproj       # Metadados do projeto BotCity
│  └─ build.bat / build.ps1 / build.sh   # Empacotam o bot em bot_dev_to.zip
├─ data/                       # Extrações (versionadas no git)
│  ├─ index.json               # Lista das extrações disponíveis
│  └─ 2026-12-02/
│     ├─ data.json
│     └─ data.csv
├─ visualization/
│  └─ src/
│     ├─ app.py                # Página: cabeçalho, seletor, opção da equipe DEV e abas
│     ├─ sections/             # Uma parte da página por arquivo (resumo, artigos, abas)
│     ├─ data.py               # Leitura das extrações
│     ├─ metrics.py            # Agregações (grupos, organizações, usuários, tags...)
│     ├─ charts.py             # Gráficos em Altair
│     ├─ labels.py             # Nome de cada coluna na tela
│     ├─ ui.py                 # Tabelas, cards e cabeçalhos reaproveitados
│     ├─ style.css             # Estilo do painel
│     └─ .streamlit/config.toml  # Tema claro (cópia também na raiz)
├─ docs/                       # Esta documentação
├─ pyproject.toml              # Dependências do projeto (uv)
├─ uv.lock                     # Versões exatas das dependências
├─ .python-version             # Versão do Python (3.12)
├─ .venv/                      # Ambiente virtual criado pelo uv (fora do git)
└─ README.md
```

Veja [ambiente.md](ambiente.md) para os detalhes do ambiente.

## Fluxo de dados

```
 dev.to/top/week
       │  (Chrome controlado pelo Selenium via BotCity)
       ▼
 scraping_data.devto_scraping_data()  →  lista de dicionários
       │
       ▼
 storage.save_extraction()  →  data/<data>/data.json
                            →  data/<data>/data.csv
                            →  data/index.json (atualizado)
       │
       ├────────────► analysis.ipynb   (extração mais recente, via ../data/index.json)
       │
       ▼
 visualization/src/app.py
   (qualquer extração do data/index.json, escolhida no seletor; padrão: a mais recente)
```

As partes se comunicam só pelos arquivos em `data/`. Não há banco de dados, agendamento nem API.

## Armazenamento das extrações

Cada execução do bot grava uma **extração** em uma pasta com a data local da coleta (`AAAA-MM-DD`). Uma nova execução no mesmo dia **substitui** a extração daquele dia.

Os arquivos são texto, então o git mostra diferenças legíveis entre coletas. Também podem ser lidos direto por JavaScript (`fetch`), o que permite publicar uma visualização estática, por exemplo no GitHub Pages. Como servidores estáticos não listam pastas, o `index.json` é o que diz quais extrações existem.

### `data/index.json`

```json
{
  "latest": "2026-12-02",
  "extractions": [
    {
      "date": "2026-12-02",
      "extracted_at": "2026-12-02T21:06:07-04:00",
      "count": 150,
      "json": "2026-12-02/data.json",
      "csv": "2026-12-02/data.csv"
    }
  ]
}
```

- `latest`: a data da extração mais recente.
- `extractions`: todas as extrações, da mais recente para a mais antiga. Os caminhos são relativos a `data/`.

### `data/<data>/data.json`

```json
{
  "extracted_at": "2026-12-02T21:06:07-04:00",
  "source": "https://dev.to/top/week",
  "count": 150,
  "articles": [ { "id": 5146876, "title": "...", "tags": ["discuss", "career"], ... } ]
}
```

Os campos têm tipos nativos: números como números e tags como lista. O arquivo é UTF-8 legível (`ensure_ascii=False`), com emojis e acentos preservados.

### `data/<data>/data.csv`

Os mesmos artigos em formato plano, em UTF-8 e com cabeçalho. As tags ficam em uma única coluna, separadas por `", "`. Campos vazios (como a organização de um artigo sem grupo) ficam em branco.

## Campos de cada artigo

| Campo | Tipo (JSON) | Origem no card | Observação |
|---|---|---|---|
| `id` | inteiro | atributo `data-feed-content-id` | ID do artigo no dev.to |
| `title` | texto | `innerHTML` do primeiro `<a>` | Sem `amp;` (`&amp;` → `&`) e sem espaços nas pontas |
| `url` | texto | `href` do primeiro `<a>` (`a.crayons-story__hidden-navigation-link`) | Sem query string (posts promovidos vêm com `?bb=...`). Extrações anteriores a este campo não o têm. |
| `number_reactions` | inteiro | `.aggregate_reactions_counter` | `0` se não houver contador |
| `number_comments` | inteiro | link de `.crayons-story__details` com `href` terminando em `#comments` | `0` se não houver link ou número |
| `tags` | lista de textos | links em `.crayons-story__tags` | Sem o `#` |
| `minutes_to_read` | inteiro | texto do `<small>` | `"5 min read"` → `5` |
| `author_username` | texto | `href` de `a.crayons-avatar` no topo do card | `/jess` → `jess` |
| `author_name` | texto | link `a.crayons-story__secondary` que aponta para o autor | |
| `organization_slug` | texto | `href` de `a.crayons-logo`, que só existe em artigos de organização | Vazio quando o artigo não é de uma organização |
| `organization_name` | texto | link `a.crayons-story__secondary` que aponta para a organização | Vazio quando o artigo não é de uma organização |

Na extração de 02/12/2026, 77 dos 150 artigos eram de organizações.

A data de publicação do artigo **não** é coletada. O `<time datetime>` só existe nos 18 cards iniciais: os cards carregados pela rolagem não trazem esse atributo.
