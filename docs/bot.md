# Bot de raspagem (`bot_dev_to/`)

Projeto criado a partir do template **BotCity Web**. Usa a classe `WebBot`, que encapsula o Selenium.

## `bot.py` — ponto de entrada

`main()` executa, nesta ordem:

1. Cria um `WebBot` e o configura com `webbot_config()` (veja abaixo).
2. Abre `https://dev.to/top/week` e maximiza a janela.
3. Chama `devto_scraping_data(webbot)` para obter a lista de artigos. Se a lista vier vazia, imprime `[erro] nenhum artigo coletado...` e encerra com código de saída 1, sem gravar arquivos.
4. Converte a lista de tags de cada artigo em uma string separada por `", "`.
5. Cria a pasta `RESULTS_DIR` (`bot_dev_to/results/`, veja abaixo).
6. Grava `data.json` em UTF-8 com `json.dump`.
7. Grava `data.csv` em UTF-8 com `csv.DictWriter`, usando as chaves do primeiro artigo como cabeçalho. Se uma linha der erro, ela não é gravada, e o bot imprime `[aviso] artigo <id> não gravado no CSV: <erro>`.
8. Imprime a lista e o resumo `N artigos coletados, M gravados no CSV em <pasta>`.
9. Espera 3 segundos.

Todo o fluxo fica dentro de um `try/finally`: **o navegador é sempre fechado**, inclusive quando há erro ou saída antecipada. A exceção, se houver, continua aparecendo no console.

Um erro em um card isolado não interrompe o bot (veja abaixo).

Como os caminhos são calculados a partir do próprio arquivo, o bot pode ser executado de qualquer pasta (por exemplo, `uv run python bot_dev_to\bot.py` na raiz do repositório). Os resultados sempre vão para `bot_dev_to/results/`.

## `scraping_data.py` — extração

`devto_scraping_data(bot: WebBot) -> list[dict]`

- Busca todos os elementos com classe `crayons-story` **que já estão carregados na página**. Não há rolagem, então só entram os artigos da primeira carga (o dev.to carrega mais conforme a rolagem).
- Ignora cards sem o atributo `data-content-user-id`. Na página, esses cards são os **billboards** (anúncios, classe `crayons-story__billboard`).
- Cada card é extraído por `scrape_story(story)`, dentro de um `try`. Se um card falhar, o bot imprime `[aviso] card <id> ignorado: <erro>` e continua com os outros.

### Estrutura de um card (verificada em 02/12/2026)

Na barra `.crayons-story__details` de cada card:

| Situação | Contador `.aggregate_reactions_counter` | Links `<a>` na barra |
|---|---|---|
| Artigo com reações (caso de todo o `/top/week`) | existe ("185 reactions") | 2: reações e comentários (`href` termina em `#comments`, texto "Comments 112 comments") |
| Artigo com 0 reações (comum em `/latest`) | não existe | 1: só o de comentários (texto "Add Comment") |

### Campos

- **Reações** (`get_number_reactions`): dígitos do contador. Se não houver contador, `"0"`.
- **Comentários** (`get_number_comments`): procura, entre os links da barra, o que tem `href` terminando em `#comments`, independente da posição dele, e pega os dígitos do texto. Se não houver link ou número ("Add Comment"), `"0"`.
- **Tags**: `tag.text[2:]`. O Selenium devolve o texto como `"# discuss"`, então o corte remove o `#` e o espaço.
- **Tempo de leitura**: `text[:-9]`, que remove o sufixo `" min read"`.

A raspagem foi testada em `/top/week` (18 artigos, iguais ao HTML da página) e em `/latest` (artigos com 0 reações e 0 comentários).

O módulo usa a API do **Selenium 4**: `find_element(By.CLASS_NAME, ...)` e `find_elements(By.TAG_NAME, ...)`.

## `config/bot_config.py` — configuração

O módulo define **`RESULTS_DIR`**: o caminho absoluto de `bot_dev_to/results/`, calculado a partir de `__file__`. É a pasta onde o bot grava `data.json` e `data.csv`.

`webbot_config(webbot, headless=False) -> WebBot`

| Configuração | Valor |
|---|---|
| Navegador | `Browser.CHROME` |
| Driver | baixado automaticamente com `webdriver_manager` (`ChromeDriverManager().install()`) |
| Headless | `False` por padrão (o navegador aparece na tela) |
| Perfil | temporário (`user_data_dir=None`) |
| Pasta de download | `RESULTS_DIR` (o bot não faz downloads) |
| Estratégia de carregamento | `PageLoadStrategy.NORMAL` |
| Argumento extra | `--incognito` |

A função `main()` não passa `headless`, então o bot sempre roda com janela visível.

## Arquivos do BotCity

- **`bot_dev_to.botproj`**: metadados usados pelas ferramentas BotCity (pasta de código `/`, pasta de recursos `/resources/`).
- **`resources/start.png`**: imagem do template. Nenhum código a referencia.
- **`build.ps1`** / **`build.bat`**: compactam o conteúdo de `bot_dev_to/` em `bot_dev_to.zip`, excluindo `venv` e o próprio zip. O `.bat` só chama o `.ps1` com `-executionpolicy bypass`.
- **`build.sh`**: equivalente em Bash, usando `zip`.

O zip gerado é o pacote que se envia ao **BotCity Maestro** para orquestrar o bot. O código atual não usa o SDK do Maestro (`botcity-maestro-sdk` está instalado, mas não é importado).

## Como executar

```powershell
cd bot_dev_to
uv run python bot.py
```

O bot também pode ser executado de outra pasta, como a raiz do repositório (`uv run python bot_dev_to\bot.py`). Os resultados sempre vão para `bot_dev_to/results/`.
