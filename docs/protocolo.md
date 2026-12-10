# Protocolo do projeto 25

Escrito e commitado **antes** de treinar qualquer modelo. O que mudar depois vai para **Desvios**, no fim, com o motivo.

## Pergunta

A NovaTech tem pré-vendedores (SDRs) para ligar a uma parte dos leads. **Para quem ligar, para vender mais do que venderia sem ligar?**

Não é "quem vai comprar": um lead que pediu demonstração compra com ou sem ligação. Ligar para ele gasta a ligação e não muda nada. O que importa é o **efeito** da ligação em cada lead, o uplift: a chance de comprar se ligar menos a chance se não ligar.

## Por que simular

Nunca se observa o mesmo lead com e sem ligação. Na vida real, o uplift de cada um é desconhecido, e só se avalia o modelo por médias de grupos num teste aleatório.

Aqui o efeito é **plantado** ([premissas](premissas.md)). Isso permite duas avaliações:

1. **A de verdade,** com o efeito real de cada lead, que só a simulação permite.
2. **A que se faria na vida real,** com a curva Qini num teste aleatório.

Comparar as duas diz o quanto confiar na segunda.

## Campanha

- **Leads:** os 8.000 do gerador, com as features que o CRM tem no dia da entrada: setor, porte, cargo, UF, canal, páginas vistas, e-mails abertos, webinar, pediu demo.
- **Sorteio:** metade recebe a ligação, metade não (grupo de controle). A conversão de cada lead é sorteada da chance dele, com ou sem ligação.
- **Treino e teste:** 50% e 50%, estratificado pelo sorteio. Dentro do treino, 25% são separados para validação, onde se escolhe o modelo.
- **Repetições:** 100 vezes, com sementes diferentes no sorteio, nos desfechos e na divisão. Todo número é a média das 100, com o intervalo de 2,5% a 97,5%.

## Modelos

| Modelo | O que estima |
| --- | --- |
| Aleatório | nada (referência) |
| **Modelo de resposta** | a chance de comprar, como o lead scoring do [projeto 03](https://github.com/amaral-code/lead-scoring-ml). É o que um time de vendas usaria. |
| **T-learner** | um modelo para quem recebeu ligação, outro para quem não recebeu; o uplift é a diferença |
| **X-learner** | T-learner corrigido pelo efeito imputado em cada grupo, pesado pela chance de ter recebido a ligação |
| Oráculo | o uplift verdadeiro (só existe na simulação; é o teto) |

- **Aprendizes de base:** regressão logística ou LightGBM raso (profundidade 3, 200 árvores, taxa 0,05).
- **Regra de escolha,** fixada agora: para T e X, vence o aprendiz com maior **Qini AUC na validação**. O teste só é olhado uma vez por repetição, com o vencedor.
- **Implementação:** a do `causalml`, conferida contra uma implementação própria do T-learner (teste).

## Métricas

No teste, ligando para os **30% de maior pontuação**, que é a capacidade dos SDRs:

- **vendas a mais de verdade:** a soma do uplift real dos escolhidos;
- **Qini AUC** e **uplift nos 30%**, como se veria num teste real;
- **correlação de Spearman** entre a pontuação e o uplift real.

## Dinheiro

| Premissa | Valor |
| --- | --- |
| Valor de uma venda a mais | R$ 26.144 de primeiro ano (média das vendas novas ganhas) × 70% de margem = **R$ 18.301** |
| Custo de uma ligação | SDR a R$ 6.000 por mês com encargos ÷ 500 ligações úteis = **R$ 12** |
| Capacidade | 30% dos leads |

Ganho de uma política = vendas a mais × R$ 18.301 − ligações × R$ 12.

## Correlação não é causalidade: o cenário observacional

Mesmos leads, mas **sem sorteio**: os vendedores ligam para quem parece mais quente (a chance de ligar cresce com a chance de comprar), também 30% dos leads. Mede-se:

1. **A comparação ingênua:** a conversão de quem recebeu ligação menos a de quem não recebeu, contra o efeito médio real.
2. **O T-learner treinado sem sorteio** contra o T-learner treinado com sorteio, nas vendas a mais dos 30% escolhidos.
3. **A correção pela chance de ter recebido a ligação** (peso pelo inverso da propensão), sobre a comparação ingênua.

## Tamanho do teste

O mesmo desenho com 2.000, 8.000, 20.000 e 40.000 leads. Acima de 8.000, os leads são reamostrados com reposição, com desfechos novos. A pergunta é quantos leads o teste precisa para o uplift superar o modelo de resposta.

## Desvios

- **Tamanho do teste: LightGBM fixo e 30 repetições,** em vez da escolha pela validação e de 100 repetições, para caber no tempo. Na campanha principal, a escolha pela validação ficou quase cara ou coroa (T: 51 logística × 49 LightGBM; X: 53 × 47), e os dois aprendizes empatam.
- **O vencedor da validação é retreinado no treino inteiro** (ajuste + validação) antes do teste. O protocolo não dizia.
- **O grupo "não perturbe" saiu pequeno: 50 leads (0,6%).** A regra foi fixada antes de olhar quantos leads ela pegava. Com tão poucos, o efeito negativo quase não pesa no resultado.
- **A Qini no cenário observacional** foi calculada no teste sem sorteio, onde ela não vale. Ficou no resultado de propósito, para mostrar que ela engana.
