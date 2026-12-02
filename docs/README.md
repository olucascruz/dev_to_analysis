# Documentação — Dev.to analysis

Esta pasta descreve o projeto **no estado em que ele se encontra**. Nada aqui descreve comportamento planejado: onde o código tem limitações ou bugs, eles estão registrados em [problemas-conhecidos.md](problemas-conhecidos.md). A documentação é atualizada junto com cada correção.

## O que o projeto faz

1. Um **bot** (BotCity + Selenium/Chrome) abre `https://dev.to/top/week`, lê os artigos listados na página e salva os dados em `bot_dev_to/results/data.csv` e `data.json`.
2. Um **painel Streamlit** lê esse CSV e mostra rankings, tags mais frequentes, tempo médio de leitura e nuvens de palavras.
3. Um **notebook Jupyter** (`analysis.ipynb`) contém a análise exploratória que deu origem ao painel.

## Índice

| Documento | Conteúdo |
|---|---|
| [arquitetura.md](arquitetura.md) | Estrutura de pastas, fluxo de dados e formato do CSV/JSON |
| [bot.md](bot.md) | Bot de raspagem: `bot.py`, `scraping_data.py`, `config/bot_config.py`, scripts de build |
| [visualizacao.md](visualizacao.md) | Painel Streamlit: `streamlit.py`, `utils.py`, `style.css` |
| [notebook.md](notebook.md) | Análise exploratória em `analysis.ipynb` |
| [ambiente.md](ambiente.md) | Requisitos, instalação, dependências e como executar |
| [problemas-conhecidos.md](problemas-conhecidos.md) | Limitações, bugs e fragilidades do código atual |
