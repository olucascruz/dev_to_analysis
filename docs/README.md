# Documentação — Dev.to analysis

Esta pasta descreve o projeto **no estado em que ele se encontra**. Nada aqui descreve comportamento planejado: onde o código tem limitações ou bugs, eles estão registrados em [problemas-conhecidos.md](problemas-conhecidos.md). A documentação é atualizada junto com cada correção.

## O que o projeto faz

1. Um **bot** (BotCity + Selenium/Chrome) abre `https://dev.to/top/week`, rola a página, lê os artigos (incluindo autor e organização) e salva cada extração em `data/<data>/` (`data.json` e `data.csv`), registrando-a em `data/index.json`.
2. Um **painel Streamlit** lê as extrações e mostra os artigos em destaque, uma tabela filtrável para encontrar os melhores, comparações entre organizações e independentes, organizações, tags e as palavras mais frequentes nos títulos.
3. Um **site estático** (`visualization/web/`), publicado no GitHub Pages, mostra o mesmo painel sem servidor. Ele lê JSONs gerados pelo Python.
4. Um **notebook Jupyter** (`analysis.ipynb`) contém a análise exploratória que deu origem ao painel.

## Índice

| Documento | Conteúdo |
|---|---|
| [arquitetura.md](arquitetura.md) | Estrutura de pastas, fluxo de dados e formato do CSV/JSON |
| [bot.md](bot.md) | Bot de raspagem: `bot.py`, `scraping_data.py`, `config/bot_config.py`, scripts de build |
| [visualizacao.md](visualizacao.md) | Painel Streamlit: `app.py`, `sections/`, `data.py`, `metrics.py`, `charts.py`, `labels.py`, `ui.py`, `style.css` |
| [site.md](site.md) | Site estático para o GitHub Pages: gerador dos JSONs (`export_web.py`, `web_export/`), front em `visualization/web/` e publicação |
| [notebook.md](notebook.md) | Análise exploratória em `analysis.ipynb` |
| [api.md](api.md) | Coleta de todos os posts da semana pela API (`api_dev_to/`), base de comparação para o top |
| [ambiente.md](ambiente.md) | Requisitos, instalação, dependências e como executar |
| [problemas-conhecidos.md](problemas-conhecidos.md) | Limitações, bugs e fragilidades do código atual |
