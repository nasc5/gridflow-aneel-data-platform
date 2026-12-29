# Real ANEEL MMGD baseline — December 2026

**Execution:** GitHub Actions run [#52576559754](https://github.com/nasc5/gridflow-aneel-data-platform/actions/runs/52574396235)  
**Collection timestamp:** 2026-12-29 17:38:00 UTC  
**Reference month in source:** 2026-12  
**Source:** [ANEEL — Relação de empreendimentos de Mini e Micro Geração Distribuída](https://dadosabertos.aneel.gov.br/dataset/relacao-de-empreendimentos-de-geracao-distribuida)  
**Resource:** `empreendimento-geracao-distribuida.parquet`  
**SHA-256:** `6b5a0607ef3409f80de18d1b80954f2a80c1632313453b95353091226d197ed9`

## Data-quality result

| Indicator | Result |
|---|---:|
| Input records | 4,934,250 |
| Normalized records | 4,934,250 |
| Records dropped | 0 |
| Duplicate project-month records | 0 |
| Missing required columns | 0 |
| Unique projects in the reference snapshot | 4,934,250 |
| States | 27 |
| Municipalities | 5,567 |

The source file downloaded by the workflow was 112,522,815 bytes. The SHA-256 fingerprint above is stored in the collection manifest.

## National cross-sectional profile

The latest available snapshot contains **57,098,060.39 kW (57.10 GW)** of installed capacity.

| Statistic | Installed capacity |
|---|---:|
| Mean per project | 11.57 kW |
| Median per project | 6.00 kW |
| 25th percentile | 4.00 kW |
| 75th percentile | 8.50 kW |
| Maximum per project | 5,000 kW |

## States with the largest installed capacity

| State | Projects | Capacity (GW) | Share |
|---|---:|---:|---:|
| SP | 803,637 | 7.549 | 13.22% |
| PR | 362,982 | 7.085 | 12.41% |
| MG | 504,613 | 6.677 | 11.69% |
| RS | 441,736 | 4.045 | 7.08% |
| BA | 365,632 | 3.421 | 5.99% |
| MT | 254,340 | 3.337 | 5.84% |
| GO | 219,375 | 2.949 | 5.16% |
| SC | 217,335 | 2.665 | 4.67% |
| RJ | 213,220 | 2.186 | 3.83% |
| MS | 186,002 | 1.993 | 3.49% |

The five largest states account for approximately **50.40%** of the national installed capacity in this snapshot.

## Municipalities with the largest installed capacity

| Municipality | State | Projects | Capacity (MW) | National share |
|---|---|---:|---:|---:|
| Brasília | DF | 36,350 | 594.4 | 1.04% |
| Cuiabá | MT | 47,633 | 529.8 | 0.93% |
| Campo Grande | MS | 52,251 | 452.8 | 0.79% |
| Rio de Janeiro | RJ | 43,929 | 429.1 | 0.75% |
| Teresina | PI | 40,635 | 427.1 | 0.75% |
| Goiânia | GO | 38,989 | 423.9 | 0.74% |
| Foz do Iguaçu | PR | 24,896 | 404.4 | 0.71% |
| Manaus | AM | 23,762 | 370.7 | 0.65% |
| Fortaleza | CE | 34,630 | 336.5 | 0.59% |
| Maringá | PR | 19,472 | 327.7 | 0.57% |

The ten municipalities above represent approximately **7.52%** of national installed capacity.

## Geographic concentration

The HHI values below use each state's or municipality's share of installed capacity, on a 0–1 scale.

| Geographic level | HHI | Normalized HHI |
|---|---:|---:|
| State | 0.07184 | 0.03614 |
| Municipality | 0.00143 | 0.00125 |

These indices describe the distribution of installed capacity in the December 2026 snapshot. They do not establish causal effects or explain the drivers of adoption.

## Temporal modelling limitation

The source currently provides **one distinct reference month (2026-12)** in the downloaded resource. The reference month is the source snapshot month; it must not be interpreted as the original connection date.

For this reason, SolarScope ran the real-data cross-sectional profile but correctly skipped predictive backtesting. Its configured evaluation requires at least 39 distinct monthly snapshots (24 months for initial training, a 12-month target horizon and 3 test months). A forecast or predictive-performance claim would not be defensible from this single snapshot.

## Reproducibility

The workflow artifact contains:
- the normalized real dataset;
- the ANEEL retrieval manifest and SHA-256;
- the GridFlow data-quality report;
- SolarScope's state and municipality summaries;
- the empirical profile and explicit temporal-backtest eligibility result.

The artifact is retained by GitHub Actions for 14 days. The large raw dataset is intentionally not committed to Git.


## Persistent historical archive

The successful workflow also committed a compact, privacy-safe monthly archive
at `data/history/aneel_municipality_snapshots.csv`. Its first snapshot contains
5,567 municipality-month rows for 2026-12. It stores project counts, installed
capacity, source SHA-256 and retrieval timestamp; it does **not** store project
IDs, names or personal identifiers. Repeated weekly downloads of an unchanged
source file refresh neither the archive nor its commit history.

As new ANEEL reference months become available, the workflow appends or
refreshes that month's municipality aggregates. SolarScope reads this archive
for future temporal validation. The current archive has one distinct month,
so forecasting remains correctly disabled until the 39-month evaluation
history is available.
