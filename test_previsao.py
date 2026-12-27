import numpy as np
import pandas as pd

from calendario import dias_uteis
from previsao import METODOS, regressao, walk_forward, wape

DIAS = dias_uteis("2025-07-01", "2026-06-30")


def test_nao_usa_dado_do_futuro():
    serie = pd.Series(np.random.default_rng(1).poisson(50, len(DIAS)), index=DIAS)
    alterada = serie.copy()
    alterada.iloc[-5:] = 99999

    for metodo in METODOS.values():
        antes = walk_forward(serie, metodo, 4, len(serie))
        depois = walk_forward(alterada, metodo, 4, len(alterada))
        assert np.allclose(antes["previsto"], depois["previsto"])


def test_regressao_acerta_serie_sem_ruido():
    tendencia = np.array((DIAS - DIAS[0]).days)
    serie = pd.Series(100 + 0.5 * tendencia + 10 * np.array(DIAS.day_of_week), index=DIAS)
    assert np.allclose(regressao(serie.iloc[:-5], DIAS[-5:]), serie.iloc[-5:])


def test_wape():
    df = pd.DataFrame({"real": [100, 100], "previsto": [90, 120]})
    assert wape(df) == 15
