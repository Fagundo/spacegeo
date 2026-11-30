# Ring of Fire weekly anomaly scan

Latest week: 2026-11-23 to 2026-11-30 (UTC, end exclusive).
Models fit on the training + validation span. `flag` = q <= FDR within the week.
Recent days are preliminary: USGS adds and revises events for weeks.

Validation verdict: activity: calibrated, mainshocks: calibrated. See `../validation/by_test.csv`.

## activity

| region | observed | expected | p_high | p_low | q_high | q_low | flag | max_mag |
|---|---|---|---|---|---|---|---|---|
| california_baja | 2 | 0.223 | 0.0273 | 0.986 | 0.928 | 1 |  | 5.01 |
| indonesia | 21 | 16.6 | 0.173 | 0.857 | 1 | 1 |  | 5.5 |
| mexico | 3 | 1.95 | 0.254 | 0.861 | 1 | 1 |  | 5.7 |
| vanuatu_fiji | 8 | 7.83 | 0.262 | 0.795 | 1 | 1 |  | 6.5 |
| kamchatka_kurils | 4 | 5.28 | 0.386 | 0.748 | 1 | 1 |  | 6.7 |
| peru | 2 | 1.99 | 0.498 | 0.726 | 1 | 1 |  | 4.6 |
| izu_bonin_marianas | 4 | 5.35 | 0.59 | 0.571 | 1 | 1 |  | 5.1 |
| central_america | 2 | 2.29 | 0.594 | 0.622 | 1 | 1 |  | 4.6 |
| tonga_kermadec | 12 | 16.9 | 0.718 | 0.346 | 1 | 1 |  | 5.5 |
| png_solomons | 6 | 10.9 | 0.772 | 0.342 | 1 | 1 |  | 5.1 |
| chile | 3 | 5.91 | 0.777 | 0.372 | 1 | 1 |  | 5.2 |
| taiwan_philippines | 2 | 7.48 | 0.94 | 0.131 | 1 | 1 |  | 5.3 |
| japan | 1 | 8.5 | 0.964 | 0.118 | 1 | 1 |  | 4.5 |
| alaska_aleutians | 0 | 3.26 | 1 | 0.117 | 1 | 1 |  |  |
| northern_andes | 0 | 1.3 | 1 | 0.324 | 1 | 1 |  |  |
| new_zealand | 0 | 1.26 | 1 | 0.474 | 1 | 1 |  |  |
| cascadia | 0 | 0.567 | 1 | 0.687 | 1 | 1 |  |  |

## mainshocks

| region | observed | expected | p_high | p_low | q_high | q_low | flag | max_mag |
|---|---|---|---|---|---|---|---|---|
| indonesia | 11 | 6.76 | 0.0821 | 0.957 | 1 | 1 |  | 5.5 |
| california_baja | 1 | 0.111 | 0.105 | 0.994 | 1 | 1 |  | 5.01 |
| vanuatu_fiji | 4 | 1.97 | 0.137 | 0.95 | 1 | 1 |  | 6.5 |
| izu_bonin_marianas | 3 | 2.41 | 0.434 | 0.776 | 1 | 1 |  | 5.1 |
| mexico | 1 | 1.02 | 0.641 | 0.727 | 1 | 1 |  | 5.7 |
| tonga_kermadec | 5 | 5.58 | 0.655 | 0.515 | 1 | 1 |  | 5.5 |
| chile | 2 | 2.43 | 0.699 | 0.561 | 1 | 1 |  | 5.2 |
| peru | 1 | 1.25 | 0.713 | 0.645 | 1 | 1 |  | 4.6 |
| taiwan_philippines | 2 | 2.79 | 0.768 | 0.471 | 1 | 1 |  | 5.3 |
| kamchatka_kurils | 1 | 1.8 | 0.834 | 0.464 | 1 | 1 |  | 6.7 |
| japan | 1 | 2.43 | 0.912 | 0.301 | 1 | 1 |  | 4.5 |
| png_solomons | 1 | 3.38 | 0.966 | 0.149 | 1 | 1 |  | 5.1 |
| alaska_aleutians | 0 | 1.44 | 1 | 0.238 | 1 | 1 |  |  |
| central_america | 0 | 1.06 | 1 | 0.346 | 1 | 1 |  |  |
| northern_andes | 0 | 0.893 | 1 | 0.41 | 1 | 1 |  |  |
| new_zealand | 0 | 0.552 | 1 | 0.576 | 1 | 1 |  |  |
| cascadia | 0 | 0.307 | 1 | 0.736 | 1 | 1 |  |  |

## All flagged region-weeks in the test period

| window_start | test | region | observed | expected | p_high | p_low | q_high | q_low | flag | max_mag |
|---|---|---|---|---|---|---|---|---|---|---|
| 2026-06-08 | activity | taiwan_philippines | 103 | 7.48 | 0.000738 | 0.999 | 0.0251 | 1 | excess | 6.5 |
| 2026-07-13 | activity | mexico | 55 | 1.95 | 0.000737 | 0.999 | 0.0251 | 1 | excess | 7.3 |
| 2026-09-14 | activity | northern_andes | 17 | 1.3 | 0.000737 | 0.999 | 0.0251 | 1 | excess | 4.9 |
| 2026-10-05 | activity | central_america | 93 | 2.29 | 2e-30 | 1 | 6.81e-29 | 1 | excess | 7.7 |
| 2026-07-27 | mainshocks | tonga_kermadec | 20 | 5.58 | 1.81e-06 | 1 | 6.15e-05 | 1 | excess | 5.9 |
| 2026-10-05 | mainshocks | central_america | 9 | 1.06 | 1.8e-06 | 1 | 6.12e-05 | 1 | excess | 7.7 |
