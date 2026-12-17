# Relatório executivo | Cyclistic Bike-Share Analytics

**Objetivo:** comparar viagens casuais e de assinantes, para identificar
hipóteses de ações de marketing. O resultado é descritivo, não causal.

**Escopo:** 12 arquivos mensais oficiais da Divvy (jan–dez/2023), com dados
anonimizados. Execução de 17/12/2026. Os resultados correspondem aos registros
aceitos pelo conjunto explícito de regras de qualidade do projeto.

## Indicadores consolidados

| Indicador | Casual | Assinante |
|---|---:|---:|
| Viagens | 2.000.487 | 3.563.357 |
| Participação | 35,96% | 64,04% |
| Duração média | 21,23 min | 12,37 min |
| Participação das viagens em fins de semana | 36,22% | 24,07% |

**Total:** 5.563.844 viagens válidas, duração média ponderada de 15,56 minutos,
a partir de 5.719.877 registros, com aproveitamento de 97,27%.

Fonte: [Resumo](../results/2023/01_rider_summary.csv) e
[Fim de semana](../results/2023/06_weekend.csv).

## Principais descobertas

1. **Duração:** viagens casuais duram, em média, cerca de 72% mais que as de
   assinantes. Diferença observada, não evidência de motivação recreativa.
2. **Fim de semana:** 36,22% das viagens casuais ocorreram em sábados/domingos,
   versus 24,07% das viagens de assinantes: diferença de 12,15 p.p.
3. **Sazonalidade:** o maior volume casual ocorreu em julho (321.647 viagens).
   O maior volume dos assinantes ocorreu em agosto (449.397 viagens).
4. **Horário:** ambas as categorias têm pico às 17h no total anual, com
   193.620 viagens casuais e 377.793 de assinantes. A hora de pico comum,
   isoladamente, não demonstra o motivo da viagem.

![Sazonalidade](../dashboard/monthly.png)

Fontes complementares: [Série mensal](../results/2023/02_monthly.csv),
[dias](../results/2023/03_weekday.csv) e [horários](../results/2023/04_hourly.csv).

## Plano de ação e avaliação

| Hipótese a investigar | Ação candidata | Critério |
|---|---|---|
| Fins de semana concentram maior parcela das viagens casuais | Testar comunicação de assinatura em janelas de maior participação casual | Conversão incremental, custo por aquisição |
| A sazonalidade eleva volume casual no verão | Planejar piloto em período de demanda alta, com grupo controle | Efeito incremental por período |
| Viagens casuais têm maior duração média | Testar mensagens sobre condições de uso e valor da assinatura, após verificar regras tarifárias | Conversão e satisfação |
| Dados de viagens não revelam aquisição individual | Solicitar indicadores agregados de campanhas de marketing e consentimento adequado | Cobertura, atribuição, qualidade |

Definir previamente população elegível, janela, alvo e critérios de avaliação.
A conversão e o custo por aquisição não são mensuráveis com o dataset isolado.

## Qualidade e limites

156.033 registros foram rejeitados pelo critério analítico de duração de 60
a 86.400 segundos. Entre as viagens aceitas, 1.319.433 têm estação inicial ou
final ausente; foram mantidas para as comparações de volume, tempo e período.
A análise utiliza horários locais sem offset, não identifica pessoas únicas
e não permite deduzir causalidade, receita ou comportamento individual.

[Controles e manifesto do lote](../results/2023/quality.json) ·
[Dashboard HTML](../dashboard/index.html) ·
[Validação R/DuckDB](../results/2023/r/validation.json)
