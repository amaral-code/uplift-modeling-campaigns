"""python -m uplift.graficos: os 2 gráficos do README, a partir de resultados/."""
import json

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from uplift.dados import RAIZ

RES, IMG = RAIZ / "resultados", RAIZ / "imagens"
TEXTO, TEXTO2, GRADE = "#191919", "#666666", "#eeeeee"
COR = {"aleatorio": "#9c9c9c", "resposta": "#257de0", "T-learner": "#f47230", "X-learner": "#00b894", "oraculo": "#191919"}
NOME = {"aleatorio": "sorteio", "resposta": "modelo de resposta (lead score)", "T-learner": "T-learner", "X-learner": "X-learner",
        "oraculo": "oráculo (efeito real)"}


def _eixo(ax):
    for lado in ("top", "right"):
        ax.spines[lado].set_visible(False)
    for lado in ("left", "bottom"):
        ax.spines[lado].set_color("#cccccc")
    ax.tick_params(colors=TEXTO2)
    ax.set_axisbelow(True)


def politicas():
    r = json.loads((RES / "sorteio.json").read_text(encoding="utf-8"))
    ordem = ["aleatorio", "X-learner", "T-learner", "resposta", "oraculo"]
    fig, ax = plt.subplots(figsize=(8, 3.8), dpi=150)
    _eixo(ax)
    ax.grid(axis="x", color=GRADE)
    for i, p in enumerate(ordem):
        m, (lo, hi) = r[p]["vendas_a_mais"]["media"], r[p]["vendas_a_mais"]["ic95"]
        ax.barh(i, m, height=0.55, color=COR[p])
        ax.errorbar(m, i, xerr=[[m - lo], [hi - m]], color=TEXTO2, capsize=3, linewidth=1)
        ax.text(hi + 1, i, f"{m:.1f}", va="center", color=TEXTO, fontsize=9)
    ax.set_yticks(range(len(ordem)), [NOME[p] for p in ordem], color=TEXTO)
    ax.set_xlabel("vendas a mais de verdade, ligando para 30% dos 4.000 leads de teste\n"
                  "(média de 100 campanhas e intervalo de 95%)", color=TEXTO2, fontsize=9)
    ax.set_title("Com 8.000 leads, o uplift empata com o lead score", color=TEXTO, loc="left", fontsize=12)
    fig.tight_layout()
    fig.savefig(IMG / "1-politicas.png")


def tamanho():
    ns = [2000, 8000, 20000, 40000]
    rs = {n: json.loads((RES / f"tamanho_{n}.json").read_text(encoding="utf-8")) for n in ns}
    fig, ax = plt.subplots(figsize=(8, 4.2), dpi=150)
    _eixo(ax)
    ax.grid(axis="y", color=GRADE)
    for p in ("aleatorio", "resposta", "T-learner", "X-learner"):
        y = [100 * rs[n][p]["vendas_a_mais"]["media"] / rs[n]["oraculo"]["vendas_a_mais"]["media"] for n in ns]
        ax.plot(ns, y, color=COR[p], linewidth=2, marker="o", markersize=8, markeredgecolor="white", markeredgewidth=2, label=NOME[p])
        desloca = {"T-learner": -12, "X-learner": 5}.get(p, -3)
        ax.annotate(f"{y[-1]:.0f}%", (ns[-1], y[-1]), textcoords="offset points", xytext=(8, desloca), color=TEXTO, fontsize=9)
    ax.set_xscale("log")
    ax.set_xticks(ns, [f"{n // 1000} mil" for n in ns])
    ax.minorticks_off()
    ax.set_ylim(0, 100)
    ax.set_xlabel("leads no teste sorteado (escala log)", color=TEXTO2)
    ax.set_ylabel("% das vendas a mais do oráculo", color=TEXTO2)
    ax.set_title("O uplift só passa o lead score com 20 mil leads ou mais", color=TEXTO, loc="left", fontsize=12)
    ax.legend(frameon=False, labelcolor=TEXTO, loc="lower right")
    fig.tight_layout()
    fig.savefig(IMG / "2-tamanho-do-teste.png")


if __name__ == "__main__":
    IMG.mkdir(exist_ok=True)
    politicas()
    tamanho()
