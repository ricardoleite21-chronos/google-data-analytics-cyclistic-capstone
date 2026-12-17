# Avaliação de qualidade e trilha de validação — versão 2.0

Data de execução: 17/12/2026.

| Critério | Resultado | Evidência |
|---|---|---|
| Aquisição Divvy 2023 | Aprovado | 12 arquivos oficiais, SHA-256 no manifesto |
| Processamento integral real | Aprovado | 5.719.877 entradas; 5.563.844 aceitas |
| Cobertura | Aprovado | 12 meses observados no fato |
| Controle de duração, esquema e categorias | Aprovado | 156.033 rejeições de duração |
| Deduplicação | Aprovado | 5.563.844 IDs distintos no fato; testes de duplicata |
| SQL SQLite | Aprovado | seis marts reconciliados |
| DuckDB independente (Python) | Aprovado | seis marts conferidos célula a célula |
| R/DuckDB nativo | Aprovado | seis marts conferidos em R, gráfico ggplot2 |
| Dashboard HTML/PNG | Gerado e verificado | dashboard/ com resultados reais |
| Suite automatizada | 15/15 aprovados | docs/test-results.txt |
| Modo sintético | Aprovado | 3.604 entradas; 3.600 aceitas; 4 rejeições |
| Certificado | Incluído | imagem fornecida pelo titular |
| GitHub Actions | Configurado | reexecução sintética e opção real manual; hospedagem ainda não testada |
| Tableau nativo | Guia entregue | montagem/validação em Desktop/Public não executada |

## Evidência de reconciliação real

- 5.719.877 = 5.563.844 + 156.033.
- 2.000.487 viagens casuais + 3.563.357 de assinantes = 5.563.844.
- 5.563.844 IDs distintos, sem duplicatas no fato analítico.
- 1.319.433 viagens válidas com estação inicial ou final ausente.
- Seis agregações: igualdade dos campos e linhas entre SQLite, DuckDB/Python e R/DuckDB.
- A execução R/DuckDB inclui ggplot2, tidyverse e conferência numérica com a referência SQLite.
- Origem e integridade: [manifesto](../results/2023/source-manifest.json), [qualidade](../results/2023/quality.json).
- Validações executadas: [DuckDB/Python](../results/2023/duckdb/validation.json) e [R/DuckDB](../results/2023/r/validation.json).

A qualidade aqui comprovada refere-se aos testes e regras implementados neste
projeto; não é certificação externa nem garantia de completude absoluta da fonte.
As decisões de negócio estão condicionadas ao escopo e às limitações do estudo.

Os exemplos sintéticos da versão anterior permanecem separados para execução
rápida e CI; não estão misturados com os resultados reais.
