# Tableau / planilhas | Guia de implementação

Este guia descreve a montagem do painel Tableau; não há workbook .twb/.twbx
nativo validado. O dashboard HTML com os dados reais já está entregue na pasta
dashboard. Todas as tabelas de exemplo acompanham o repositório.

## Fontes de dados

No Tableau Desktop ou Tableau Public, adicione uma conexão Text File para cada
CSV **separadamente**. Use os arquivos de examples/ para a demonstração ou
results/2023/ para os resultados reais já validados. Após reexecução, utilize outputs/real/. Não faça JOIN direto entre marts
de granularidades diferentes (risco de multiplicação de linhas).

| Arquivo | Granularidade | Visualização sugerida |
|---|---|---|
| 01_rider_summary.csv | categoria | Tabela/KPIs: trips, avg_minutes, trip_share_pct |
| 02_monthly.csv | mês × categoria | Linha: mês, SUM(trips), cor rider_type |
| 03_weekday.csv | dia × categoria | Barras agrupadas por dia |
| 04_hourly.csv | hora × categoria | Linha por hora, cor rider_type |
| 05_bike_mix.csv | tipo de bicicleta × categoria | Barras empilhadas |
| 06_weekend.csv | categoria | Barras de weekend_share_pct |

Crie dimensões de categoria e tipo, ordene mês cronologicamente, weekday de
segunda (1) a domingo (7) e hora de 0 a 23. Formate percentual já escalado
em 0–100 como número com sufixo %, não como formato que multiplica por 100.

Para calcular duração ponderada no resumo:
`SUM([total_seconds]) / SUM([trips]) / 60`.
Caso o denominador seja zero, retorne NULL.

## Layout

1. Título e identificação visível do modo (SINTÉTICO ou DIVVY REAL).
2. Cartões de viagens válidas, duração média ponderada e participação casual.
3. Série mensal, dias da semana e horários.
4. Mix de bicicletas e comparação de fim de semana.
5. Rodapé com escopo temporal, fonte, limitações e link do relatório.

Use azul-petróleo #147C82 para assinantes e laranja #C4672C para casuais.
Filtros por categoria podem ser aplicados individualmente a cada fonte; valide
cada planilha antes de sincronizar filtros de fontes diferentes. Não apresente
um filtro global se ele não controlar todas as visões.

## Excel / Google Sheets

Abra os CSVs agregados com encoding UTF-8, separador vírgula e decimal ponto.
Use 01_rider_summary.csv como tabela de indicadores. Complete com tabelas
dinâmicas dos marts mensais, semanais e de bicicletas. A soma de trips de cada
mart deve corresponder ao total do resumo, considerando todos os segmentos.
Não some avg_minutes ou porcentagens entre grupos; para médias ponderadas,
use total_seconds e trips do resumo. Não publique viagens reais em formato
de dataset avulso. Veja a licença em https://divvybikes.com/data-license-agreement.
