import matplotlib.pyplot as plt

from previsao import avaliar, carregar, projetar_mes

AZUL = "#257de0"
CINZA = "#c9c9c9"


def grafico_erros(series):
    fig, eixos = plt.subplots(1, 3, figsize=(12, 3.5), sharey=True)
    for ax, (produto, serie) in zip(eixos, series.items()):
        erros, melhor, _ = avaliar(serie)
        cores = [AZUL if nome == melhor else CINZA for nome in erros]
        barras = ax.barh(list(erros), list(erros.values()), color=cores, height=0.5)
        ax.bar_label(barras, fmt="%.1f%%", padding=4)
        ax.set_title(produto, loc="left", fontweight="bold")
        ax.set_xlim(0, 28)
        ax.set_xticks([])
        ax.tick_params(length=0)
        ax.spines[:].set_visible(False)
    eixos[0].invert_yaxis()
    fig.suptitle("Erro de cada método na validação (em azul, o escolhido)", x=0.01, ha="left", fontweight="bold")
    fig.tight_layout()
    fig.savefig("imagens/erro_por_metodo.png", dpi=150)


def grafico_projecao(series):
    fig, eixos = plt.subplots(1, 3, figsize=(12, 4))
    for ax, (produto, serie) in zip(eixos, series.items()):
        _, melhor, _ = avaliar(serie)
        mes = projetar_mes(serie, melhor)
        real = mes["realizado"].cumsum()
        previsto = real.iloc[-1] + mes["previsto"].cumsum()
        previsto.loc[real.index[-1]] = real.iloc[-1]
        previsto = previsto.sort_index()
        fim = previsto.index[-1]

        ax.plot(real, color=AZUL, lw=2, label="Realizado")
        ax.plot(previsto, color=AZUL, lw=2, ls="--", label="Previsto")
        ax.vlines(fim, mes["minimo"], mes["maximo"], color=AZUL, lw=8, alpha=0.25, label="Faixa prevista")
        ax.set_title(f"{produto}: {mes['fechamento']:.0f}", loc="left", fontweight="bold")
        ax.set_ylim(0, mes["maximo"] * 1.1)
        datas = [real.index[0], real.index[-1], fim]
        ax.set_xticks(datas, [d.strftime("%d/%m") for d in datas])
        ax.grid(axis="y", color="#e6e6e6")
        ax.spines[["top", "right", "left"]].set_visible(False)
        ax.tick_params(length=0)
    eixos[0].legend(frameon=False, loc="upper left")
    fig.suptitle("Projeção de fechamento do mês (dados fictícios)", x=0.01, ha="left", fontweight="bold")
    fig.tight_layout()
    fig.savefig("imagens/projecao_mes.png", dpi=150)


if __name__ == "__main__":
    series = carregar()
    grafico_erros(series)
    grafico_projecao(series)
