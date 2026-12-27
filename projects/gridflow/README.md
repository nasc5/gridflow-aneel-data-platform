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
