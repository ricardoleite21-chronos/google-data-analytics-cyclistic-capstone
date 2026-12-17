# Cyclistic Bike-Share Analytics | Google Data Analytics

![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?style=flat-square&logo=python&logoColor=white)
![R](https://img.shields.io/badge/R-Tidyverse-276DC3?style=flat-square&logo=r&logoColor=white)
![SQL](https://img.shields.io/badge/SQL-SQLite%20%7C%20DuckDB-00618A?style=flat-square)
![Tableau](https://img.shields.io/badge/Tableau-Guia%20de%20BI-E97627?style=flat-square&logo=tableau&logoColor=white)
![CI](https://img.shields.io/badge/GitHub%20Actions-CI%20configurada-2088FF?style=flat-square&logo=githubactions&logoColor=white)
![Testes locais](https://img.shields.io/badge/Testes%20locais-15%20aprovados-2E7D32?style=flat-square)
![Dados reais](https://img.shields.io/badge/Divvy%202023-5.56M%20viagens-157B80?style=flat-square)
![Paridade](https://img.shields.io/badge/R%2FDuckDB-6%2F6%20marts%20validados-2E7D32?style=flat-square)
[![Certificação](https://img.shields.io/badge/Google%20Data%20Analytics-2024-4285F4?style=flat-square&logo=google&logoColor=white)](https://coursera.org/verify/professional-cert/FJMJA6FZ3Y8C)

Estudo de caso independente de análise de dados, do problema de negócio ao relatório
executivo, inspirado na formação **Google Data Analytics (PT)** concluída em 2024.
O caso investiga diferenças entre viagens de usuários casuais e assinantes em um
serviço de bicicletas compartilhadas, usando a estrutura da base pública Divvy.

> **Versão 2.0 — execução real validada.** Os 12 arquivos oficiais da Divvy
> (janeiro a dezembro de 2023) foram baixados e processados, com **5.719.877
> registros de entrada e 5.563.844 viagens válidas**. Os seis marts foram
> reconciliados, célula a célula, entre SQLite, DuckDB/Python e R/DuckDB.
> Os resultados reais e seu manifesto de proveniência estão em
> [results/2023/](results/2023/README.md). O modo sintético permanece separado
> em `examples/` para testes reproduzíveis.

## Certificação

| Informação | Detalhe |
|---|---|
| Titular | Ricardo Oliveira Junqueira Leite |
| Formação | Google Data Analytics (PT) — Certificado Profissional |
| Instituição emissora | Google, via Coursera |
| Conclusão | 17/02/2024 |
| Cursos | 8 |
| Credencial | [FJMJA6FZ3Y8C](https://coursera.org/verify/professional-cert/FJMJA6FZ3Y8C) |
| Evidência | [Certificado fornecido pelo titular](docs/certificates/google-data-analytics-2024.webp) |

Este repositório é um projeto retrospectivo de portfólio, não uma submissão
original do curso nem um produto oficial do Google ou da Divvy.

## Problema de negócio

**Como as viagens realizadas por usuários casuais diferem das realizadas por
assinantes anuais, e quais hipóteses podem orientar estratégias de aquisição de
assinantes?**

Stakeholders: equipe de marketing, gestão do produto de mobilidade e liderança
de analytics. O universo analisado é de viagens, não de pessoas únicas.

| Pergunta | Métrica | Artefato |
|---|---|---|
| Qual categoria concentra mais viagens? | Volume e participação | [Resumo](results/2023/01_rider_summary.csv) |
| A duração difere entre categorias? | Média em minutos | [Resumo](results/2023/01_rider_summary.csv) |
| Como varia o volume mensal? | Viagens por mês e categoria | [Série mensal](results/2023/02_monthly.csv) |
| Quando ocorre o uso? | Viagens por dia e hora | [Dias](results/2023/03_weekday.csv) · [Horas](results/2023/04_hourly.csv) |
| Quais bicicletas predominam? | Volume por tipo e categoria | [Mix](results/2023/05_bike_mix.csv) |

## Dashboard e entregas

![Viagens reais por mês — Divvy 2023](dashboard/monthly.png)

| Indicador | Usuários casuais | Assinantes |
|---|---:|---:|
| Viagens válidas | 2.000.487 | 3.563.357 |
| Participação no total | 35,96% | 64,04% |
| Duração média | 21,23 min | 12,37 min |
| Participação das viagens no fim de semana | 36,22% | 24,07% |

A duração média das viagens casuais foi aproximadamente 72% superior à
dos assinantes. A parcela de viagens aos fins de semana na categoria casual
foi 12,15 pontos percentuais maior. São associações descritivas; não indicam
quantidade de clientes únicos, motivação ou taxa de conversão.

[Gráfico gerado nativamente em R/ggplot2](results/2023/r/monthly_r.png) ·
[Validação R/DuckDB](results/2023/r/validation.json) ·
[Validação Python/DuckDB](results/2023/duckdb/validation.json).

Veja [relatório HTML local](dashboard/index.html) (abra após baixar o repositório),
[relatório executivo](docs/executive-report.md), [dicionário de dados](docs/data-dictionary.md),
[guia Tableau](tableau/README.md) e [avaliação de qualidade](docs/quality-assessment.md).

Os CSVs agregados em `results/2023/` contêm os resultados reais e podem ser abertos no Excel, Google Sheets ou Tableau. Os CSVs de `examples/` são exclusivamente sintéticos. O HTML é estático e funciona offline.

## Metodologia Google: Ask → Prepare → Process → Analyze → Share → Act

| Etapa | Aplicação |
|---|---|
| Ask | Hipótese, stakeholders e perguntas analíticas |
| Prepare | Fonte, licença, escopo temporal e manifesto SHA-256 |
| Process | Validação de esquema, duração, categoria, duplicidade e reconciliação |
| Analyze | Seis consultas SQL, análise em R e comparação de engines |
| Share | Dashboard HTML, gráficos, tabelas e relatório executivo |
| Act | Recomendações condicionais e plano de avaliação de campanhas |

A [matriz de competências](docs/course-alignment.md) relaciona também cada um
dos oito cursos da certificação histórica.

## Arquitetura

```mermaid
flowchart TD
    D[Divvy 2023: descarga local] --> E[Python: ingestão e controle de qualidade]
    S[Gerador sintético] --> E
    E --> F[(SQLite: viagens validadas)]
    F --> Q[Seis marts SQL e CSVs]
    F --> C[CSV local de viagens limpas]
    C --> R[R: DuckDB, tidyverse e ggplot2]
    R --> P[Paridade dos marts]
    Q --> H[Dashboard HTML e gráficos]
    Q --> T[Tableau e planilhas]
    H --> A[Relatório e plano de ação]
    P --> A
    T --> A
```

## Executar localmente

Pré-requisitos: Python 3.11+, R (opcional para o estágio analítico R/DuckDB),
conexão à internet apenas para dependências e dados reais.

```bash
python -m venv .venv
# Linux/macOS: source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt

# Demo reproduzível, sem dados externos
python -m src.pipeline --mode demo
python -m src.report --source outputs/demo --out outputs/demo/dashboard

# Testes automatizados
python -m unittest discover -s tests -v
python -m src.validate_duckdb
```

Abra `outputs/demo/dashboard/index.html` no navegador.

Para reproduzir as dependências usadas na validação, consulte [versões do ambiente](docs/runtime.txt). As versões diretas utilizadas estão registradas em [requirements-validated.txt](requirements-validated.txt) e no [ambiente R via Conda](environment.yml). Python e R foram validados em ambientes separados. Para R via Conda: `conda env create -f environment.yml` e `conda run -n cyclistic-r Rscript r/analyze.R outputs/real`.

### Análise em R e DuckDB

```bash
Rscript r/install.R
Rscript r/analyze.R outputs/demo
```

A etapa em R carrega o dataset limpo em DuckDB, executa os mesmos seis marts,
compara resultados com SQLite e cria visualização em ggplot2. Os resultados
ficam em `outputs/demo/r/`. Esse estágio foi executado com sucesso em R 4.6.2 tanto no modo sintético quanto no lote real integral. A evidência da execução real está em `results/2023/r/`. O GitHub Actions inclui essa execução.

### Dados reais: Divvy, janeiro a dezembro de 2023

Leia a [licença dos dados](https://divvybikes.com/data-license-agreement) antes
da aquisição. Execute:

```bash
python -m src.download
python -m src.pipeline --mode real
python -m src.report --source outputs/real --out outputs/real/dashboard
python -m src.validate_duckdb --source outputs/real --out outputs/real/duckdb
Rscript r/analyze.R outputs/real
```

Os doze arquivos ZIP são baixados para `data/raw/` e processados por streaming
em SQLite. Reserve espaço para os arquivos comprimidos, a base SQLite, o CSV
limpo e, se utilizado, o banco DuckDB. Dependendo da máquina, a execução completa
pode demorar. Dados brutos e arquivos gerados localmente em outputs/ ficam fora do Git. Os relatórios agregados de referência já validados estão versionados em results/2023/.

## Estrutura do repositório

```text
.
├── .github/workflows/ci.yml     # CI Python + R
├── dashboard/                   # Dashboard e gráficos de dados reais
├── data/README.md               # Origem e licença
├── docs/                        # Certificado, metodologia, QA e relatório
├── examples/                    # Marts agregados sintéticos + qualidade
├── r/                           # Análise nativa em R/DuckDB
├── results/2023/                # Marts reais, manifesto, R e validações
├── sql/                         # 6 consultas compartilhadas
├── src/                         # Download, geração, ETL e relatório
├── tableau/README.md             # Construção do painel no Tableau
├── tests/                       # Testes unitários e de integração
├── requirements.txt
└── README.md
```

## Qualidade e limitações

- Testes locais: **15/15 aprovados**.
- Dados reais oficiais: 5.719.877 entradas, 5.563.844 aceitas e 156.033 rejeitadas (limites de duração).
- Exemplo sintético: 3.604 entradas, 3.600 aceitas, 4 rejeições.
- Seis agregações reconciliadas com o total de viagens válidas e comparadas em três execuções SQL.
- Os 12 meses e os hashes SHA-256 das fontes foram registrados.
- Nenhuma taxa de conversão ou identificação de usuários únicos é estimada.
- A duração usa horário local sem fuso explícito; transições de horário de
  verão podem produzir diferenças, conforme descrito no dicionário.
- Python/SQLite, DuckDB/Python e R/DuckDB foram executados localmente com os dados reais.
- CI hospedado: workflow configurado, incluindo reexecução real por acionamento manual; não executado no GitHub neste ambiente.
- Tableau nativo: guia entregue; montagem/validação no Desktop ou Public não realizada. O painel HTML e os gráficos reais estão entregues.

## Fontes

- [Divvy System Data](https://divvybikes.com/system-data)
- [Divvy Data License Agreement](https://divvybikes.com/data-license-agreement)
- [Divvy Trip Data — armazenamento oficial](https://divvy-tripdata.s3.amazonaws.com/index.html)
- [Google Data Analytics Capstone — Coursera](https://www.coursera.org/learn/google-data-analytics-capstone)
- [Certificação profissional Google — Coursera](https://www.coursera.org/professional-certificates/google-data-analytics)

A fonte pública é usada conforme os termos específicos de dados, separados da
licença do código. Nenhum pacote de dados reais brutos acompanha este projeto.

---

**Ricardo Oliveira Junqueira Leite** · Portfólio de Ciência de Dados, BI e Analytics
