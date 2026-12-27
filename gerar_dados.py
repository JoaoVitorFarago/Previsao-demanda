import numpy as np
import pandas as pd

from calendario import dias_uteis

INICIO = "2025-07-01"
FIM = "2026-11-16"
PESO_DIA = [1.25, 1.10, 1.00, 0.95, 0.70]  # segunda a sexta


def gerar():
    rng = np.random.default_rng(42)
    dias = dias_uteis(INICIO, FIM)
    anos = np.array((dias - dias[0]).days) / 365
    peso = np.array([PESO_DIA[d] for d in dias.day_of_week])

    produtos = {
        "Produto A": 200 * (1 + 0.35 * anos),
        "Produto B": np.where(dias < "2026-05-01", 80, 110),
        "Produto C": np.full(len(dias), 30),
    }

    tabelas = []
    for produto, nivel in produtos.items():
        media = nivel * peso
        lote_atipico = rng.random(len(dias)) < 0.02
        media = np.where(lote_atipico, media * 1.8, media)
        media = media * rng.normal(1, 0.10, len(dias)).clip(0.5)
        entradas = rng.poisson(media)
        tabelas.append(pd.DataFrame({"data": dias, "produto": produto, "entradas": entradas}))

    return pd.concat(tabelas)


if __name__ == "__main__":
    df = gerar()
    df.to_csv("dados/entrada_diaria.csv", index=False)
    print(len(df), "linhas geradas")
