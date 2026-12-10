# Premissas do efeito da ligação

Fixadas antes de gerar os desfechos. **O efeito é posto por mim.** Os números deste projeto mostram se os métodos encontram um efeito conhecido, e não qual é o efeito de ligar na NovaTech.

## Chance sem ligação

Uma regressão logística ajustada nos 8.000 leads, explicando `ganhou` (7,03%) pelas features. A chance que ela dá a cada lead é a chance de comprar **sem** a ligação extra.

## Efeito da ligação, em pontos percentuais

Cada lead cai no primeiro grupo da lista em que se encaixa.

| Grupo | Regra | Efeito |
| --- | --- | --- |
| **Já ia comprar** | pediu demonstração | +0,5 |
| **Não perturbe** | c-level ou diretor, empresa 1000+, não foi a webinar | **−4** |
| **Persuadível** | empresa 51-200 ou 201-1000, gerente, coordenador ou diretor, e (foi a webinar ou viu 6+ páginas) | **+12** |
| **Causa perdida** | empresa 1-10 e analista | 0 |
| Demais | todos os outros | +2 × (1 + 0,5 × e-mails abertos padronizados), nunca abaixo de 0 |

Com ligação, a chance é a sem ligação mais o efeito, limitada entre 0 e 1.
