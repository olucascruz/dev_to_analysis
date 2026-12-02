# Ambiente e execução

## Requisitos

- Windows (os caminhos e scripts assumem Windows; há um `build.sh` para Linux/macOS).
- Python ≥ 3.10. O `venv` local foi criado com **Python 3.12.10** (versão da Microsoft Store).
- Google Chrome instalado. O ChromeDriver é baixado automaticamente pelo `webdriver-manager`.
- Internet, para raspar o dev.to, baixar o driver e carregar a fonte do painel.

## Instalação

Na pasta que contém `dev_to_analysis/` (o venv fica ao lado do repositório, não dentro dele):

```powershell
python -m venv venv
venv\Scripts\Activate.ps1
pip install -r dev_to_analysis\requirements.txt
```

## Execução

```powershell
# 1. Coletar os dados
cd dev_to_analysis\bot_dev_to
python bot.py

# 2. Abrir o painel
cd ..\visualization\src
streamlit run streamlit.py
```

O passo 1 abre uma janela do Chrome (modo anônimo), que fecha sozinha ao terminar. O passo 2 abre o painel no navegador (por padrão em `http://localhost:8501`).

Para empacotar o bot para o BotCity Maestro, rode `build.bat` dentro de `bot_dev_to/`.

## Dependências principais

O `requirements.txt` é um `pip freeze` completo (cerca de 95 pacotes, todos com versão fixa) e está gravado em **UTF-16**. Os pacotes que o código usa de fato são:

| Pacote | Versão | Uso |
|---|---|---|
| `botcity-framework-web` | 0.8.4 | `WebBot`, `Browser`, `By`, `PageLoadStrategy` |
| `selenium` | 3.141.0 | Base do BotCity; API `find_element_by_*` |
| `webdriver-manager` | 4.0.1 | Download automático do ChromeDriver |
| `urllib3` | 1.26.18 | Exigido pelo Selenium 3 |
| `pandas` | 2.2.1 | Leitura e manipulação do CSV |
| `streamlit` | 1.33.0 | Painel |
| `matplotlib` | 3.8.4 | Gráficos |
| `wordcloud` | 1.9.3 | Nuvens de palavras |
| `ipykernel` / `ipython` | 6.29.4 / 8.23.0 | Notebook |

O restante são dependências transitivas ou pacotes que estão instalados sem serem usados, como `botcity-maestro-sdk`, `opencv-python`, `beautifulsoup4`, `msedge-selenium-tools` e `cookiecutter`.
