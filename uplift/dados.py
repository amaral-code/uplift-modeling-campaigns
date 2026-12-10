"""Leads, chance sem ligação, efeito plantado (docs/premissas.md) e o sorteio da campanha."""
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

RAIZ = Path(__file__).resolve().parent.parent
CATEGORICAS = ["industry", "company_size", "seniority", "state", "channel"]
NUMERICAS = ["page_views", "email_opens", "attended_webinar", "requested_demo"]
FEATURES = CATEGORICAS + NUMERICAS
CAPACIDADE = 0.30
VALOR_VENDA = 26_144 * 0.70
CUSTO_LIGACAO = 12.0


def preprocessador() -> ColumnTransformer:
    return ColumnTransformer([("cat", OneHotEncoder(handle_unknown="ignore", min_frequency=20), CATEGORICAS),
                              ("num", StandardScaler(), NUMERICAS)])


@lru_cache(maxsize=1)
def leads() -> pd.DataFrame:
    d = pd.read_csv(RAIZ / "entrada" / "leads.csv")
    m = make_pipeline(preprocessador(), LogisticRegression(max_iter=2000))
    m.fit(d[FEATURES], d["ganhou"])
    d["p0"] = m.predict_proba(d[FEATURES])[:, 1]
    d["segmento"], d["efeito"] = segmentar(d)
    return d


def segmentar(d: pd.DataFrame) -> tuple[pd.Series, pd.Series]:
    porte_medio = d["company_size"].isin(["51-200", "201-1000"])
    regras = [
        ("já ia comprar", d["requested_demo"] == 1, 0.005),
        ("não perturbe", d["seniority"].isin(["c-level", "diretor"]) & (d["company_size"] == "1000+") & (d["attended_webinar"] == 0), -0.04),
        ("persuadível", porte_medio & d["seniority"].isin(["gerente", "coordenador", "diretor"])
         & ((d["attended_webinar"] == 1) | (d["page_views"] >= 6)), 0.12),
        ("causa perdida", (d["company_size"] == "1-10") & (d["seniority"] == "analista"), 0.0),
    ]
    seg = pd.Series("demais", index=d.index)
    z = (d["email_opens"] - d["email_opens"].mean()) / d["email_opens"].std()
    efeito = (0.02 * (1 + 0.5 * z)).clip(lower=0)
    livre = pd.Series(True, index=d.index)
    for nome, regra, valor in regras:
        aqui = regra & livre
        seg[aqui], efeito[aqui] = nome, valor
        livre &= ~aqui
    return seg, efeito


def campanha(semente: int, n: int | None = None, observacional: bool = False) -> pd.DataFrame:
    """Uma campanha: quem recebe ligação (sorteio, ou escolha dos vendedores) e quem compra."""
    rng = np.random.default_rng(semente)
    base = leads()
    d = base.sample(n, replace=True, random_state=semente).reset_index(drop=True) if n and n != len(base) else base.copy()
    d["p1"] = (d["p0"] + d["efeito"]).clip(0, 1)
    d["efeito_real"] = d["p1"] - d["p0"]
    if observacional:
        d["propensao"] = propensao_dos_vendedores(d["p0"])
    else:
        d["propensao"] = 0.5
    d["ligou"] = (rng.random(len(d)) < d["propensao"]).astype(int)
    d["comprou"] = (rng.random(len(d)) < np.where(d["ligou"] == 1, d["p1"], d["p0"])).astype(int)
    return d


def propensao_dos_vendedores(p0: pd.Series, media: float = CAPACIDADE, inclinacao: float = 1.5) -> np.ndarray:
    """Quanto mais quente o lead parece, mais chance de o vendedor ligar. Ajusta o intercepto para a média dar `media`."""
    logit = np.log(p0 / (1 - p0))
    lo, hi = -20.0, 20.0
    for _ in range(60):
        a = (lo + hi) / 2
        e = 1 / (1 + np.exp(-(a + inclinacao * logit)))
        lo, hi = (a, hi) if e.mean() < media else (lo, a)
    return e.to_numpy()
