import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression

from calendario import dias_uteis

ARQUIVO = "dados/entrada_diaria.csv"
SEMANAS_VALIDACAO = 16
SEMANAS_TESTE = 8


def media_movel(historico, dias):
    return np.full(len(dias), historico.tail(10).mean())


def media_dia_semana(historico, dias, semanas=6):
    previsto = []
    for dia in dias:
        mesmo_dia = historico[historico.index.day_of_week == dia.day_of_week]
        previsto.append(mesmo_dia.tail(semanas).mean())
    return np.array(previsto)


def semana_passada(historico, dias):
    return media_dia_semana(historico, dias, semanas=1)


def montar_variaveis(datas, inicio):
    df = pd.DataFrame({"tendencia": (datas - inicio).days})
    for d in range(1, 5):
        df[f"dia_{d}"] = (datas.day_of_week == d).astype(int)
    return df


def regressao(historico, dias):
    historico = historico.tail(90)
    inicio = historico.index[0]
    modelo = LinearRegression()
    modelo.fit(montar_variaveis(historico.index, inicio), historico)
    return modelo.predict(montar_variaveis(dias, inicio)).clip(0)


METODOS = {
    "Semana passada": semana_passada,
    "Média móvel": media_movel,
    "Média por dia da semana": media_dia_semana,
    "Regressão": regressao,
}


def walk_forward(serie, metodo, semanas, fim):
    resultados = []
    for i in range(semanas):
        corte = fim - (semanas - i) * 5
        historico = serie.iloc[:corte]
        real = serie.iloc[corte:corte + 5]
        previsto = metodo(historico, real.index)
        resultados.append(pd.DataFrame({"semana": i, "real": real, "previsto": previsto}))
    return pd.concat(resultados)


def wape(df):
    return (df["real"] - df["previsto"]).abs().sum() / df["real"].sum() * 100


def avaliar(serie):
    # as últimas semanas ficam de fora da escolha e servem só para o teste
    fim_validacao = len(serie) - SEMANAS_TESTE * 5
    erros = {}
    for nome, metodo in METODOS.items():
        erros[nome] = wape(walk_forward(serie, metodo, SEMANAS_VALIDACAO, fim_validacao))

    melhor = min(erros, key=erros.get)
    teste = walk_forward(serie, METODOS[melhor], SEMANAS_TESTE, len(serie))
    return erros, melhor, wape(teste)


def projetar_mes(serie, melhor):
    metodo = METODOS[melhor]
    hoje = serie.index[-1]
    dias = dias_uteis(hoje + pd.Timedelta(days=1), hoje + pd.offsets.MonthEnd(0))
    realizado = serie[serie.index >= hoje.replace(day=1)]
    previsto = pd.Series(metodo(serie, dias) if len(dias) else 0.0, index=dias)

    # faixa: quanto o real de cada semana passada ficou acima ou abaixo do previsto
    passado = walk_forward(serie, metodo, SEMANAS_VALIDACAO + SEMANAS_TESTE, len(serie))
    semanas = passado.groupby("semana")[["real", "previsto"]].sum()
    variacao = semanas["real"] / semanas["previsto"]

    return {
        "realizado": realizado,
        "previsto": previsto,
        "fechamento": realizado.sum() + previsto.sum(),
        "minimo": realizado.sum() + previsto.sum() * variacao.quantile(0.10),
        "maximo": realizado.sum() + previsto.sum() * variacao.quantile(0.90),
    }


def carregar():
    df = pd.read_csv(ARQUIVO, parse_dates=["data"])
    return {produto: g.set_index("data")["entradas"] for produto, g in df.groupby("produto")}


if __name__ == "__main__":
    for produto, serie in carregar().items():
        erros, melhor, erro_teste = avaliar(serie)
        mes = projetar_mes(serie, melhor)

        print(f"\n{produto}")
        for nome, erro in erros.items():
            print(f"  {nome:<25}{erro:5.1f}%")
        print(f"  Escolhido: {melhor} (erro no teste: {erro_teste:.1f}%)")
        print(f"  Fechamento do mês: {mes['fechamento']:.0f} (entre {mes['minimo']:.0f} e {mes['maximo']:.0f})")
