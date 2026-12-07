# Ring of Fire weekly anomaly scan

Latest week: 2026-11-30 to 2026-12-07 (UTC, end exclusive).
Models fit on the training + validation span. `flag` = q <= FDR within the week.
Recent days are preliminary: USGS adds and revises events for weeks.

Validation verdict: activity: calibrated, mainshocks: calibrated. See `../validation/by_test.csv`.

## activity

| region | observed | expected | p_high | p_low | q_high | q_low | flag | max_mag |
|---|---|---|---|---|---|---|---|---|
| alaska_aleutians | 37 | 3.26 | 0.00442 | 0.996 | 0.15 | 1 |  | 7.4 |
| kamchatka_kurils | 9 | 5.28 | 0.0775 | 0.934 | 0.878 | 1 |  | 5.2 |
| mexico | 3 | 1.95 | 0.254 | 0.861 | 1 | 1 |  | 6.8 |
| northern_andes | 2 | 1.3 | 0.342 | 0.856 | 1 | 1 |  | 4.6 |
| central_america | 3 | 2.29 | 0.378 | 0.791 | 1 | 1 |  | 5 |
| indonesia | 15 | 16.6 | 0.473 | 0.594 | 1 | 1 |  | 5.6 |
| peru | 2 | 1.99 | 0.498 | 0.726 | 1 | 1 |  | 4.7 |
| new_zealand | 1 | 1.26 | 0.526 | 0.777 | 1 | 1 |  | 4.6 |
| png_solomons | 8 | 10.9 | 0.549 | 0.532 | 1 | 1 |  | 5.6 |
| tonga_kermadec | 14 | 16.9 | 0.578 | 0.492 | 1 | 1 |  | 6.4 |
| vanuatu_fiji | 5 | 7.83 | 0.591 | 0.537 | 1 | 1 |  | 5.3 |
| chile | 3 | 5.91 | 0.777 | 0.372 | 1 | 1 |  | 4.7 |
| izu_bonin_marianas | 1 | 5.35 | 0.957 | 0.14 | 1 | 0.955 |  | 4.9 |
| japan | 1 | 8.5 | 0.964 | 0.118 | 1 | 0.955 |  | 4.5 |
| taiwan_philippines | 1 | 7.48 | 0.985 | 0.06 | 1 | 0.878 |  | 4.6 |
| cascadia | 0 | 0.567 | 1 | 0.687 | 1 | 1 |  |  |
| california_baja | 0 | 0.223 | 1 | 0.867 | 1 | 1 |  |  |

## mainshocks

| region | observed | expected | p_high | p_low | q_high | q_low | flag | max_mag |
|---|---|---|---|---|---|---|---|---|
| alaska_aleutians | 6 | 1.44 | 0.00361 | 0.999 | 0.123 | 1 |  | 7.4 |
| mexico | 3 | 1.02 | 0.0846 | 0.98 | 1 | 1 |  | 6.8 |
| kamchatka_kurils | 4 | 1.8 | 0.108 | 0.964 | 1 | 1 |  | 5.2 |
| png_solomons | 6 | 3.38 | 0.127 | 0.944 | 1 | 1 |  | 5.6 |
| central_america | 2 | 1.06 | 0.286 | 0.908 | 1 | 1 |  | 5 |
| vanuatu_fiji | 3 | 1.97 | 0.314 | 0.863 | 1 | 1 |  | 5.3 |
| peru | 2 | 1.25 | 0.355 | 0.869 | 1 | 1 |  | 4.7 |
| indonesia | 8 | 6.76 | 0.365 | 0.76 | 1 | 1 |  | 5.6 |
| northern_andes | 1 | 0.893 | 0.59 | 0.775 | 1 | 1 |  | 4.5 |
| tonga_kermadec | 5 | 5.58 | 0.655 | 0.515 | 1 | 1 |  | 6.4 |
| chile | 2 | 2.43 | 0.699 | 0.561 | 1 | 1 |  | 4.7 |
| izu_bonin_marianas | 1 | 2.41 | 0.91 | 0.306 | 1 | 1 |  | 4.9 |
| japan | 1 | 2.43 | 0.912 | 0.301 | 1 | 1 |  | 4.5 |
| taiwan_philippines | 1 | 2.79 | 0.939 | 0.232 | 1 | 1 |  | 4.6 |
| new_zealand | 0 | 0.552 | 1 | 0.576 | 1 | 1 |  |  |
| cascadia | 0 | 0.307 | 1 | 0.736 | 1 | 1 |  |  |
| california_baja | 0 | 0.111 | 1 | 0.895 | 1 | 1 |  |  |

## All flagged region-weeks in the test period

| window_start | test | region | observed | expected | p_high | p_low | q_high | q_low | flag | max_mag |
|---|---|---|---|---|---|---|---|---|---|---|
| 2026-06-08 | activity | taiwan_philippines | 103 | 7.48 | 0.000738 | 0.999 | 0.0251 | 1 | excess | 6.5 |
| 2026-07-13 | activity | mexico | 55 | 1.95 | 0.000737 | 0.999 | 0.0251 | 1 | excess | 7.3 |
| 2026-09-14 | activity | northern_andes | 17 | 1.3 | 0.000737 | 0.999 | 0.0251 | 1 | excess | 4.9 |
| 2026-10-05 | activity | central_america | 93 | 2.29 | 2e-30 | 1 | 6.81e-29 | 1 | excess | 7.7 |
| 2026-07-27 | mainshocks | tonga_kermadec | 20 | 5.58 | 1.81e-06 | 1 | 6.15e-05 | 1 | excess | 5.9 |
| 2026-10-05 | mainshocks | central_america | 9 | 1.06 | 1.8e-06 | 1 | 6.12e-05 | 1 | excess | 7.7 |
