# GridFlow — pipeline ANEEL

Pipeline para descoberta de recursos no catálogo CKAN da ANEEL, download, normalização, validação, preservação de snapshots mensais e serving local em SQLite.

## Execução
```bash
python projects/gridflow/scripts/fetch_aneel.py
python projects/gridflow/scripts/build_dataset.py
uvicorn projects.gridflow.app.main:app --reload --port 8012
```
API: `GET /health`, `GET /summary`, `GET /municipalities?state=PB`.

## Interpretação dos dados
`AnmPeriodoReferencia` identifica o mês de referência do snapshot, não a data original de conexão. A chave empreendimento+mês é preservada para histórico. A API agrega o snapshot mais recente. O pipeline não estima consumo nem faturamento, pois essas variáveis não estão no conjunto principal.


## Módulo de análise espacial

O módulo projects/gridflow/app/spatial_analysis.py implementa:
- Moran global com teste de permutação.
- Moran local (LISA exploratório), quadrantes espaciais e ajuste de Benjamini-Hochberg.
- Índice Herfindahl-Hirschman (HHI) e versão normalizada para concentração territorial.

As coordenadas municipais devem vir de uma fonte geográfica documentada e ser
associadas preferencialmente por código oficial do município. Não são inferidas
pelo nome. Para longitude/latitude, reprojete para um CRS métrico apropriado
antes de calcular vizinhanças euclidianas. Faça análise de sensibilidade ao
número de vizinhos e à definição da matriz espacial.

Exemplo:

```python
from projects.gridflow.app.spatial_analysis import morans_i, local_morans_i

global_result = morans_i(capacity_by_municipality, projected_coordinates)
local_result = local_morans_i(
    capacity_by_municipality, projected_coordinates, municipality_codes
)
```

Os resultados são exploratórios e não demonstram causalidade. Consulte
docs/SPATIAL_ANALYSIS_PROTOCOL.md. Capacidade instalada não equivale a geração,
consumo ou acesso domiciliar; o mês de referência é o snapshot publicado, não
a data original de conexão. Não há resultados empíricos alegados nesta etapa.


## Econometria de dados em painel

O módulo `projects/gridflow/app/panel_econometrics.py` estima regressões com efeitos fixos de município e período e erros-padrão clusterizados por município. É uma ferramenta exploratória de associação, não uma estratégia causal automática. Consulte `docs/PANEL_ECONOMETRICS_PROTOCOL.md` para hipóteses, limitações com poucos clusters e requisitos de preparação da base.

## Proveniência e validação empírica

Use `projects/gridflow/app/experiment_provenance.py` para gerar SHA-256 do arquivo de entrada e salvar manifestos de benchmark validados pelo contrato v1.0. O protocolo específico de dados, métricas, cortes de validação e limitações está em [EMPIRICAL_VALIDATION_RUNBOOK.md](../../docs/EMPIRICAL_VALIDATION_RUNBOOK.md). As regras de interoperabilidade entre os quatro projetos estão em [CROSS_PROJECT_BENCHMARK_INTEROPERABILITY.md](../../docs/CROSS_PROJECT_BENCHMARK_INTEROPERABILITY.md).
