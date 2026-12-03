# Dev.to analysis
> Bot faz web scraping no site [dev.to](https://dev.to/) pegando os dados dos artigos mais populares da semana (incluindo autor e organização) e salva cada extração em `data/<data>/` (JSON e CSV). <br>
> Gera um painel com os dados obtidos do site, também publicado como site estático no [GitHub Pages](https://olucascruz.github.io/dev_to_analysis/).


## 💻 Pré-requisitos

Antes de começar, verifique se você atendeu aos seguintes requisitos:

- Você instalou o [uv](https://docs.astral.sh/uv/) (`winget install --id=astral-sh.uv -e`). Ele cuida do Python 3.12 e das dependências.
- Você instalou o Google Chrome.
- Você tem uma máquina `<Windows>`.

## 🚀 Clonando Dev.to analysis

Para clonar o Dev.to analysis, siga estas etapas:

Windows:

```
git clone https://github.com/olucascruz/dev_to_analysis.git
```

## ☕ Usando Dev.to analysis

Para usar Dev.to analysis, siga estas etapas:

```powershell
# instalar o ambiente (na raiz do projeto)
uv sync

# coletar os dados
cd bot_dev_to
uv run python bot.py

# abrir o painel
cd ..\visualization\src
uv run streamlit run app.py

# atualizar os dados do site estático (na raiz do projeto)
cd ..\..
uv run python visualization\src\export_web.py
```

A documentação completa está em [docs/](docs/README.md).

## Project Tree
```
dev_to_analysis
├─ .github
│  └─ workflows
│     └─ pages.yml
├─ .gitignore
├─ .python-version
├─ .streamlit
│  └─ config.toml
├─ bot_dev_to
│  ├─ analysis.ipynb
│  ├─ bot.py
│  ├─ bot_dev_to.botproj
│  ├─ build.bat
│  ├─ build.ps1
│  ├─ build.sh
│  ├─ config
│  │  └─ bot_config.py
│  ├─ resources
│  │  └─ start.png
│  ├─ scraping_data.py
│  └─ storage.py
├─ data
│  ├─ index.json
│  └─ <AAAA-MM-DD>
│     ├─ data.csv
│     └─ data.json
├─ docs
├─ pyproject.toml
├─ README.md
├─ uv.lock
└─ visualization
   ├─ web                 site estático (GitHub Pages)
   │  ├─ index.html
   │  ├─ css
   │  ├─ js
   │  └─ data            JSONs gerados por export_web.py
   └─ src
      ├─ .streamlit
      │  └─ config.toml
      ├─ sections
      │  ├─ articles.py
      │  ├─ organizations.py
      │  ├─ overview.py
      │  ├─ reading_time.py
      │  ├─ tags.py
      │  └─ users.py
      ├─ web_export
      ├─ app.py
      ├─ charts.py
      ├─ data.py
      ├─ export_web.py
      ├─ labels.py
      ├─ metrics.py
      ├─ style.css
      └─ ui.py
```
