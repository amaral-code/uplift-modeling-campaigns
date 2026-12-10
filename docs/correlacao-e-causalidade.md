# Para o time de vendas: "quem recebeu ligação comprou mais" não quer dizer que a ligação vendeu

## O que parece

Num dos trimestres simulados, sem sorteio, os vendedores ligam para os leads que parecem mais quentes, e ligam para 30% deles. No fim:

- **quem recebeu ligação comprou 14,2%;**
- **quem não recebeu comprou 5,5%.**

A conclusão natural é que a ligação aumenta a venda em 8 a 9 pontos.

## O que é

Nesta simulação, o efeito verdadeiro da ligação é conhecido: **+2,3 pontos em média**. A comparação acima exagera **3,5 vezes**, em média sobre 100 trimestres simulados (+8,0 contra +2,3).

O motivo é que os vendedores escolheram ligar para quem já ia comprar mais. A diferença de 8 pontos mistura duas coisas:

1. **o efeito da ligação** (+2,3);
2. **a diferença entre os leads escolhidos e os outros,** que já existia antes de qualquer ligação.

Isso é correlação: ligar e comprar andam juntos. Causalidade é o quanto a ligação **muda** a compra.

## Como separar as duas coisas

1. **Sortear.** Sorteando quem recebe ligação, os dois grupos ficam iguais em tudo, menos na ligação, e a diferença entre eles é o efeito. Foi o que se fez nas 100 campanhas deste projeto.
2. **Sem sorteio, corrigir pela chance de ter recebido a ligação.** Cada lead pesa pelo inverso da chance que tinha de receber a ligação. Aqui a correção voltou de +8,0 para **+2,2**, perto do real. Mas ela só funciona se **tudo** o que levou o vendedor a ligar estiver nos dados. Aqui está, porque eu montei assim. Na vida real, o vendedor usa o que ouviu numa conversa, e isso não está no CRM.

## O que muda na prática

- **Lead score responde "quem vai comprar".** Ele manda ligar para quem pediu demonstração: 33% das ligações vão para quem compraria de qualquer jeito.
- **Uplift responde "quem compra por causa da ligação".** Ele gasta 12% a 16% das ligações com esses leads.
- **Medir uplift exige teste sorteado, e grande.** Com 8.000 leads, os modelos de uplift ainda não vencem o lead score. Com 20 mil a 40 mil, vencem por 8% a 17%.
- **Avaliar um modelo de uplift com dados sem sorteio engana.** A curva Qini calculada nesses dados deu a nota mais alta ao lead score (0,124 contra 0,024 do T-learner), embora os dois tragam quase as mesmas vendas a mais de verdade.
