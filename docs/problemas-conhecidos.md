# Problemas conhecidos

Levantamento iniciado em 02/12/2026. Itens corrigidos vão para a subseção "Resolvidos" da sua área.

## Bot

| # | Problema | Onde | Efeito |
|---|---|---|---|
| B5 | Só lê os artigos da primeira carga da página | `scraping_data.py` | Sem rolagem, os artigos carregados depois ficam de fora |
| B6 | Seletores e cortes de texto fixos | `scraping_data.py` (`[2:]`, `[:-9]`, classes CSS) | **Verificado em 02/12/2026: os cortes funcionam** (`"# discuss"` → `discuss`, `"7 min read"` → `7`). Risco só se o dev.to mudar o HTML ou o idioma

### Resolvidos

| # | Problema | Solução |
|---|---|---|
| B1 | Comentários lidos pela posição `a[1]` e reações sem valor padrão | O link de comentários é achado pelo `href` (`#comments`); sem contador ou link, o valor é `"0"`; cada card fica num `try` próprio e, se falhar, é ignorado com aviso. Testado em `/top/week` e `/latest` |
| B2 | Sem tratamento de erro em `main()`: uma falha deixava o navegador aberto | Fluxo dentro de `try/finally`, com `stop_browser()` no `finally`. Testado com uma falha simulada: o chromedriver foi encerrado |
| B3 | Linhas do CSV com erro eram descartadas sem aviso | Cada falha gera `[aviso] artigo <id> não gravado no CSV`, e o resumo final mostra coletados e gravados |
| B4 | Lista vazia quebrava a gravação (`IndexError`) | `bot.py` avisa, fecha o navegador e sai com código 1 sem gravar nada |
| B7 | `results/` era relativa ao diretório atual | `RESULTS_DIR` em `config/bot_config.py`, calculado a partir de `__file__`. Testado rodando da raiz do repositório |
| B8 | `download_folder_path` não batia com a pasta real | Passou a usar `RESULTS_DIR` |
| B9 | `json.dump` sem `encoding` | Grava em UTF-8 |
| B10 | `webdriver-manager` 4.0.1 devolvia o caminho de `THIRD_PARTY_NOTICES.chromedriver` em vez de `chromedriver.exe`, e o bot não abria o Chrome (`WinError 193`) | Atualizado para 4.1.2. Veja em [ambiente.md](ambiente.md#chromedriver) como limpar o cache, se o erro voltar |

## Painel

Nenhum problema em aberto.

### Resolvidos

| # | Problema | Solução |
|---|---|---|
| P1 | `style.css` aberto com caminho relativo, e o painel não aparecia sem ele | Caminho absoluto (`CSS_PATH`); sem o arquivo, só um aviso no terminal e o painel aparece com o estilo padrão. Testado rodando da raiz e sem o CSS |
| P2 | CSV ausente só era avisado no terminal | `st.error` na página, com o caminho esperado e o comando do bot, seguido de `st.stop()`. Testado sem o CSV |
| P3 | Contagem dos rankings localizada pelo título | Rankings com `iterrows()` sobre o DataFrame ordenado. Testado: contagens iguais às do CSV |
| P4 | `count_occurrences_with_threshold` não era usada | Removida de `utils.py` (continua no notebook) |

## Notebook

Nenhum problema em aberto.

### Resolvidos

| # | Problema | Solução |
|---|---|---|
| N1 | Artigo sem tags (`NaN`) quebrava a contagem e a nuvem de tags | `count_tag_occurrences` ignora valores que não são string, e a nuvem usa `dropna()`. Testado executando o notebook inteiro com um artigo sem tags |
| N2 | Caminho `results\data.csv` com barra do Windows | `results/data.csv`, relativo à pasta do notebook e portável entre sistemas |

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
