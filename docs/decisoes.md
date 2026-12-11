# Decisões

O [protocolo](protocolo.md) foi commitado antes do primeiro modelo, e as [premissas](premissas.md) do efeito antes da
campanha. Este arquivo junta o que foi decidido, as alternativas e o custo de cada escolha.

## O que foi decidido

| Decisão | Motivo |
| --- | --- |
| Efeito da ligação plantado, com 3 grupos (persuadíveis, "já ia comprar", "não perturbe") | só a simulação sabe o efeito de cada lead; dá para medir se o método o encontra |
| 100 campanhas sorteadas, 50% treino e 50% teste | um número de uma campanha só seria sorte |
| T-learner e X-learner do `causalml`, com aprendiz escolhido pela Qini na validação | métodos padrão de uplift; o teste é olhado uma vez |
| Comparar com o modelo de resposta (lead score) | é o que o time já usa ([projeto 14](https://github.com/amaral-code/lead-scoring-ml)) |
| Ligar para 30% | a capacidade dos SDRs |
| Medir também sem sorteio | mostrar com número por que "quem recebeu ligação comprou mais" engana |

## Alternativas e custo

| Pergunta | Escolhido | Alternativas | O que custou a escolha |
| --- | --- | --- | --- |
| Método de uplift | T-learner e X-learner | S-learner; árvore de uplift (CausalTree); DR-learner; transformação de classe | O S-learner tende a ignorar o tratamento quando ele pesa pouco. Árvores de uplift não foram testadas: a conclusão (empate com 8 mil leads) vale para T e X |
| Aprendiz | logística ou LightGBM, pela validação | só LightGBM; floresta | A escolha saiu quase cara ou coroa (51 × 49 no T). No estudo de tamanho, o LightGBM ficou fixo |
| Avaliação | vendas a mais de verdade e Qini | só Qini; AUUC; uplift no topo | A Qini, que é o que se teria na vida real, não separa nada com 4.000 leads de teste |
| Sem sorteio | peso pelo inverso da propensão | pareamento; regressão com controle; dupla robustez | A correção funcionou (+2,2 contra +2,3 real) porque não há confusão escondida. Na vida real, não há garantia |
| Valor da venda | primeiro ano com 70% de margem (R$ 18.301) | LTV inteiro; receita bruta | Conservador: o ganho real de uma venda é maior, e ligar para mais gente valeria ainda mais |

## Desvios

Registrados no [protocolo](protocolo.md#desvios), na ordem em que aconteceram:

1. Estudo de tamanho com LightGBM fixo e 30 repetições, para caber no tempo.
2. O vencedor da validação é retreinado no treino inteiro antes do teste.
3. O grupo "não perturbe" saiu com 50 leads (0,6%), e o efeito negativo quase não pesa.
4. A Qini sem sorteio ficou no resultado de propósito, para mostrar que ela elege o modelo errado.
5. **O README e o protocolo chamavam o lead scoring de projeto 03.** É o 14; o 03 é a migração do CRM. Corrigido em
   11/12/2026.
