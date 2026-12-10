"""Modelo de resposta, T-learner e X-learner (causalml), com o aprendiz escolhido na validação pelo Qini AUC."""
import warnings

import numpy as np
import pandas as pd
from causalml.inference.meta import BaseTClassifier, BaseXClassifier
from lightgbm import LGBMClassifier, LGBMRegressor
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.pipeline import make_pipeline
from sklift.metrics import qini_auc_score

from uplift.dados import FEATURES, preprocessador

warnings.filterwarnings("ignore")


def _clf(tipo):
    return LogisticRegression(max_iter=2000) if tipo == "logistica" else LGBMClassifier(
        n_estimators=200, max_depth=3, num_leaves=8, learning_rate=0.05, verbose=-1)


def _reg(tipo):
    return LinearRegression() if tipo == "logistica" else LGBMRegressor(
        n_estimators=200, max_depth=3, num_leaves=8, learning_rate=0.05, verbose=-1)


class Uplift:
    """Um meta-aprendiz do causalml sobre as features já transformadas."""

    def __init__(self, meta: str, aprendiz: str):
        self.meta, self.aprendiz = meta, aprendiz

    def fit(self, d: pd.DataFrame):
        self.prep = preprocessador().fit(d[FEATURES])
        x = self.prep.transform(d[FEATURES])
        x = x.toarray() if hasattr(x, "toarray") else x
        if self.meta == "T":
            self.m = BaseTClassifier(learner=_clf(self.aprendiz), control_name=0)
            self.m.fit(x, treatment=d["ligou"].to_numpy(), y=d["comprou"].to_numpy())
        else:
            self.m = BaseXClassifier(outcome_learner=_clf(self.aprendiz), effect_learner=_reg(self.aprendiz), control_name=0)
            self.m.fit(x, treatment=d["ligou"].to_numpy(), y=d["comprou"].to_numpy(), p=d["propensao_estimada"].to_numpy())
        return self

    def predict(self, d: pd.DataFrame) -> np.ndarray:
        x = self.prep.transform(d[FEATURES])
        x = x.toarray() if hasattr(x, "toarray") else x
        if self.meta == "T":
            return self.m.predict(x).ravel()
        return self.m.predict(x, p=d["propensao_estimada"].to_numpy()).ravel()


class Resposta:
    """O lead scoring de sempre: chance de comprar, sem olhar para a ligação."""

    def fit(self, d):
        self.m = make_pipeline(preprocessador(), _clf("logistica")).fit(d[FEATURES], d["comprou"])
        return self

    def predict(self, d):
        return self.m.predict_proba(d[FEATURES])[:, 1]


def estimar_propensao(treino: pd.DataFrame, *outros: pd.DataFrame) -> None:
    """Chance de ter recebido a ligação dado o lead. No sorteio dá ~0,5; na escolha dos vendedores, não."""
    m = make_pipeline(preprocessador(), LogisticRegression(max_iter=2000)).fit(treino[FEATURES], treino["ligou"])
    for d in (treino, *outros):
        d["propensao_estimada"] = m.predict_proba(d[FEATURES])[:, 1].clip(0.02, 0.98)


def escolher(meta: str, ajuste: pd.DataFrame, validacao: pd.DataFrame) -> tuple[str, dict]:
    """Regra do protocolo: o aprendiz com maior Qini AUC na validação."""
    notas = {}
    for aprendiz in ("logistica", "lgbm"):
        u = Uplift(meta, aprendiz).fit(ajuste).predict(validacao)
        notas[aprendiz] = qini_auc_score(validacao["comprou"], u, validacao["ligou"])
    return max(notas, key=notas.get), notas
