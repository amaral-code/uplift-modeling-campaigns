# uplift-modeling-campaigns

[![CI](https://github.com/amaral-code/uplift-modeling-campaigns/actions/workflows/ci.yml/badge.svg)](https://github.com/amaral-code/uplift-modeling-campaigns/actions/workflows/ci.yml)

**PT** · [EN](#english)

Para quem a NovaTech deve ligar: para quem vai comprar, ou para quem compra **por causa** da ligação? A partir de uma campanha simulada com grupo de controle nos 8.000 leads do [gerador](https://github.com/amaral-code/novatech-data-generator) (projeto 01), o projeto:

- treina T-learner e X-learner (causalml);
- compara com o lead score de sempre;
- mede quanto o teste precisa crescer para o uplift valer a pena;
- mostra, com números, por que "quem recebeu ligação comprou mais" não prova que a ligação vendeu.

## Problema

- O [lead scoring](https://github.com/amaral-code/lead-scoring-ml) (projeto 03) responde **quem vai comprar**. Por isso manda ligar para quem pediu demonstração, que compraria de qualquer jeito.
- O [projeto 15](https://github.com/amaral-code/churn-prediction) terminou sem saber o efeito do contato.
- O [projeto 13](https://github.com/amaral-code/ab-testing-campaigns) mostrou que medir efeito pede teste sorteado e grande.

A pergunta certa é **quem compra por causa da ligação**: o uplift.

## Solução

| Etapa | O que foi feito |
| --- | --- |
| [Protocolo](docs/protocolo.md) | pergunta, modelos, regra de escolha, métricas e conta em reais, **commitados antes do primeiro modelo** |
| [Efeito plantado](docs/premissas.md) | chance sem ligação ajustada nos leads reais (7,03% de vendas); efeito da ligação por grupo: persuadíveis +12 pontos, "já ia comprar" +0,5, "não perturbe" −4 |
| Campanha | metade dos leads sorteada para receber ligação; 50% treino, 50% teste; **100 campanhas** com sementes diferentes |
| Modelos | sorteio, modelo de resposta (lead score), T-learner e X-learner (aprendiz logístico ou LightGBM, escolhido pelo Qini na validação) e o oráculo |
| Avaliação | **vendas a mais de verdade** (só a simulação sabe) e Qini (o que se veria num teste real), ligando para 30% dos leads, que é a capacidade dos SDRs |
| Sem sorteio | os vendedores escolhem a quem ligar; comparação ingênua, correção por propensão e Qini sem sorteio |

O T-learner do causalml foi conferido contra uma implementação própria (diferença de 2 modelos), com igualdade até 10⁻⁶. São 7 testes no CI.

## Resultado

### 1. Com 8.000 leads, o uplift empata com o lead score

![Políticas](imagens/1-politicas.png)

| Ligando para 30% do teste (4.000 leads) | Vendas a mais | Ganho* | Ligações em quem já ia comprar |
| --- | ---: | ---: | ---: |
| Sorteio | 27,5 | R$ 488 mil | 14% |
| **Modelo de resposta** | **37,8** (32,2 a 43,2) | R$ 677 mil | **33%** |
| **T-learner** | **37,5** (29,4 a 44,4) | R$ 671 mil | 16% |
| X-learner | 35,9 (26,4 a 44,7) | R$ 643 mil | 12% |
| Oráculo | 62,5 | R$ 1,13 milhão | 0% |
| *Ligar para todos (100%)* | *91,5* | *R$ 1,63 milhão* | |

\* Vendas a mais × R$ 18.301 (margem do primeiro ano) − ligações × R$ 12. Média de 100 campanhas, com o intervalo de 95%.

- **Os dois modelos fazem 1,4 vez as vendas do sorteio.** O lead score acerta por tabela: os persuadíveis já têm chance de compra maior (9,9% contra 7,0% da média).
- **A diferença está em onde as ligações vão.** O lead score gasta um terço das ligações em quem compraria sem ligação; o uplift, metade disso.
- **A Qini não distingue nada com 4.000 leads de teste.** A do T-learner vai de −0,057 a 0,101; até a do oráculo vai de 0,002 a 0,149. Na vida real, não daria para provar que o modelo funciona.

### 2. O uplift só vence com testes de 20 mil leads ou mais

![Tamanho do teste](imagens/2-tamanho-do-teste.png)

| Leads no teste sorteado | Lead score | T-learner | X-learner |
| ---: | ---: | ---: | ---: |
| 2 mil | 58% do oráculo | 58% | 57% |
| 8 mil | 60% | 61% | 60% |
| 20 mil | 63% | **68%** | **68%** |
| 40 mil | 63% | **73%** | **74%** |

O lead score para em 63%, porque não aprende o efeito, só a chance de compra. Os modelos de uplift continuam subindo com mais dados.

### 3. Sem sorteio, a correlação engana: [explicação para o time de vendas](docs/correlacao-e-causalidade.md)

Os vendedores ligam para quem parece mais quente:

- **a comparação ingênua mostra +8,0 pontos**, quando o efeito real é +2,3 (3,5 vezes mais);
- **a correção por propensão volta para +2,2.** Ela só funciona porque tudo o que guiou a escolha está nos dados, e aqui está por construção;
- **a Qini calculada sem sorteio elege o modelo errado:** dá 0,124 ao lead score e 0,024 ao T-learner, que trazem quase as mesmas vendas a mais.

## Recomendações

1. **Nas premissas, cada ligação vale em média R$ 417** (2,28 pontos × R$ 18.301) **e custa R$ 12.** Ligar para todos traz 2,4 vezes o ganho da melhor escolha de 30%. Aumentar a capacidade dos SDRs vale mais do que escolher melhor.
2. **Com a capacidade fixa em 30%, usar o lead score hoje.** Ele empata com o uplift e já existe (projeto 03).
3. **Sortear uma parte das ligações todo trimestre** até juntar de 20 mil a 40 mil leads. Só então trocar o lead score pelo uplift, e comprovar a troca num teste sorteado.
4. **Nunca medir efeito de ligação comparando quem recebeu com quem não recebeu.**

## Limites

- **O efeito é plantado.** Os números mostram se os métodos encontram um efeito conhecido, e não qual é o efeito de ligar na NovaTech.
- **A chance sem ligação vem de uma logística** ajustada nos leads do gerador, que também são sintéticos.
- **O grupo "não perturbe" saiu com só 50 leads**, então o efeito negativo quase não aparece.
- **O tamanho do teste usou 30 repetições e o LightGBM fixo** (desvio registrado no protocolo).
- **A correção por propensão funcionou porque não há confusão escondida.** Na vida real, o vendedor decide com informação que não está no CRM.

## Como rodar

```bash
python -m venv .venv && .venv/Scripts/pip install -r requirements.txt   # Linux/macOS: .venv/bin/pip
pytest -q                               # 7 testes
python -m uplift.experimento            # 100 + 100 campanhas e 4 tamanhos: cerca de 5 min
python -m uplift.graficos
```

---

## English

Who should NovaTech's SDRs call: those who will buy, or those who buy **because of** the call? The project runs on a simulated randomized campaign over the generator's 8,000 leads, with a planted, known effect:
- it trains causalml T- and X-learners against the usual lead score;
- it measures how large the test must be for uplift to pay off;
- it shows why "called leads bought more" is not causal evidence.

**Method.**
- The [protocol](docs/protocolo.md) and the [planted effect](docs/premissas.md) were committed before any model.
- There are 100 randomized campaigns with a 50/50 train/test split. The learner (logistic or LightGBM) is chosen by validation Qini.
- Two evaluations are reported: true incremental sales (only simulation knows them) and Qini (what a real test shows). The SDRs have capacity for 30% of leads.
- causalml's T-learner was checked against a hand-made one, matching to 10⁻⁶.

**Results.**
- **With 8,000 leads, uplift ties the lead score:** 37.5 (T) vs 37.8 extra sales in the top 30%. Both are 1.4× random, and the oracle reaches 62.5.
  - The lead score spends 33% of its calls on leads who would buy anyway; uplift spends 12-16%.
  - Qini on 4,000 test leads cannot separate the models; even the oracle's interval nearly touches zero.
- **Uplift wins only with larger tests:** 68% of the oracle against 63% for the lead score at 20k leads, and 73-74% against 63% at 40k.
- **Without randomization:**
  - the naive comparison shows +8.0 points for a true +2.3;
  - inverse-propensity weighting recovers +2.2;
  - non-randomized Qini picks the wrong model.

**Recommendations.**
- Under these assumptions a call is worth about R$ 417 and costs R$ 12, so adding SDR capacity beats better targeting.
- At fixed capacity, keep the lead score for now.
- Randomize part of the calls each quarter until there are 20-40k leads, then switch to uplift.

**Limits.**
- The effect is planted, and the base leads are synthetic.
- The "do not disturb" group has only 50 leads.
- The test-size study used 30 runs with LightGBM fixed.
- Propensity correction worked only because there is no hidden confounding.
