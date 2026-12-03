# Bot de raspagem (`bot_dev_to/`)

Projeto criado a partir do template **BotCity Web**. Usa a classe `WebBot`, que encapsula o Selenium.

## `bot.py` — ponto de entrada

Constantes no topo do arquivo:

| Constante | Valor | O que define |
|---|---|---|
| `SOURCE_URL` | `https://dev.to/top/week` | Página raspada; também é gravada na extração |
| `MAX_ARTICLES` | `150` | Quantos artigos coletar. É o número escolhido para a análise. Com `None`, o bot coleta tudo o que a página carregar |

`main()` executa, nesta ordem:

1. Cria um `WebBot` e o configura com `webbot_config()` (veja abaixo).
2. Registra a data e a hora da extração (com o fuso local).
3. Abre `SOURCE_URL` e maximiza a janela.
4. Chama `devto_scraping_data(webbot, max_articles=MAX_ARTICLES)` para obter a lista de artigos. Se a lista vier vazia, imprime `[erro] nenhum artigo coletado...` e encerra com código de saída 1, sem gravar arquivos.
5. Salva a extração com `save_extraction()` (veja [`storage.py`](#storagepy--salvamento)).
6. Espera 3 segundos.

Todo o fluxo fica dentro de um `try/finally`: **o navegador é sempre fechado**, inclusive quando há erro ou saída antecipada. A exceção, se houver, continua aparecendo no console.

Um erro em um card isolado não interrompe o bot (veja abaixo).

## `scraping_data.py` — extração

`devto_scraping_data(bot: WebBot, max_articles=None) -> list[dict]`

1. **Carrega os artigos rolando a página** (`load_articles`). O dev.to mostra 18 artigos de início e carrega mais a cada rolagem até o fim da página. A função:
   - rola até o fim da página e espera 2,5 s (`wait_ms`);
   - repete até atingir `max_articles` ou até passar 2 rolagens seguidas (`stable_scrolls`) sem artigos novos;
   - imprime `N artigos carregados na página`.
2. Busca os cards de artigo (`find_article_cards`): elementos com classe `crayons-story` que têm o atributo `data-content-user-id`. Os que não têm são os **billboards** (anúncios, classe `crayons-story__billboard`).
3. Se houver `max_articles`, mantém só os primeiros `max_articles` cards, na ordem da página.
4. Extrai cada card com `scrape_story(story)`, dentro de um `try`. Se um card falhar, o bot imprime `[aviso] card <id> ignorado: <erro>` e continua com os outros.

**Quantos artigos a página carrega:** nos testes de 02/12/2026, em `/top/week` e `/top/month`, o carregamento parou em **150** na maioria das execuções e em **300** em uma delas. O motivo da diferença não foi investigado. Como o padrão é `MAX_ARTICLES = 150`, a coleta fica em 150 nos dois casos. Até 150, a rolagem leva cerca de 20 segundos.

### Estrutura de um card (verificada em 02/12/2026)

**Topo do card** (`.crayons-story__meta`):

| Situação | Links |
|---|---|
| Artigo de um autor | `a.crayons-avatar` → `/<usuário>`; `a.crayons-story__secondary` com o nome do autor |
| Artigo de um autor **para uma organização** ("Jess Lee for The DEV Team") | além dos anteriores, `a.crayons-logo` → `/<organização>` e um segundo `a.crayons-story__secondary` com o nome da organização |

**Barra de baixo** (`.crayons-story__details`):

| Situação | Contador `.aggregate_reactions_counter` | Links `<a>` na barra |
|---|---|---|
| Artigo com reações (caso de todo o `/top/week`) | existe ("185 reactions") | 2: reações e comentários (`href` termina em `#comments`, texto "Comments 112 comments") |
| Artigo com 0 reações (comum em `/latest`) | não existe | 1: só o de comentários (texto "Add Comment") |

### Campos

A lista completa de campos e tipos está em [arquitetura.md](arquitetura.md#campos-de-cada-artigo). Como cada um é extraído:

- **Título**: `innerHTML` do primeiro link, sem `amp;` e com `.strip()`. Os cards carregados pela rolagem trazem quebras de linha e espaços em volta do título.
- **URL**: `href` desse mesmo primeiro link (`a.crayons-story__hidden-navigation-link`), cortado no `?`. Posts promovidos pelo dev.to vêm com parâmetro de rastreio (ex.: `?bb=264890`). Conferido em 02/12/2026 nos cards iniciais e nos carregados pela rolagem.
- **Reações** (`get_number_reactions`): dígitos do contador, como inteiro. Se não houver contador, `0`.
- **Comentários** (`get_number_comments`): procura, entre os links da barra, o que tem `href` terminando em `#comments`, independente da posição dele, e pega os dígitos do texto. Se não houver link ou número ("Add Comment"), `0`.
- **Tags**: `tag.text[2:]`. O Selenium devolve o texto como `"# discuss"`, então o corte remove o `#` e o espaço.
- **Tempo de leitura**: `text[:-9]`, que remove o sufixo `" min read"`, convertido para inteiro.
- **Autor e organização** (`get_author_and_organization`): o username e o slug vêm do caminho do `href` do avatar e do logo. Cada nome vem do link `a.crayons-story__secondary` que aponta para o mesmo caminho, lido com `textContent` porque um deles fica oculto pelo CSS em telas largas. Sem logo, os campos de organização ficam vazios.

A raspagem foi testada em `/top/week` (18 artigos iniciais, iguais ao HTML da página, e com rolagem até 50, 150 e 300 artigos, todos com ID único) e em `/latest` (artigos com 0 reações e 0 comentários). Autor e organização foram conferidos nos 150 artigos: todos têm autor, e as 77 organizações vieram com nome.

O módulo usa a API do **Selenium 4**: `find_element(By.CLASS_NAME, ...)`, `find_elements(By.CSS_SELECTOR, ...)` etc.

## `storage.py` — salvamento

`save_extraction(data_dir, articles, source_url, extracted_at) -> Path`

1. Cria `data/<AAAA-MM-DD>/`, usando a data da extração.
2. Grava `data.json`: cabeçalho (`extracted_at`, `source`, `count`) mais a lista `articles`, com tipos nativos, em UTF-8 legível e indentado.
3. Grava `data.csv`, com as colunas de `CSV_FIELDS` e as tags unidas por `", "`. Se uma linha der erro, ela não é gravada, e o bot imprime `[aviso] artigo <id> não gravado no CSV: <erro>`.
4. Atualiza `data/index.json` com `update_index()`: adiciona a extração (ou substitui a do mesmo dia), ordena da mais recente para a mais antiga e atualiza `latest`.
5. Imprime `N artigos salvos em <pasta> (M no CSV)`.

O formato dos arquivos está em [arquitetura.md](arquitetura.md#armazenamento-das-extrações).

## `config/bot_config.py` — configuração

O módulo define **`DATA_DIR`**: o caminho absoluto de `data/` na raiz do repositório, calculado a partir de `__file__`. A pasta fica fora de `bot_dev_to/` porque também é lida pelo painel e pelo notebook.

`webbot_config(webbot, headless=False) -> WebBot`

| Configuração | Valor |
|---|---|
| Navegador | `Browser.CHROME` |
| Driver | baixado automaticamente com `webdriver_manager` (`ChromeDriverManager().install()`) |
| Headless | `False` por padrão (o navegador aparece na tela) |
| Perfil | temporário (`user_data_dir=None`) |
| Pasta de download | `DATA_DIR` (o bot não faz downloads) |
| Estratégia de carregamento | `PageLoadStrategy.NORMAL` |
| Argumento extra | `--incognito` |

A função `main()` não passa `headless`, então o bot sempre roda com janela visível.

## Arquivos do BotCity

- **`bot_dev_to.botproj`**: metadados usados pelas ferramentas BotCity (pasta de código `/`, pasta de recursos `/resources/`).
- **`resources/start.png`**: imagem do template. Nenhum código a referencia.
- **`build.ps1`** / **`build.bat`**: compactam o conteúdo de `bot_dev_to/` em `bot_dev_to.zip`, excluindo `venv` e o próprio zip. O `.bat` só chama o `.ps1` com `-executionpolicy bypass`.
- **`build.sh`**: equivalente em Bash, usando `zip`.

O zip gerado é o pacote que se envia ao **BotCity Maestro** para orquestrar o bot. O código atual não usa o SDK do Maestro. Como `DATA_DIR` fica dois níveis acima de `bot.py`, um bot executado a partir do zip grava as extrações fora da pasta do pacote.

## Como executar

```powershell
cd bot_dev_to
uv run python bot.py
```

O bot também pode ser executado de outra pasta, como a raiz do repositório (`uv run python bot_dev_to\bot.py`). As extrações sempre vão para `data/`, na raiz do repositório.
