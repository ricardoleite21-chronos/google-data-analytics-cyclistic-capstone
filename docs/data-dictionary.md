# Dicionário, regras e proveniência

Fonte real: [Divvy System Data](https://divvybikes.com/system-data), recorte
de viagens iniciadas em 2023. A Divvy disponibiliza viagens anonimizadas.
A execução real está evidenciada nos resultados de 2023; o modo demo usa apenas registros fictícios produzidos por seed 42.

## Fato rides

| Campo | Tipo | Regra |
|---|---|---|
| ride_id | texto | Identificador da viagem, único e obrigatório |
| rider_type | texto | member ou casual |
| bike_type | texto | classic_bike, electric_bike, docked_bike |
| started_at | texto ISO | Horário local, sem offset, início em 2023 |
| duration_seconds | real | Diferença entre fim e início, 60 a 86.400 s inclusive |
| month | texto | Ano e mês de início, YYYY-MM |
| weekday | inteiro | Segunda=1, domingo=7 |
| hour | inteiro | Hora local 0–23 |
| weekend | inteiro | 1 para sábado/domingo, 0 para outros dias |
| missing_station | inteiro | 1 se estação inicial ou final estiver ausente |

Não se mantém coordenadas nem nomes de estação no fato analítico. Campos
extras do CSV são ignorados. A ausência de estação não invalida perguntas
sobre volume, duração e período. Não se imputam estações.

## Controles

1. Campos requeridos presentes no cabeçalho (falha do arquivo inteiro caso ausentes).
2. Identificador presente.
3. Categoria de usuário e veículo pertencem ao domínio configurado.
4. Timestamps válidos, locais, sem offset.
5. Ano de início igual a 2023.
6. Duração entre 1 minuto e 24 horas (política analítica deste projeto,
   não uma regra oficial da Divvy).
7. Duplicatas pelo ride_id: mantém a primeira linha válida em ordem de arquivos
   janeiro→dezembro e ordem de leitura original.
8. Entradas = aceitas + rejeitadas; contagem do fato = aceitas.
9. Totais dos marts reconciliados com o fato.
10. Cada arquivo recebe SHA-256 e contagens no quality.json. O digest verifica
    integridade de uma cópia, não autenticidade independente da origem.

As rejeições recebem somente a primeira causa aplicável. O filtro de duração
pode afetar as médias; a análise é do conjunto aceito, não de todas as viagens
brutas. O horário de verão local pode criar ambiguidades/inversões porque não
há offset disponível. Os cálculos utilizam duração de relógio local; casos
fora da faixa são excluídos. Não se assume UTC.

## Indicadores

- **Viagens:** COUNT(*) dos registros aceitos.
- **Participação:** 100 × viagens da categoria / total de viagens aceitas.
- **Média (min):** AVG(duration_seconds) / 60. Não usar média simples de médias
  de grupos; ponderar pelas contagens.
- **Participação no fim de semana:** 100 × viagens de sábado/domingo /
  todas as viagens da mesma categoria.
- **Aproveitamento:** 100 × aceitas / entradas, inclusive duplicatas.
- **Cobertura:** meses observados, não garantia de integralidade da coleta.

As categorias representam viagens classificadas conforme o tipo de usuário,
não quantidade de usuários únicos, receita, aquisição individual ou conversão.
