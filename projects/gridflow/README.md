# GridFlow: módulo de coleta e análise

Este módulo reúne as rotinas de descoberta, download, normalização e validação dos dados de micro e minigeração distribuída da ANEEL. Também mantém snapshots mensais e disponibiliza indicadores agregados por meio de uma API local com SQLite.

## Execução

```bash
python projects/gridflow/scripts/fetch_aneel.py
python projects/gridflow/scripts/build_dataset.py
uvicorn projects.gridflow.app.main:app --reload --port 8012
```

A API possui os endpoints `GET /health`, `GET /summary` e `GET /municipalities?state=PB`.

## Interpretação dos dados

O campo `AnmPeriodoReferencia` identifica o mês de referência do snapshot publicado. Não representa necessariamente a data original de conexão. A chave empreendimento e mês é preservada no histórico, enquanto a API resume o snapshot mais recente.

A base principal não contém informações suficientes para estimar consumo ou faturamento. Potência instalada não deve ser interpretada como geração efetiva.

## Análise espacial

O módulo `projects/gridflow/app/spatial_analysis.py` contém funções para calcular Moran global com teste de permutação, Moran local (LISA exploratório), quadrantes espaciais e medidas de concentração territorial, incluindo o HHI.

As coordenadas devem vir de uma fonte geográfica documentada e ser associadas pelo código oficial do município sempre que possível. Para cálculos de distância, utilize um sistema de referência projetado adequado à região. Os resultados dependem da matriz de vizinhança e do número de vizinhos escolhidos.

Essas análises descrevem padrões espaciais e não demonstram causalidade. Consulte `docs/SPATIAL_ANALYSIS_PROTOCOL.md` antes de interpretar os indicadores. Não há resultados empíricos alegados para essas rotinas sem uma execução documentada em dados apropriados.

## Econometria em painel

O módulo `projects/gridflow/app/panel_econometrics.py` estima regressões com efeitos fixos de município e período e erros-padrão clusterizados por município. Os resultados devem ser interpretados como associações condicionais. O procedimento não transforma, por si só, uma análise observacional em uma estratégia causal.

As hipóteses, os cuidados com poucos clusters e os requisitos de preparação estão em `docs/PANEL_ECONOMETRICS_PROTOCOL.md`.

## Proveniência

O módulo `projects/gridflow/app/experiment_provenance.py` calcula o SHA-256 do arquivo de entrada e gera manifestos de benchmark validados pelo contrato v1.0. Os critérios de avaliação estão em [EMPIRICAL_VALIDATION_RUNBOOK.md](../../docs/EMPIRICAL_VALIDATION_RUNBOOK.md).
