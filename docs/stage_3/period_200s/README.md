# Next pilot: 200 s PI

| Setting | Planned value |
|---|---:|
| Mode | PI |
| Kp | 20 PWM/°C |
| Ki | 0.5 PWM/(°C s) |
| Mean Ta | 40 °C |
| Amplitude Tb | 15 °C |
| Period | 200 s |
| Room-temperature input | 23.5 °C (previous estimate) |

The previous 100 s, Tb=16 °C run reached 55.998871 °C. Reduce Tb to 15 °C for a requested 25–55 °C range, giving 1 °C of nominal headroom below the 56 °C stop threshold. Actual overshoot can consume this headroom; the previous gains are starting values, not validated settings at 200 s. Keep all existing interlocks and anti-windup active.

Start with output stopped. Set the values above, press Zero integral, then Start / apply sine settings. Preserve recording through the period/settings transition. Check the first two cycles (400 s) before further tuning. Stop if a limit is reached; retain any interrupted attempt. Do not label startup cycles settled.

![Planned drive](planned_drive.png)

[Planned command samples](planned_drive.csv) contain a static feedforward reference of approximately 3.08–64.65 PWM. This reference is **not** the PI output prediction: the actual PI command depends on measured error and accumulated integral.

The amplitude reduction is a documented revision permitted by the instructions. The earlier 100 s, Tb=16 °C records remain tuning evidence; they are not an equal-drive comparison with Tb=15 °C. For the final common-setting comparison, use the same revised Ta/Tb for feedforward, P-only and PI and repeat the 100 s cases at those revised settings if retained. Keep Ta/Tb fixed when comparing 100, 200 and 300 s, unless further safety evidence requires another documented change.

Save actual gains/settings, all raw records/events, cycle checks, tracking fits and metrics after acquisition. No 200 s measurement or safe-tracking claim is made by this preparation.

Reproduce: `python3 python/analysis/prepare_stage3_200s.py`.

## Acquired result

The [recorded 200 s result](results/README.md) used **Tb=14 °C**, not the original 15 °C plan above. It retains the first three complete cycles at the user’s request and documents startup in cycle 1. See the attempt log for the earlier 16 °C cutoff trials.
