# Ambiente e execução

O ambiente é gerenciado pelo **[uv](https://docs.astral.sh/uv/)**: ele resolve as dependências, cria o ambiente virtual e roda os comandos dentro dele.

## Requisitos

- Windows (os caminhos e scripts assumem Windows; há um `build.sh` para Linux/macOS).
- [uv](https://docs.astral.sh/uv/getting-started/installation/): `winget install --id=astral-sh.uv -e`
- Python **3.12**, fixado em `.python-version`. Se não houver um Python 3.12 na máquina, o uv baixa um sozinho.
- Google Chrome instalado. O ChromeDriver é baixado automaticamente pelo `webdriver-manager`.
- Internet, para raspar o dev.to, baixar o driver e carregar a fonte do painel.

## Arquivos do ambiente

| Arquivo | Função |
|---|---|
| `pyproject.toml` | Dependências diretas do projeto, com o motivo de cada versão fixada |
| `uv.lock` | Versões exatas de todas as dependências (incluindo as transitivas). Gerado pelo uv: **não editar à mão** e sempre commitar |
| `.python-version` | Versão do Python do projeto (`3.12`) |
| `.venv/` | Ambiente virtual criado pelo `uv sync`, fora do git |

## Instalação

Na raiz do repositório:

```powershell
uv sync
```

Esse comando cria `.venv/` e instala as dependências do projeto e do grupo `dev` (Jupyter). Para instalar sem o grupo `dev`, use `uv sync --no-dev`.

Não é preciso ativar o venv: o `uv run` executa os comandos já dentro dele.

## Execução

```powershell
# 1. Coletar os dados
cd bot_dev_to
uv run python bot.py

# 2. Abrir o painel
cd ..\visualization\src
uv run streamlit run streamlit.py
```

O passo 1 abre uma janela do Chrome (modo anônimo), que fecha sozinha ao terminar. O passo 2 abre o painel no navegador (por padrão em `http://localhost:8501`).

Para o notebook, selecione no editor o kernel `.venv\Scripts\python.exe`.

Para empacotar o bot para o BotCity Maestro, rode `build.bat` dentro de `bot_dev_to/`.

## ChromeDriver

O `webdriver-manager` baixa o ChromeDriver compatível com o Chrome instalado e guarda em `%USERPROFILE%\.wdm\`:

- `drivers\chromedriver\win64\<versão>\`: os drivers baixados
- `drivers.json`: cache com o caminho do executável de cada versão

Se o bot falhar ao abrir o Chrome com `OSError: [WinError 193] ... não é um aplicativo Win32 válido`, o cache está apontando para um arquivo que não é o `chromedriver.exe`. Isso aconteceu com a versão 4.0.1 do pacote. Para resolver, apague a pasta `%USERPROFILE%\.wdm` e rode o bot de novo: o driver é baixado outra vez.

## Gerenciando dependências

```powershell
uv add <pacote>              # adiciona ao projeto
uv add --dev <pacote>        # adiciona ao grupo dev
uv remove <pacote>           # remove
uv lock --upgrade-package <pacote>   # atualiza um pacote dentro das restrições do pyproject
```

Esses comandos atualizam o `pyproject.toml` e o `uv.lock` juntos. Commite os dois.

## Dependências

### Projeto

| Pacote | Versão | Uso |
|---|---|---|
| `botcity-framework-web` | 0.8.4 | `WebBot`, `Browser`, `By`, `PageLoadStrategy` |
| `selenium` | 3.141.0 | Base do BotCity; `scraping_data.py` usa a API `find_element_by_*`, que só existe no Selenium 3 |
| `urllib3` | < 2 | Exigido pelo Selenium 3 |
| `webdriver-manager` | 4.1.2 | Download automático do ChromeDriver. A 4.0.1 devolvia o arquivo errado com os ChromeDrivers atuais |
| `pandas` | 2.2.1 | Leitura e manipulação do CSV |
| `numpy` | < 2 | pandas 2.2.1 foi compilado para numpy 1.x |
| `streamlit` | 1.33.0 | Painel |
| `matplotlib` | 3.8.4 | Gráficos |
| `wordcloud` | 1.9.3 | Nuvens de palavras |

### Grupo `dev`

| Pacote | Versão | Uso |
|---|---|---|
| `ipykernel` | 6.29.4 | Kernel do notebook `analysis.ipynb` |

As versões são as mesmas do antigo `requirements.txt`, exceto o `webdriver-manager`. A atualização para versões novas (principalmente Selenium 4) está registrada em [problemas-conhecidos.md](problemas-conhecidos.md).
