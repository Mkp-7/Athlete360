# Sleep, workload and next-day readiness in women's soccer

## Study design

Does sleeping longer than usual precede higher self-reported readiness? We paired each SoccerMon entry with the next calendar day, excluding missing outcomes or predictors. Linear regression included athlete fixed effects, sleep centered on each athlete's complete-case mean, current readiness and same-day load. Standard errors were clustered by athlete.

## Results

Across 14,610 paired days from 50 athletes, an additional hour of reported sleep corresponded to −0.030 readiness points (95% interval −0.062 to +0.002). The interval includes zero. Current readiness may already reflect sleep, so this estimate concerns residual next-day variation. Scheduling, selective reporting and measurement error limit interpretation. Causation cannot be inferred.

## Forecast audit

Models use complete end-of-day inputs through 24 December 2020 and score available 2021 outcomes across both squads. Generalization to new teams remains untested.

| Target | Model | Error | Baseline error |
|---|---|---:|---:|
| Next-day readiness | Random forest | 0.692 | 0.731 |
| Next-day fatigue | Random forest | 0.368 | 0.357 |
| Injury report within seven days | Logistic regression | 0.0172 | 0.0052 |

The first two rows compare mean absolute error against carrying today's score forward. The third compares Brier score against training prevalence. Lower is better. Only readiness improved. Injury windows overlap and absence of a report counts as zero. These results cannot guide individual clinical decisions.

## Measurement notes

- Readiness runs from 1 to 10. Sleep is in hours. Other wellness items use original 1–5 coding. Rolling means exclude today and require seven entries in 28 days. Review thresholds are illustrative.
- Load equals perceived exertion times minutes. Monotony divides mean daily load by sample standard deviation over seven days. Strain multiplies weekly load by monotony. Undefined ratios remain missing.
- GPS uses one median speed per recorded second and approximate local coordinates. Smoothing and missing seconds affect distances and effort counts. The six same-day tracks are a convenience sample.
- REST is a separate cohort. Repeated observations are dependent. Review short sleep intervals before interpreting the descriptive plots.

See [source attribution](../README.md#attribution) and build.py for calculations.
