# Uplift modeling for sales calls · NovaTech

[![CI](https://github.com/amaral-code/uplift-modeling-campaigns/actions/workflows/ci.yml/badge.svg)](https://github.com/amaral-code/uplift-modeling-campaigns/actions/workflows/ci.yml) [![Release](https://img.shields.io/github/v/release/amaral-code/uplift-modeling-campaigns)](https://github.com/amaral-code/uplift-modeling-campaigns/releases)

[Português](README.md)

This is project 25 of the series.

## Explain it in 1 minute

1. **Problem:** a lead score says who will buy, so it sends reps to call people who would buy anyway. The right question is who buys **because of** the call.
2. **Decision:**
   - a planted, known effect, across 100 randomized campaigns;
   - causalml's T- and X-learners against the lead score;
   - calls go to the 30% of leads the SDRs can handle.
3. **Engineering:**
   - the protocol and the assumptions were committed before any model;
   - two evaluations: simulated truth, and the Qini a real test would show;
   - test sizes from 2k to 40k leads;
   - the same design without randomization.
4. **Proof:**
   - At 8k leads, uplift and the lead score tie.
   - At 40k, uplift reaches 73% of the oracle and the lead score stays at 63%.
   - Without randomization, the naive comparison shows the effect 3.5 times too large.
5. **What went wrong:**
   - Qini cannot separate any model with 4k test leads, and without randomization it picks the wrong model.
   - The "do not disturb" group ended up with only 50 leads.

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

Decisions: [docs/decisoes.md](docs/decisoes.md). Runbook: [docs/runbook.md](docs/runbook.md).

## License

MIT
