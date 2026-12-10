"""python -m uplift.experimento: as 100 campanhas do protocolo, o cenário observacional e o tamanho do teste."""
import json
import sys
import time

import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split

from uplift.avaliar import metricas
from uplift.dados import CAPACIDADE, RAIZ, campanha
from uplift.modelos import Resposta, Uplift, escolher, estimar_propensao

RESULTADOS = RAIZ / "resultados"


def dividir(d: pd.DataFrame, semente: int):
    treino, teste = train_test_split(d, test_size=0.5, stratify=d["ligou"], random_state=semente)
    ajuste, validacao = train_test_split(treino, test_size=0.25, stratify=treino["ligou"], random_state=semente)
    return [x.reset_index(drop=True) for x in (treino, ajuste, validacao, teste)]


def uma_rodada(semente: int, n: int | None = None, observacional: bool = False, validar: bool = True) -> dict:
    d = campanha(semente, n=n, observacional=observacional)
    treino, ajuste, validacao, teste = dividir(d, semente)
    estimar_propensao(ajuste, validacao)
    estimar_propensao(treino, teste)
    rng = np.random.default_rng(semente)
    pont = {"aleatorio": rng.random(len(teste)), "resposta": Resposta().fit(treino).predict(teste),
            "oraculo": teste["efeito_real"].to_numpy()}
    escolha = {}
    for meta in ("T", "X"):
        aprendiz, notas = escolher(meta, ajuste, validacao) if validar else ("lgbm", {})
        escolha[meta] = {"aprendiz": aprendiz, "qini_validacao": notas}
        pont[f"{meta}-learner"] = Uplift(meta, aprendiz).fit(treino).predict(teste)
    r = {"semente": semente, "n": len(d), "escolha": escolha, "politicas": {k: metricas(teste, v) for k, v in pont.items()}}
    r["todos"] = {"vendas_a_mais": float(teste["efeito_real"].sum())}
    if observacional:
        lig, nao = d[d["ligou"] == 1], d[d["ligou"] == 0]
        pe = d["propensao"]  # a verdadeira; a estimada vem abaixo
        estimar_propensao(d)
        e = d["propensao_estimada"]
        r["ate"] = {"real": float(d["efeito_real"].mean()), "ingenuo": float(lig["comprou"].mean() - nao["comprou"].mean()),
                    "ipw": float(np.mean(d["ligou"] * d["comprou"] / e - (1 - d["ligou"]) * d["comprou"] / (1 - e))),
                    "propensao_min": float(pe.min()), "propensao_max": float(pe.max())}
    return r


def resumir(rodadas: list[dict]) -> dict:
    out = {}
    for pol in rodadas[0]["politicas"]:
        out[pol] = {}
        for met in rodadas[0]["politicas"][pol]:
            v = np.array([r["politicas"][pol][met] for r in rodadas])
            out[pol][met] = {"media": round(float(v.mean()), 4), "ic95": [round(float(np.percentile(v, 2.5)), 4),
                                                                         round(float(np.percentile(v, 97.5)), 4)]}
    out["todos_vendas_a_mais"] = round(float(np.mean([r["todos"]["vendas_a_mais"] for r in rodadas])), 2)
    for meta in ("T", "X"):
        esc = [r["escolha"][meta]["aprendiz"] for r in rodadas]
        out[f"escolha_{meta}"] = {a: esc.count(a) for a in set(esc)}
    if "ate" in rodadas[0]:
        out["ate"] = {k: round(float(np.mean([r["ate"][k] for r in rodadas])), 4) for k in rodadas[0]["ate"]}
    out["rodadas"] = len(rodadas)
    return out


def rodar(nome: str, sementes, **kw) -> dict:
    inicio = time.perf_counter()
    rodadas = [uma_rodada(s, **kw) for s in sementes]
    r = resumir(rodadas) | {"segundos": round(time.perf_counter() - inicio, 1), "capacidade": CAPACIDADE}
    RESULTADOS.mkdir(exist_ok=True)
    (RESULTADOS / f"{nome}.json").write_text(json.dumps(r, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    pd.DataFrame([{"semente": x["semente"], **{f"{p}_{m}": v for p, ms in x["politicas"].items() for m, v in ms.items()}}
                  for x in rodadas]).to_csv(RESULTADOS / f"{nome}_rodadas.csv", index=False)
    return r


if __name__ == "__main__":
    qual = sys.argv[1:] or ["sorteio", "observacional", "tamanho"]
    if "sorteio" in qual:
        rodar("sorteio", range(100))
    if "observacional" in qual:
        rodar("observacional", range(100), observacional=True)
    if "tamanho" in qual:
        for n in (2000, 8000, 20000, 40000):
            rodar(f"tamanho_{n}", range(1000, 1030), n=n, validar=False)
