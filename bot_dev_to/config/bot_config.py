from botcity.web import WebBot, Browser, PageLoadStrategy
from botcity.web.browsers.chrome import default_options
from webdriver_manager.chrome import ChromeDriverManager
from pathlib import Path

# data/ na raiz do repositório, independente do diretório de onde o bot é executado.
# Fica fora de bot_dev_to/ porque é lida também pelo painel e pelo site.
DATA_DIR = Path(__file__).resolve().parent.parent.parent / "data"


def webbot_config(webbot: WebBot, headless: bool = False) -> WebBot:
    """
    Configures the settings for a WebBot instance.

    Args:
        webbot (WebBot): The WebBot instance to configure.
        headless (bool, optional): Whether to run in headless mode. Defaults to False.
    """
    
    # Configure whether or not to run on headless mode
    webbot.headless = headless
    
    # Define o navegador como Chrome
    webbot.browser = Browser.CHROME

    # Baixa e configura o ChromeDriver mais recente automaticamente
    webbot.driver_path = ChromeDriverManager().install()

    def_options = default_options(
        headless=webbot.headless,
        download_folder_path=str(DATA_DIR),
        user_data_dir=None,  # Informing None here will generate a temporary directory
        page_load_strategy=PageLoadStrategy.NORMAL
    )

    # Argumento customizado para navegação anônima no Chrome
    def_options.add_argument("--incognito")
    
    # Update the options to use the customized Options.
    webbot.options = def_options
    
    return webbot