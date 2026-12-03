# Problemas conhecidos

Levantamento iniciado em 02/12/2026. Itens corrigidos vão para a subseção "Resolvidos" da sua área.

## Bot

| # | Problema | Onde | Efeito |
|---|---|---|---|
| B10 | `webdriver-manager` 4.0.1 devolve o caminho de `THIRD_PARTY_NOTICES.chromedriver` em vez de `chromedriver.exe` | `config/bot_config.py`, `ChromeDriverManager().install()` | **O bot não abre o Chrome** (`OSError: [WinError 193] ... não é um aplicativo Win32 válido`). Bug conhecido do pacote com o formato atual do zip do ChromeDriver. Verificado em 02/12/2026 com o Chrome 158 |
| B2 | Não há tratamento de erro em `main()` | `bot.py` | Uma falha fora da raspagem dos cards (navegador, gravação) deixa o navegador aberto |
| B3 | Linhas com erro são descartadas sem aviso | `bot.py`, `except: continue` | O CSV pode ficar incompleto sem que ninguém perceba |
| B5 | Só lê os artigos da primeira carga da página | `scraping_data.py` | Sem rolagem, os artigos carregados depois ficam de fora |
| B6 | Seletores e cortes de texto fixos | `scraping_data.py` (`[2:]`, `[:-9]`, classes CSS) | **Verificado em 02/12/2026: os cortes funcionam** (`"# discuss"` → `discuss`, `"7 min read"` → `7`). Risco só se o dev.to mudar o HTML ou o idioma
| B7 | `results/` é relativa ao diretório atual | `bot.py` | Rodar o bot de outra pasta grava os resultados onde o painel não os encontra |
| B8 | `download_folder_path` aponta para `bot_dev_to\results` | `config/bot_config.py` | Não bate com a pasta real; não quebra nada porque o bot não baixa arquivos |
| B9 | `json.dump` sem `encoding` | `bot.py` | Usa a codificação padrão do sistema (inofensivo hoje porque `ensure_ascii=True`) |

### Resolvidos

| # | Problema | Solução |
|---|---|---|
| B1 | Comentários lidos pela posição `a[1]` e reações sem valor padrão | O link de comentários é achado pelo `href` (`#comments`); sem contador ou link, o valor é `"0"`; cada card fica num `try` próprio e, se falhar, é ignorado com aviso. Testado em `/top/week` e `/latest` |
| B4 | Lista vazia quebrava a gravação (`IndexError`) | `bot.py` avisa, fecha o navegador e sai com código 1 sem gravar nada |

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
