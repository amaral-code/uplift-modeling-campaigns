"""Métricas de uma política: quem ela manda ligar entre os leads de teste."""
import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from sklift.metrics import qini_auc_score, uplift_at_k

from uplift.dados import CAPACIDADE, CUSTO_LIGACAO, VALOR_VENDA


def escolhidos(pontuacao: np.ndarray, fracao: float = CAPACIDADE) -> np.ndarray:
    k = round(len(pontuacao) * fracao)
    ordem = np.argsort(-pontuacao, kind="stable")
    sel = np.zeros(len(pontuacao), bool)
    sel[ordem[:k]] = True
    return sel


def metricas(teste: pd.DataFrame, pontuacao: np.ndarray) -> dict:
    sel = escolhidos(pontuacao)
    vendas = float(teste.loc[sel, "efeito_real"].sum())
    r = {"vendas_a_mais": vendas, "ganho_r": float(vendas * VALOR_VENDA - sel.sum() * CUSTO_LIGACAO),
         "persuadiveis_pegos": float((teste.loc[sel, "segmento"] == "persuadível").sum() / max(1, (teste["segmento"] == "persuadível").sum())),
         "ja_iam_comprar_pegos": float((teste.loc[sel, "segmento"] == "já ia comprar").mean()),
         "spearman": float(spearmanr(pontuacao, teste["efeito_real"]).statistic) if np.std(pontuacao) > 0 else 0.0}
    if teste["ligou"].nunique() == 2:
        r["qini_auc"] = float(qini_auc_score(teste["comprou"], pontuacao, teste["ligou"]))
        r["uplift_30"] = float(uplift_at_k(teste["comprou"], pontuacao, teste["ligou"], strategy="overall", k=CAPACIDADE))
    return r
