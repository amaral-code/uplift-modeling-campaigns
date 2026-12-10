import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression

from uplift.avaliar import escolhidos, metricas
from uplift.dados import FEATURES, campanha, leads, preprocessador, propensao_dos_vendedores
from uplift.experimento import dividir
from uplift.modelos import Uplift, estimar_propensao


def test_os_grupos_seguem_as_premissas():
    d = leads()
    assert d.loc[d["requested_demo"] == 1, "segmento"].eq("já ia comprar").all()
    assert d.loc[d["segmento"] == "persuadível", "efeito"].eq(0.12).all()
    assert d.loc[d["segmento"] == "não perturbe", "efeito"].eq(-0.04).all()
    assert abs(d["p0"].mean() - d["ganhou"].mean()) < 0.002  # a logística preserva a taxa real


def test_sorteio_e_meio_a_meio_e_escolha_dos_vendedores_e_30_por_cento():
    assert abs(campanha(1)["ligou"].mean() - 0.5) < 0.02
    e = propensao_dos_vendedores(leads()["p0"])
    assert abs(e.mean() - 0.30) < 1e-3 and np.corrcoef(e, leads()["p0"])[0, 1] > 0.8


def test_escolhidos_sao_os_30_por_cento_de_maior_nota():
    sel = escolhidos(np.arange(10.0))
    assert sel.sum() == 3 and sel[-3:].all()


def test_oraculo_nunca_perde_para_ninguem():
    d = campanha(3)
    _, _, _, teste = dividir(d, 3)
    oraculo = metricas(teste, teste["efeito_real"].to_numpy())["vendas_a_mais"]
    for s in range(5):
        assert metricas(teste, np.random.default_rng(s).random(len(teste)))["vendas_a_mais"] <= oraculo


def test_t_learner_do_causalml_e_a_diferenca_de_dois_modelos():
    d = campanha(5)
    treino, _, _, teste = dividir(d, 5)
    estimar_propensao(treino, teste)
    pacote = Uplift("T", "logistica").fit(treino).predict(teste)
    prep = preprocessador().fit(treino[FEATURES])  # o mesmo pré-processamento que a classe usa
    mod = {t: LogisticRegression(max_iter=2000).fit(prep.transform(g[FEATURES]), g["comprou"])
           for t, g in treino.groupby("ligou")}
    x = prep.transform(teste[FEATURES])
    proprio = mod[1].predict_proba(x)[:, 1] - mod[0].predict_proba(x)[:, 1]
    assert np.allclose(pacote, proprio, atol=1e-6)


def test_metricas_reais_e_de_teste_aparecem_so_com_sorteio():
    d = campanha(7)
    _, _, _, teste = dividir(d, 7)
    m = metricas(teste, teste["efeito_real"].to_numpy())
    assert {"qini_auc", "uplift_30", "vendas_a_mais"} <= set(m)
    assert metricas(teste.assign(ligou=1), teste["p0"].to_numpy()).keys().isdisjoint({"qini_auc"})


def test_features_nao_incluem_o_desfecho_nem_a_ligacao():
    assert not {"ganhou", "comprou", "ligou", "efeito", "p0"} & set(FEATURES)
    assert isinstance(leads(), pd.DataFrame)
