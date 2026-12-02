# Painel Streamlit (`visualization/src/`)

## Como executar

```powershell
cd visualization\src
uv run streamlit run streamlit.py
```

O comando precisa ser executado **de dentro de `visualization/src/`**, porque o `style.css` é aberto com caminho relativo. Antes disso, o bot já precisa ter gerado `bot_dev_to/results/data.csv`.

## `streamlit.py`

### Carregamento

- `load_data()` (com `@st.cache_data`) lê o CSV pelo caminho de `utils.get_data_path()`. Se o arquivo não existir, imprime o erro **no terminal** e retorna `None`. Nesse caso a página fica só com o texto "Loading data...".
- Se o `style.css` não for encontrado, a página mostra "without css file" e **para de renderizar**.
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

Os rankings localizam a contagem de cada artigo filtrando o DataFrame pelo título. Se dois artigos tiverem o mesmo título, aparece a contagem do primeiro.

## `utils.py`

| Função | O que faz |
|---|---|
| `count_tag_occurrences(tags)` | Recebe uma série de strings `"a, b, c"` e devolve um `dict` tag → contagem. Ignora valores que não são string. |
| `count_occurrences_with_threshold(word_counts, threshold)` | Agrupa em `"other"` as tags com contagem abaixo do limite. **Não é usada pelo painel**; veio do notebook. |
| `get_articles_most_reacted(data, n=5)` | Os `n` artigos com mais reações. |
| `get_data_path()` | Caminho absoluto de `../../bot_dev_to/results/data.csv`, calculado a partir de `__file__`. |
| `plot_bar_chart(st, labels, sizes, title, xlabel, ylabel)` | Gráfico de barras em matplotlib (azul-claro, rótulos inclinados 45° e valor sobre cada barra), exibido com `st.pyplot`. |
| `plot_wordcloud(st, words)` | Nuvem de palavras 800×400 com fundo branco, exibida com `st.pyplot`. |
| `add_blank_spaces(st, num_spaces=4)` | Insere `num_spaces` espaçadores (`st.markdown('##')`) para alinhar as colunas. |

## `style.css`

- Importa a fonte **Roboto** do Google Fonts (por isso precisa de internet para carregar a fonte).
- Fonte de 12px, cor `#091747`.
- Ajusta o padding do `.block-container` (5rem nas laterais, quase zero em cima e embaixo).

O CSS é injetado com `st.markdown(..., unsafe_allow_html=True)`.
