"""Gera o gráfico e o relatório em Markdown com os números mais recentes."""
from datetime import datetime

import matplotlib

matplotlib.use("Agg")  # gera imagem sem abrir janela (funciona também no GitHub Actions)
import matplotlib.pyplot as plt
import pandas as pd


def _pct(valor: float) -> str:
    return f"{valor:.2f}%".replace(".", ",")


def gerar_grafico(ind: pd.DataFrame, caminho: str) -> None:
    dados = ind.dropna(subset=["ipca_12m", "selic_12m"])
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(11, 7), sharex=True,
                                   gridspec_kw={"height_ratios": [2, 1]})
    ax1.plot(dados.index, dados["selic_12m"], label="Selic (12 meses)", color="#2563eb", linewidth=2.2)
    ax1.plot(dados.index, dados["ipca_12m"], label="IPCA (12 meses)", color="#dc2626", linewidth=2.2)
    ax1.fill_between(dados.index, dados["ipca_12m"], dados["selic_12m"],
                     where=dados["selic_12m"] >= dados["ipca_12m"], color="#2563eb", alpha=0.08)
    ax1.set_title("Juros x inflação no Brasil (acumulado em 12 meses)", fontweight="bold")
    ax1.set_ylabel("% em 12 meses")
    ax1.legend(frameon=False)
    ax2.plot(dados.index, dados["dolar"], color="#16a34a", linewidth=2)
    ax2.set_title("Dólar (média mensal, R$)", fontweight="bold")
    for ax in (ax1, ax2):
        ax.spines[["top", "right"]].set_visible(False)
        ax.grid(axis="y", alpha=0.3)
    plt.tight_layout()
    plt.savefig(caminho, dpi=110)
    plt.close(fig)


def _reais(valor: float) -> str:
    return f"R$ {valor:.2f}".replace(".", ",")


def gerar_markdown(ind: pd.DataFrame, caminho: str, nome_grafico: str = "grafico.png") -> None:
    completos = ind.dropna(subset=["ipca_12m", "selic_12m"])
    ultimo, mes = completos.iloc[-1], completos.index[-1]
    dolar = ind["dolar"].dropna()
    maior = ind["ipca_12m"].idxmax()

    texto = f"""# 📊 Relatório de indicadores econômicos

*Gerado automaticamente em {datetime.now():%d/%m/%Y} pelo pipeline. Fonte: Banco Central do Brasil (SGS).*

## Números mais recentes ({mes:%m/%Y})

| Indicador | Valor |
|---|---|
| Inflação (IPCA) em 12 meses | **{_pct(ultimo['ipca_12m'])}** |
| Selic em 12 meses | **{_pct(ultimo['selic_12m'])}** |
| Juro real em 12 meses (Selic acima da inflação) | **{_pct(ultimo['juro_real_12m'])}** |
| Dólar, média de {dolar.index[-1]:%m/%Y} | **{_reais(dolar.iloc[-1])}** |

![Gráfico]({nome_grafico})

## Destaques do período (desde {ind.index[0]:%Y})

- Maior inflação em 12 meses: **{_pct(ind.loc[maior, 'ipca_12m'])}** em {maior:%m/%Y}
- Dólar foi de **{_reais(dolar.iloc[0])}** ({dolar.index[0]:%m/%Y}) para **{_reais(dolar.iloc[-1])}** ({dolar.index[-1]:%m/%Y})
"""
    with open(caminho, "w", encoding="utf-8") as arquivo:
        arquivo.write(texto)
