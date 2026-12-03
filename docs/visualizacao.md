# Painel Streamlit (`visualization/src/`)

## Como executar

```powershell
cd visualization\src
uv run streamlit run streamlit.py
```

Como os caminhos são calculados a partir do próprio arquivo, o painel também pode ser aberto de outra pasta, como a raiz do repositório: `uv run streamlit run visualization\src\streamlit.py`. O bot já precisa ter gerado pelo menos uma extração em `data/`. O painel mostra sempre a **mais recente** (`latest` em `data/index.json`).

## `streamlit.py`

### Carregamento

- O `style.css` é lido pelo caminho absoluto `CSS_PATH`, ao lado do script. Se não for encontrado, o terminal mostra `[aviso] style.css não carregado: ...` e o painel continua com o estilo padrão do Streamlit.
- `load_data()` (com `@st.cache_data`) lê o CSV pelo caminho de `utils.get_data_path()`. Se o arquivo não existir, a página mostra um **erro** com o caminho esperado e o comando para rodar o bot, e para de renderizar (`st.stop()`).
- Tags vazias (lidas como `NaN`) são convertidas em string vazia.

### Layout

Página larga (`layout="wide"`, título da aba "dev.to top week") com duas colunas iguais.

**Coluna 1**

1. Título "Dados - Dev.to top week".
2. **Mais reagidos**: os 5 artigos com mais reações, com a contagem de cada um.
3. "TAGS:" com as 5 tags mais comuns entre esses 5 artigos.
4. **Tag com maior frequência**: a tag mais comum no conjunto inteiro.
5. **As tags mais frequentes**: gráfico de barras com as 10 tags mais comuns.
6. Nuvem de palavras das tags.

**Coluna 2**

1. **Média do tempo de leitura**: média de `minutes_to_read`, arredondada.
2. **Mais comentados**: os 5 artigos com mais comentários, com a contagem de cada um.
3. "TAGS:" com as 5 tags mais comuns entre esses 5 artigos.
4. **Palavras mais frequentes nos títulos**: nuvem de palavras dos títulos.

Os rankings percorrem as linhas do DataFrame já ordenado (`iterrows()`), então cada posição mostra o título e a contagem da mesma linha, mesmo que haja títulos repetidos.

## `utils.py`

| Função | O que faz |
|---|---|
| `count_tag_occurrences(tags)` | Recebe uma série de strings `"a, b, c"` e devolve um `dict` tag → contagem. Ignora valores que não são string. |
| `get_articles_most_reacted(data, n=5)` | Os `n` artigos com mais reações. |
| `get_data_path()` | Lê `data/index.json` e devolve o caminho absoluto do `data.csv` da extração mais recente. Se o índice não existir ou estiver inválido, devolve o caminho do próprio `index.json`, para que a mensagem de erro do painel aponte para ele. |
| `plot_bar_chart(st, labels, sizes, title, xlabel, ylabel)` | Gráfico de barras em matplotlib (azul-claro, rótulos inclinados 45° e valor sobre cada barra), exibido com `st.pyplot`. |
| `plot_wordcloud(st, words)` | Nuvem de palavras 800×400 com fundo branco, exibida com `st.pyplot`. |
| `add_blank_spaces(st, num_spaces=4)` | Insere `num_spaces` espaçadores (`st.markdown('##')`) para alinhar as colunas. |

## `style.css`

- Importa a fonte **Roboto** do Google Fonts (por isso precisa de internet para carregar a fonte).
- Fonte de 12px, cor `#091747`.
- Ajusta o padding do `.block-container` (5rem nas laterais, quase zero em cima e embaixo).

O CSS é injetado com `st.markdown(..., unsafe_allow_html=True)`.
