# Does the answerer handle an alike set of fitting animals differently from an unalike one? (Gemma 3 27B)

Rules: the header of scripts/s140_sceptic.py, `--step alike`. 341 pauses with 2 to 6 animals still fitting, from 85 games; median likeness 0.839.

| Half | Pauses | Games | Average turn | Share of fitting animals it says yes to | Ruled-out animals it says yes to, per pause |
|---|---|---|---|---|---|
| alike (at or above the median) | 172 | 49 | 12.8 | 0.21 | 2.18 |
| unalike (below it) | 169 | 49 | 10.6 | 0.07 | 0.83 |

Alike minus unalike, share of fitting animals accepted: +0.14 (+0.08 to +0.27).

Alike minus unalike, ruled-out animals accepted per pause: +1.35 (+0.55 to +2.48).
