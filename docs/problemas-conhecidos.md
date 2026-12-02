# Problemas conhecidos

Levantamento iniciado em 02/12/2026. Itens corrigidos vão para a subseção "Resolvidos" da sua área.

## Bot

| # | Problema | Onde | Efeito |
|---|---|---|---|
| B1 | Supõe que todo card tem um segundo link em `.crayons-story__details` (comentários) | `scraping_data.py`, `find_elements_by_tag_name("a")[1]` | Um card sem esse link gera `IndexError` e interrompe a raspagem inteira |
| B2 | Não há tratamento de erro em `main()` | `bot.py` | Uma falha na raspagem deixa o navegador aberto e não grava nenhum arquivo |
| B3 | Linhas com erro são descartadas sem aviso | `bot.py`, `except: continue` | O CSV pode ficar incompleto sem que ninguém perceba |
| B4 | Lista vazia quebra a gravação | `bot.py`, `list_dict_stories[0]` | Se a página mudar e nenhum card for encontrado, dá `IndexError` |
| B5 | Só lê os artigos da primeira carga da página | `scraping_data.py` | Sem rolagem, os artigos carregados depois ficam de fora |
| B6 | Seletores e cortes de texto fixos | `scraping_data.py` (`[2:]`, `[:-9]`, classes CSS) | Qualquer mudança no HTML ou no idioma do dev.to quebra a extração |
| B7 | `results/` é relativa ao diretório atual | `bot.py` | Rodar o bot de outra pasta grava os resultados onde o painel não os encontra |
| B8 | `download_folder_path` aponta para `bot_dev_to\results` | `config/bot_config.py` | Não bate com a pasta real; não quebra nada porque o bot não baixa arquivos |
| B9 | `json.dump` sem `encoding` | `bot.py` | Usa a codificação padrão do sistema (inofensivo hoje porque `ensure_ascii=True`) |

## Painel

| # | Problema | Onde | Efeito |
|---|---|---|---|
| P1 | `style.css` aberto com caminho relativo | `streamlit.py` | Rodar fora de `visualization/src/` mostra "without css file" e o painel não aparece |
| P2 | CSV ausente só é avisado no terminal | `streamlit.py`, `load_data()` | A página fica parada em "Loading data..." sem explicar o motivo |
| P3 | Contagem dos rankings localizada pelo título | `streamlit.py` | Com títulos repetidos, a contagem exibida pode ser a do artigo errado |
| P4 | `count_occurrences_with_threshold` não é usada | `utils.py` | Código morto |

## Notebook

| # | Problema | Efeito |
|---|---|---|
| N1 | `count_tag_occurrences` não ignora `NaN` | Falha se algum artigo não tiver tags |
| N2 | Caminho `results\data.csv` relativo e com barra do Windows | Só funciona com `bot_dev_to/` como diretório de trabalho, no Windows |

## Ambiente e dependências

| # | Problema | Efeito |
|---|---|---|
| A2 | Selenium 3.141.0 e `urllib3` 1.26 fixados | A API `find_element_by_*` foi removida no Selenium 4; atualizar exige reescrever a raspagem. Também gera vários `SyntaxWarning` no Python 3.12 (inofensivos) |
| A7 | `botcity-framework-web` 0.8.4 ainda instala pacotes que o projeto não usa | `msedge-selenium-tools`, `opencv-python` e outros entram como dependências transitivas |

### Resolvidos

| # | Problema | Solução |
|---|---|---|
| A1 | `requirements.txt` em UTF-16 | Substituído por `pyproject.toml` + `uv.lock` |
| A3 | `requirements.txt` com pacotes não usados | O `pyproject.toml` lista só as dependências diretas; Jupyter fica no grupo `dev` |
| A4 | venv dependia de um Python da Microsoft Store que sumiu | Ambiente recriado pelo uv em `.venv/`, com o Python fixado em `.python-version` (o uv baixa um, se faltar) |
| A8 | venv antigo e quebrado em `../venv` | Apagado |
| A6 | README não mencionava o Chrome | Requisito documentado em [ambiente.md](ambiente.md) e no README |
