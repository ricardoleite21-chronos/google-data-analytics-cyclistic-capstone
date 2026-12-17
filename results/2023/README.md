# Resultados analíticos reais — Divvy 2023

Artefatos produzidos por execução local com os doze arquivos mensais originais,
adquiridos da fonte oficial Divvy. Os CSVs são **agregações analíticas**, não
reproduções dos registros individuais. Estes arquivos acompanham o estudo
educacional não comercial; não redistribuímos os dados de origem.

| Arquivo | Finalidade |
|---|---|
| 01 a 06 .csv | Seis marts de análise, executados em SQLite |
| quality.json | Controle de entrada, aceitação, rejeição, cobertura e SHA-256 |
| source-manifest.json | Manifesto dos 12 arquivos baixados, URLs e SHA-256 |
| r/ | Marts executados nativamente em R/DuckDB, gráfico ggplot2 e validação |
| duckdb/ | Validação independente via API Python do DuckDB |

O destino padrão dos bancos e CSVs por viagem é `outputs/real/` (ignorado
pelo Git). A aquisição e a reconstrução são descritas no README principal.

Fonte: https://divvybikes.com/system-data

Licença de dados: https://divvybikes.com/data-license-agreement
