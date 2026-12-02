# Bot de raspagem (`bot_dev_to/`)

Projeto criado a partir do template **BotCity Web**. Usa a classe `WebBot`, que encapsula o Selenium.

## `bot.py` — ponto de entrada

`main()` executa, nesta ordem:

1. Cria um `WebBot` e o configura com `webbot_config()` (veja abaixo).
2. Abre `https://dev.to/top/week` e maximiza a janela.
3. Chama `devto_scraping_data(webbot)` para obter a lista de artigos.
4. Converte a lista de tags de cada artigo em uma string separada por `", "`.
5. Cria `results/` (`os.makedirs(..., exist_ok=True)`) **relativo ao diretório atual**.
6. Grava `results/data.json` com `json.dump`.
7. Grava `results/data.csv` com `csv.DictWriter`, usando as chaves do primeiro artigo como cabeçalho. Se uma linha der erro ao ser gravada, ela é ignorada (`except: continue`).
8. Imprime a lista e a quantidade de artigos no console.
9. Espera 3 segundos e fecha o navegador.

Não há tratamento de erro em torno da raspagem: se alguma exceção acontecer, o bot termina sem gravar nada e o navegador pode ficar aberto.

## `scraping_data.py` — extração

`devto_scraping_data(bot: WebBot) -> list[dict]`

- Busca todos os elementos com classe `crayons-story` **que já estão carregados na página**. Não há rolagem, então só entram os artigos da primeira carga (o dev.to carrega mais conforme a rolagem).
- Ignora cards sem o atributo `data-content-user-id` (por exemplo, anúncios e blocos que não são artigos).
- Para cada card, extrai os campos descritos em [arquitetura.md](arquitetura.md#formato-dos-dados):
  - **Reações e comentários**: pega o texto e remove tudo que não é dígito.
  - **Tags**: `tag.text[2:]`, que remove o prefixo `#` e o caractere seguinte. Isso depende de como o Selenium devolve o texto do link.
  - **Tempo de leitura**: `text[:-9]`, que remove o sufixo `" min read"`.
- Usa a API `find_element_by_*` / `find_elements_by_*`, que só existe no **Selenium 3**.

## `config/bot_config.py` — configuração

`webbot_config(webbot, headless=False) -> WebBot`

| Configuração | Valor |
|---|---|
| Navegador | `Browser.CHROME` |
| Driver | baixado automaticamente com `webdriver_manager` (`ChromeDriverManager().install()`) |
| Headless | `False` por padrão (o navegador aparece na tela) |
| Perfil | temporário (`user_data_dir=None`) |
| Pasta de download | `bot_dev_to\results` (relativa; o bot não faz downloads) |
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

O comando precisa ser executado **de dentro de `bot_dev_to/`**, para que `results/` seja criada no lugar onde o painel e o notebook esperam encontrá-la.
