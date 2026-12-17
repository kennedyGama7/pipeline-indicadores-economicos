# 🏦 Pipeline de Indicadores Econômicos (ETL + SQL + automação)

[![Testes](https://github.com/kennedyGama7/pipeline-indicadores-economicos/actions/workflows/testes.yml/badge.svg)](https://github.com/kennedyGama7/pipeline-indicadores-economicos/actions/workflows/testes.yml)
[![Atualizar indicadores](https://github.com/kennedyGama7/pipeline-indicadores-economicos/actions/workflows/pipeline.yml/badge.svg)](https://github.com/kennedyGama7/pipeline-indicadores-economicos/actions/workflows/pipeline.yml)

Pipeline de dados em Python que **coleta, trata, armazena e reporta** os principais indicadores da economia brasileira (**inflação, Selic e dólar**) direto da API pública do Banco Central. **Roda sozinho todo mês no GitHub Actions** e atualiza o relatório deste repositório.

📊 **[Ver o relatório atualizado](relatorio/README.md)**

![Gráfico](relatorio/grafico.png)

## 🔄 Como funciona

```mermaid
flowchart LR
    A[API do Banco Central<br/>IPCA, Selic, Dólar] -->|E: extrair.py| B[Dados crus JSON]
    B -->|T: transformar.py| C[Tabela limpa<br/>+ acumulado 12m<br/>+ juro real]
    C -->|L: carregar.py| D[(SQLite<br/>indicadores.db)]
    D --> E[relatorio.py<br/>gráfico + README]
    F[GitHub Actions<br/>todo dia 5] -.->|executa| A
```

| Etapa | Arquivo | O que faz |
|---|---|---|
| **Extrair** | `src/extrair.py` | Baixa 3 séries mensais da API SGS do Banco Central, com nova tentativa automática se a API falhar |
| **Transformar** | `src/transformar.py` | Converte texto em data e número, calcula a **inflação e a Selic acumuladas em 12 meses** (juros compostos) e o **juro real** |
| **Carregar** | `src/carregar.py` | Grava num banco **SQLite** com chave primária e *upsert*: rodar de novo não duplica, e valores revisados pelo Banco Central são atualizados |
| **Relatório** | `src/relatorio.py` | Gera o gráfico e o [relatório em Markdown](relatorio/README.md) |
| **Automação** | `.github/workflows/` | Testes a cada envio de código (CI) e atualização mensal agendada |

## 🗄️ SQL

O banco `dados/indicadores.db` pode ser consultado com SQL. Exemplos em [`sql/consultas.sql`](sql/consultas.sql): inflação por ano, os meses de maior inflação, meses de deflação, dólar médio e máximo por ano e Selic × IPCA lado a lado (JOIN).

## 🧰 Tecnologias

`Python` · `Requests` (API) · `Pandas` (tratamento) · `SQLite` / `SQL` · `Matplotlib` · `pytest` · `GitHub Actions` (CI e agendamento)

## ▶️ Como rodar

```bash
pip install -r requirements.txt
python pipeline.py
```

Gera `dados/indicadores.db`, `dados/indicadores_mensais.csv`, `relatorio/grafico.png` e `relatorio/README.md`.

## ✅ Testes

```bash
pytest
```

11 testes cobrem cada etapa: conversão dos dados, juros compostos, juro real, banco sem duplicatas e com valores revisados, novas tentativas quando a API cai, e um **teste de ponta a ponta** do pipeline com a API simulada (roda sem internet).

## 📚 Fonte dos dados

[Banco Central do Brasil, Sistema Gerenciador de Séries Temporais (SGS)](https://www3.bcb.gov.br/sgspub): séries 433 (IPCA), 4390 (Selic acumulada no mês) e 3698 (dólar PTAX venda, média mensal). Dados públicos.

---

Feito por **[João Kennedy Gama](https://www.linkedin.com/in/jo%C3%A3o-kennedy-gama/)**
