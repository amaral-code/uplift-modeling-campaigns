# Uplift de ligações comerciais · NovaTech

[![CI](https://github.com/amaral-code/uplift-modeling-campaigns/actions/workflows/ci.yml/badge.svg)](https://github.com/amaral-code/uplift-modeling-campaigns/actions/workflows/ci.yml) [![Release](https://img.shields.io/github/v/release/amaral-code/uplift-modeling-campaigns)](https://github.com/amaral-code/uplift-modeling-campaigns/releases)

[English](README.en.md)

Para quem a NovaTech deve ligar: para quem vai comprar, ou para quem compra **por causa** da ligação? A partir de uma campanha simulada com grupo de controle nos 8.000 leads do [gerador](https://github.com/amaral-code/novatech-data-generator) (projeto 01), o projeto:

- treina T-learner e X-learner (causalml);
- compara com o lead score de sempre;
- mede quanto o teste precisa crescer para o uplift valer a pena;
- mostra, com números, por que "quem recebeu ligação comprou mais" não prova que a ligação vendeu.

É o projeto 25 da série.

## Como explicar em 1 minuto

1. **Problema:** o lead score diz quem vai comprar, e por isso manda ligar para quem compraria de qualquer jeito. A pergunta certa é quem compra **por causa** da ligação.
2. **Decisão:** efeito plantado e conhecido, 100 campanhas sorteadas, T-learner e X-learner do `causalml` contra o lead score, ligando para os 30% que os SDRs conseguem atender. Alternativas e custo em [docs/decisoes.md](docs/decisoes.md).
3. **Engenharia:** protocolo e premissas commitados antes do primeiro modelo; duas avaliações (a verdade da simulação e a Qini que se veria num teste real); estudo de tamanho de 2 mil a 40 mil leads; o mesmo desenho sem sorteio.
4. **Prova:** com 8 mil leads, uplift e lead score empatam (37,5 contra 37,8 vendas a mais); com 40 mil, o uplift chega a 73% do oráculo e o lead score para em 63%; sem sorteio, a comparação ingênua mostra o efeito 3,5 vezes maior.
5. **O que deu errado:** a Qini, que é o que se teria na vida real, não separa nenhum modelo com 4 mil leads de teste, e sem sorteio ela elege o modelo errado. E o grupo "não perturbe" saiu com só 50 leads.

## Onde ele entra

```mermaid
flowchart LR
    G["01 gerador<br/>8.000 leads"] --> C["campanha sorteada<br/>efeito plantado"]
    P14["14 lead score"] --> R["modelo de resposta"]
    C --> R
    C --> U["T e X-learner"]
    P13["13 testes A/B<br/>teste sorteado e grande"] -.-> C
    R --> D["quem ligar: 30%"]
    U --> D
```

## O que rodou e onde

| Peça | Ferramenta | Onde roda | Por quê |
| --- | --- | --- | --- |
| Efeito e campanha | NumPy, pandas | local | 100 campanhas com sementes diferentes |
| Modelos de uplift | `causalml` (T e X-learner), LightGBM, scikit-learn | local, cerca de 5 min | métodos padrão, conferidos contra uma implementação própria |
| Avaliação | Qini do `causalml` e a verdade da simulação | local | o que se veria num teste real contra o que é |
| Testes | pytest (7) e uma campanha de ponta a ponta | CI | o oráculo nunca perde |

## Problema

- O [lead scoring](https://github.com/amaral-code/lead-scoring-ml) (projeto 14) responde **quem vai comprar**. Por isso manda ligar para quem pediu demonstração, que compraria de qualquer jeito.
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
2. **Com a capacidade fixa em 30%, usar o lead score hoje.** Ele empata com o uplift e já existe (projeto 14).
3. **Sortear uma parte das ligações todo trimestre** até juntar de 20 mil a 40 mil leads. Só então trocar o lead score pelo uplift, e comprovar a troca num teste sorteado.
4. **Nunca medir efeito de ligação comparando quem recebeu com quem não recebeu.**

## Falhas e achados

| O que aconteceu | Como apareceu | O que mudou |
| --- | --- | --- |
| A Qini não separa os modelos com 4 mil leads de teste | intervalo de 95% em 100 campanhas | recomendação: juntar de 20 mil a 40 mil leads sorteados antes de trocar |
| Sem sorteio, a comparação ingênua dá +8,0 pontos para +2,3 reais | cenário observacional | [explicação para o time de vendas](docs/correlacao-e-causalidade.md) |
| A Qini sem sorteio elege o lead score (0,124 contra 0,024) | cenário observacional | ficou no resultado de propósito |
| O grupo "não perturbe" saiu com 50 leads | regra fixada antes de olhar | está nos limites |
| O README chamava o lead scoring de projeto 03 | conferência dos links da série, 11/12/2026 | é o 14; corrigido aqui e no protocolo |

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

Decisões: [docs/decisoes.md](docs/decisoes.md). Levar para a vida real: [docs/runbook.md](docs/runbook.md).

## CI/CD

| Workflow | Quando | O que faz |
| --- | --- | --- |
| ci | push e pull request | ruff, 7 testes e uma campanha de ponta a ponta |
| release | tag `v*` | testa de novo e publica os resultados das 100 campanhas, as imagens e os documentos |
| Dependabot | todo mês | actions e pip |

## Licença

MIT
