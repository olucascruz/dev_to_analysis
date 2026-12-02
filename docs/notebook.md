# Análise exploratória (`bot_dev_to/analysis.ipynb`)

Notebook usado para explorar os dados antes de montar o painel. Ele lê `results\data.csv` com caminho relativo, então precisa ser aberto com `bot_dev_to/` como diretório de trabalho.

O kernel vem do grupo `dev` do uv (`ipykernel`). Selecione `.venv\Scripts\python.exe` como interpretador.

## Perguntas que o notebook se propõe a responder

- Quais tags aparecem com mais frequência?
- Qual o tempo mínimo típico de leitura?
- Quais palavras aparecem mais nos títulos?
- Quais tags têm mais reações?
- Quais tags têm mais comentários?

## Conteúdo

1. **Imports**: pandas, matplotlib e wordcloud.
2. **Carga e inspeção**: `head()` e `info()` do DataFrame.
3. **Funções**: `count_tag_occurrences` e `count_occurrences_with_threshold`, que depois foram copiadas para `visualization/src/utils.py`. A versão do notebook não ignora valores que não são string, então falha se algum artigo não tiver tags.
4. **Frequência de tags**:
   - lista de todas as tags com suas contagens;
   - gráfico de pizza agrupando em "other" as tags com menos de 4 ocorrências;
   - gráfico de barras com o mesmo limite, sem a primeira categoria (`labels[1:]`);
   - nuvem de palavras das tags.
5. **Tempo de leitura**: média, `describe()` e gráfico de barras da distribuição dos artigos com menos de 10 minutos.
6. **Correlação** entre as colunas numéricas (`corr(numeric_only=True)`).
7. **Títulos**: nuvem de palavras.
8. **Comentários**: `describe()`, os 10 artigos mais comentados e um gráfico das 5 tags mais comuns entre eles.
9. **Reações**: os 10 artigos mais reagidos e um gráfico das 5 tags mais comuns entre eles.

O notebook está salvo com as saídas da última execução, que refletem os dados raspados naquela época.
