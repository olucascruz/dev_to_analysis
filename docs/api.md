# Coleta pela API (`api_dev_to/`)

O bot pega os 150 artigos mais reagidos da semana (o top). Esta coleta pega **todos os posts publicados** no período, pela API pública do dev.to (Forem). Ela serve de base de comparação: dá para saber se algo é comum no top porque é comum em todo o dev.to ou porque se destaca.

As duas fontes ficam separadas. A API grava só em `api_dev_to/data/` e nunca mexe em `data/`, que é do bot. Quando uma análise compara as duas, o cruzamento é feito em memória, pelo `id` do artigo, que é o mesmo nas duas fontes.

## Como executar

```powershell
uv run python api_dev_to\collect.py            # últimos 7 dias
uv run python api_dev_to\collect.py --days 3
```

Não precisa de login nem de chave, e não usa nenhuma dependência além da biblioteca padrão do Python.

## Como funciona

- Pagina `GET https://dev.to/api/articles/latest?per_page=1000&page=N`, do post mais novo para o mais antigo, com 1 s de pausa entre as páginas. Para quando chega a posts mais antigos que `--days`.
- Em caso de HTTP 429 ou 5xx, tenta de novo até 3 vezes, esperando um pouco mais a cada vez.
- **Limite sem chave:** a API só pagina até uns 30 mil posts. Depois disso responde **HTTP 401**. Com o volume atual (cerca de 6 mil posts por dia), isso dá **uns 5 dias**, não 7. Ao receber o 401, a coleta para e grava o que já veio. O `meta.json` registra que o período ficou incompleto.
- Posts novos publicados durante a coleta empurram as páginas, e o mesmo post pode aparecer duas vezes. Os repetidos são descartados pelo `id`.

## Arquivos gerados

`api_dev_to/data/<data>/articles.csv.gz`: um post por linha, em CSV compactado com gzip para ocupar menos espaço no repositório. Sem compactar, a coleta de 02/12/2026 tem 8 MB. O pandas lê direto com `pd.read_csv`. Para abrir no Excel, descompacte antes com o 7-Zip ou outro programa. Os nomes das colunas são os mesmos do bot quando o significado é o mesmo.

| Coluna | Significado |
|---|---|
| `id` | Id do artigo no dev.to (o mesmo do bot) |
| `title`, `url` | Título e link |
| `published_at` | Data e hora de publicação (UTC) |
| `language` | Idioma detectado pelo dev.to (`en`, `pt`...). Pode vir vazio. |
| `number_reactions`, `number_comments` | Reações e comentários no momento da coleta |
| `minutes_to_read` | Tempo de leitura estimado |
| `tags` | Tags separadas por espaço; vazio se o post não tem tags |
| `author_username`, `author_name` | Autor |
| `organization_slug`, `organization_name` | Organização; vazio se o post foi publicado sem organização |

`api_dev_to/data/<data>/meta.json`:

| Campo | Significado |
|---|---|
| `collected_at` | Quando a coleta rodou (horário local) |
| `requested_since` | Início do período pedido (`--days`) |
| `covered_since` | Publicação do post mais antigo coletado: o início real dos dados |
| `complete` | `false` se a API parou antes de chegar a `requested_since` |
| `stopped_by` | Por que parou, quando incompleto (ex.: `HTTP 401 na página 32`) |
| `requests` | Quantas requisições a coleta fez |
| `count` | Quantos posts foram gravados |

## No painel

A aba **Top × todos os posts** do painel faz essa comparação. Veja o item 11 em [visualizacao.md](visualizacao.md).

## Cuidados ao comparar com o top

- **Período:** o top cobre 7 dias, e a API cobre só uns 5. Compare o top só com os posts dentro do período coberto (`covered_since`). Na coleta de 02/12/2026, 102 dos 150 artigos do top estavam nesse período.
- **Idade do post:** um post publicado há poucas horas ainda não teve tempo de juntar reações. Para comparar engajamento, prefira posts com pelo menos 1 ou 2 dias.
- **Momento da coleta:** reações e comentários são os do momento da coleta. Rode a API perto do horário do bot para os números baterem.
