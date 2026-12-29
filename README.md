# GridFlow: dados de geração distribuída da ANEEL

[Demonstração no navegador](https://nasc5.github.io/gridflow-aneel-data-platform/)

[![Testes](https://github.com/nasc5/gridflow-aneel-data-platform/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/nasc5/gridflow-aneel-data-platform/actions/workflows/tests.yml) [![Qualidade e segurança](https://github.com/nasc5/gridflow-aneel-data-platform/actions/workflows/quality.yml/badge.svg?branch=main)](https://github.com/nasc5/gridflow-aneel-data-platform/actions/workflows/quality.yml) [![CodeQL](https://github.com/nasc5/gridflow-aneel-data-platform/actions/workflows/codeql.yml/badge.svg?branch=main)](https://github.com/nasc5/gridflow-aneel-data-platform/actions/workflows/codeql.yml)

O GridFlow coleta e organiza dados públicos de micro e minigeração distribuída da ANEEL. O fluxo localiza o arquivo no catálogo CKAN, faz o download, normaliza os campos e verifica a estrutura antes de disponibilizar os dados para análise.

A aplicação também reúne indicadores por estado e município e mantém um histórico mensal agregado. O histórico registra quantidade de projetos e potência instalada, sem guardar identificadores individuais.

## Etapas do fluxo

1. Consulta o catálogo público da ANEEL e identifica o recurso disponível.
2. Faz o download, priorizando Parquet e utilizando ZIP ou CSV quando necessário.
3. Normaliza os campos e verifica o contrato dos dados.
4. Registra URL de origem, data da coleta, tamanho do arquivo e SHA-256.
5. Gera os indicadores e atualiza o histórico agregado por município e mês.
6. Executa o perfil empírico do SolarScope sobre os dados reais normalizados.

## Execução local

Requer Python 3.11 ou superior.

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
pip install -e .
pytest -q
```

Para preparar os dados e iniciar a API:

```bash
python projects/gridflow/scripts/fetch_aneel.py
python projects/gridflow/scripts/build_dataset.py
docker compose up --build
```

A API local fica disponível na porta 8012. O pipeline de coleta é executado separadamente. Consulte [a documentação do módulo](projects/gridflow/README.md) para conhecer os campos, os comandos e as rotinas de análise.

## Coleta automática

O workflow `.github/workflows/aneel-real-data.yml` executa a coleta semanalmente, às segundas-feiras, às 05h no horário de Brasília. Também pode ser iniciado manualmente pela aba Actions.

Os arquivos normalizados e os relatórios da execução são guardados como artefatos do GitHub Actions por 14 dias. O histórico persistente fica em `data/history/aneel_municipality_snapshots.csv`. Ele contém agregados por município e mês, quantidade de projetos, potência instalada, hash da fonte e horário da coleta. Não inclui identificadores de projetos nem dados pessoais.

A rotina utiliza os runners hospedados pelo GitHub. Não depende de AWS ou de credenciais de serviços pagos.

## Dados e interpretação

Os arquivos de exemplo usados nos testes são sintéticos e não devem ser tratados como observações oficiais da ANEEL. As coletas reais registram a origem e o checksum do arquivo.

O campo `AnmPeriodoReferencia` indica o mês do snapshot publicado. Não informa, necessariamente, a data em que cada sistema foi conectado. A potência instalada não equivale à energia efetivamente gerada, ao consumo ou ao faturamento.

O relatório da coleta real de dezembro de 2026 está em [docs/real-data-baseline-2026-12.md](docs/real-data-baseline-2026-12.md). O histórico agregado pode ser consultado em [data/history/aneel_municipality_snapshots.csv](data/history/aneel_municipality_snapshots.csv).

**Autora:** Teresa Nascimento
