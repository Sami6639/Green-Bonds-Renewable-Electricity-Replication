# Model specifications

## Primary outcome

Renewable electricity share:

`RES_it = 100 × REG_it / TEG_it`

where `REG` is renewable generation and `TEG` is total generation.

## Primary financing exposure

Green-bond intensity:

`GBI_it = 100 × green-bond issuance / nominal GDP`

with issuance and GDP expressed in consistent US-dollar units.

## Baseline two-way fixed-effects model

`RES_it = alpha_i + lambda_t + beta_k GBI_i,t-k + gamma' Z_it + error_it`

for `k = 0, 1, 2`.

`Z_it` contains:

- annual real GDP growth; and
- growth in total electricity generation.

Country and year fixed effects are included.

## Sample convention

- `t`: 2014–2024
- `t-1`: 2014–2024, using 2013 financing for the first lagged observation
- `t-2`: 2014–2024, using 2012 financing to construct the two-year lag for 2014

All three primary horizon-specific models therefore use the same 154 country-year observations. Pre-sample issuance history is used only to construct lagged exposures and does not alter the estimation sample.

## Inference

Conventional country-clustered standard errors are reported for the main models.

Because there are only 14 country clusters, the replication helper also implements restricted wild-cluster bootstrap-t inference using Webb six-point weights.

The manuscript treats the three horizon-specific primary coefficients as one inferential family and reports a Holm family-wise multiplicity sensitivity.

## Heterogeneity

G7–E7 heterogeneity is evaluated with:

`GBI_i,t-k × E7_i`.

The level effect of `E7_i` is absorbed by country fixed effects.

## Robustness boundaries

Reported sensitivity checks include:

- 2006–2024 extended window;
- renewable generation excluding bioenergy;
- `ln(1 + green-bond issuance)` as alternative exposure;
- log renewable generation;
- renewable-generation log growth;
- first-difference specifications; and
- leave-one-country-out point-estimate checks.

All results are interpreted as associations, not causal effects.
