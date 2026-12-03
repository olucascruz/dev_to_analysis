# Arquitetura

## Estrutura de pastas

```
dev_to_analysis/
├─ bot_dev_to/                 # Bot de raspagem (projeto BotCity)
│  ├─ bot.py                   # Ponto de entrada do bot
│  ├─ scraping_data.py         # Extração dos dados de cada artigo
│  ├─ config/
│  │  └─ bot_config.py         # Configuração do WebBot (Chrome, driver, opções)
│  ├─ resources/
│  │  └─ start.png             # Recurso padrão do template BotCity (não usado pelo código)
│  ├─ results/                 # Criada em tempo de execução: data.csv e data.json
│  ├─ analysis.ipynb           # Análise exploratória
│  ├─ bot_dev_to.botproj       # Metadados do projeto BotCity
│  └─ build.bat / build.ps1 / build.sh   # Empacotam o bot em bot_dev_to.zip
├─ visualization/
│  └─ src/
│     ├─ streamlit.py          # Painel
│     ├─ utils.py              # Funções de contagem e gráficos
│     └─ style.css             # Estilo do painel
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
 bot.py  →  results/data.json
         →  results/data.csv
       │
       ├────────────► analysis.ipynb   (lê results\data.csv)
       │
       ▼
 visualization/src/streamlit.py
   (lê ../../bot_dev_to/results/data.csv via utils.get_data_path())
```

Os dois lados se comunicam só pelo arquivo `data.csv`. Não há banco de dados, agendamento nem API.

## Formato dos dados

Cada artigo vira um registro com estes campos:

| Campo | Origem na página | Tipo no CSV | Observação |
|---|---|---|---|
| `id` | atributo `data-feed-content-id` do card | texto/inteiro | ID do artigo no dev.to |
| `title` | `innerHTML` do primeiro `<a>` do card | texto | `amp;` é removido (`&amp;` → `&`) |
| `number_reactions` | `.aggregate_reactions_counter` | inteiro (gravado como string só de dígitos) | |
| `number_comments` | segundo `<a>` de `.crayons-story__details` | inteiro (gravado como string só de dígitos) | Pode ficar vazio |
| `tags` | links em `.crayons-story__tags` | texto | Tags separadas por `", "`, sem o `#` |
| `minutes_to_read` | texto do `<small>` | inteiro | Ex.: `"5 min read"` → `"5"` |

- **JSON** (`data.json`): lista de objetos. As tags já estão unidas em string, e o arquivo é gravado em UTF-8 (caracteres não ASCII, como emojis nos títulos, aparecem escapados como `\uXXXX`).
- **CSV** (`data.csv`): UTF-8, com cabeçalho e as colunas na ordem da tabela acima.
