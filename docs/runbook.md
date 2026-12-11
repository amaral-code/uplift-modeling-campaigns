# Runbook

## Rodar

```bash
pytest -q                          # 7 testes
python -m uplift.experimento       # 100 + 100 campanhas e 4 tamanhos de teste (cerca de 5 min)
python -m uplift.graficos          # imagens/
```

## Levar para a NovaTech de verdade

1. **Sortear uma parte das ligações todo trimestre.** Por exemplo, 10% dos leads que o lead score mandaria ligar ficam
   sem ligação, e 10% dos que ele não mandaria recebem ligação.
2. **Guardar o sorteio no CRM,** junto do lead: quem foi sorteado, para qual grupo e quando.
3. **Medir só com os sorteados.** Comparar quem recebeu com quem não recebeu, fora do sorteio, mostrou um efeito 3,5
   vezes maior que o real.
4. **Trocar o lead score pelo uplift só com 20 mil a 40 mil leads sorteados,** e confirmar a troca num teste sorteado
   novo.

## Algo mudou

| Sintoma | O que fazer |
| --- | --- |
| `test_t_learner_do_causalml_e_a_diferenca_de_dois_modelos` falhou | o `causalml` mudou; confira a versão antes de atualizar os números |
| Os números do README mudaram ao refazer | o gerador ou as premissas mudaram; refaça as 100 campanhas e atualize tudo junto |
| Alguém mostra "quem recebeu ligação comprou mais" | aponte [correlacao-e-causalidade.md](correlacao-e-causalidade.md) |
