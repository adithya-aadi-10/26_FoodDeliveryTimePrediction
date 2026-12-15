# Evaluation and operations recommendations

The [full metrics](metrics.json) cover the original synthetic split. At 75,000 test orders XGBoost reduced MAE from 9.197 to 2.445 minutes. 89.76% of estimates were within five minutes. The 90th percentile absolute error was 5.03 minutes.

| Condition | MAE (min) | More than 10 min late | Window coverage |
|---|---:|---:|---:|
| Normal | 2.445 | 0.09% | 79.99% |
| Festival | 2.485 | 0.12% | 79.36% |
| Kitchen backlog | 3.778 | 5.21% | 61.68% |
| Rider shortage | 4.397 | 10.03% | 62.08% |
| Both | 6.032 | 18.50% | 46.84% |

The final three rows reuse festival predictions. Seed 2027 adds unseen gamma waits averaging four minutes for workloads of three or more and exponential waits averaging six minutes in high traffic. These assumptions measure vulnerability. The simulator cannot estimate how often such events occur.

## Actions for operations

1. Track preparation estimates against actual ready times and flag stale kitchen estimates. Shuffling distance increased MAE by 8.29 minutes, preparation by 2.87, vehicle by 2.06 and traffic by 1.62. These are model dependencies. See [importance](feature_importance.csv).
2. Monitor the fraction of orders over ten minutes late by traffic and workload. Festival orders with eight active deliveries had 3.41 minutes MAE across only 244 examples. Investigate dispatch capacity before changing batching policy. See [segments](segment_errors.csv).
3. During disruptions, show a warning when recent completed-order coverage falls below target. Validate any revised range on a later period. The current split-conformal estimate uses rank ceil(0.8 × (n+1)) of 25,000 absolute calibration errors, producing a fixed radius of 3.92 minutes. Temporal shifts undermine exchangeability.
4. Prioritize queue and assignment telemetry over more model tuning. With identical fitting rows the last-20 rider feature changed validation MAE from 2.4506 to 2.4514. Its value remains unproven.

## Development-only experiment

On a separate 40,000/10,000 chronological split within training, original inputs scored 6.960 MAE under simulated demand pressure. Adding kitchen backlog, pickup distance and supply information scored 4.002. Combining predicted stages as max(kitchen, pickup) + route scored 3.699. The synthetic mechanism explicitly uses these inputs and this formula, giving the stage model a structural advantage. Validate with independently observed stage timestamps before promotion.

Research background includes [order fulfillment forecasting](https://www.kdd.org/kdd2020/accepted-papers/view/order-fulfillment-cycle-time-estimation-for-on-demand-food-delivery.html) and [conformal quantile regression](https://arxiv.org/abs/1905.03222). This implementation uses absolute-residual calibration with a constant width.
