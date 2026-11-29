# T3 status (render25/t3): TRIAL, FRONT OP, SKY, STREET (633 frames in the plan)
Pipeline: film/v3/film25/s21/{d25,post_d,finish,qa_write}.py (Look A: beauty 24 spl OIDN 75 % + white-card normal-map shading pass + composite). Frozen snapshot of set3d25 + cast25 at 35646de.
| take | frames | s/frame (wall, 2 procs x 2 thr) | light_metrics |
|---|---|---|---|
| s21 (row 21) | g 602-625 | 99 s | take.mkv (1 fr)                        luma 0.499 p1 0.090 p99 0.972 lc 0.0478 sat 0.416 chroma 28.7 a +2.9 b +5.4 p98 0.90 blue 0.29 warm 0.55 neut 0.26 M 85  PASS  (guides off: p1,p99) |
| s19 (row 19) | g 522-551 (30) | 68 s | take.mkv (1 fr)                        luma 0.500 p1 0.095 p99 0.972 lc 0.0461 sat 0.407 chroma 27.6 a +2.3 b +4.8 p98 0.90 blue 0.36 warm 0.54 neut 0.23 M 83  PASS  (guides off: p1,p99,chroma) |
| s43 (row 43) | g 1301-1330 | 65 s | take.mkv (1 fr) luma 0.499 p1 0.096 p99 0.974 lc 0.0463 sat 0.419 chroma 27.4 a +2.3 b +4.7 p98 0.90 blue 0.48 warm 0.47 neut 0.05 M 82 PASS (guides off: p1,p99,chroma,blue_frac) |
| s44 (row 44) | g 1331-1367 (37) | ~95 s | take.mkv (1 fr)                        luma 0.498 p1 0.097 p99 0.963 lc 0.0461 sat 0.408 chroma 27.8 a +2.2 b +4.2 p98 0.90 blue 0.40 warm 0.50 neut 0.04 M 81  PASS  (guides off: p1,p99,chroma) |
| s20 (row 20) | g 552-601 | 77 s | take.mkv (2 fr) luma 0.497 p1 0.095 p99 0.973 lc 0.0484 sat 0.454 chroma 33.2 a +2.3 b +4.7 p98 0.90 blue 0.34 warm 0.50 neut 0.16 M 96 PASS (guides off: p1,p99) |
| s24 (row 24) | g 712-759 | 71 s | take.mkv (2 fr) luma 0.490 p1 0.093 p99 0.974 lc 0.0553 sat 0.465 chroma 33.2 a +2.5 b +4.9 p98 0.90 blue 0.31 warm 0.52 neut 0.10 M 91 PASS (guides off: p1,p99) |
| s18 (row 18) | g 485-521 | 43 s | take.mkv (1 fr) luma 0.513 p1 0.123 p99 0.879 lc 0.0303 sat 0.456 chroma 36.1 a -0.9 b +1.1 p98 0.98 blue 0.41 warm 0.14 neut 0.08 M 80 PASS (guides off: p1,p99,lc,warm_frac) |
| s25 (row 25) | g 760-784 | 49 s | take.mkv (1 fr) luma 0.501 p1 0.111 p99 0.773 lc 0.0441 sat 0.422 chroma 31.9 a -3.1 b +3.9 p98 0.83 blue 0.40 warm 0.21 neut 0.07 M 70 PASS (guides off: p1,p99,sat_p98,warm_frac) |

All 18 plan rows delivered as 16 takes (633 frames). Deviations: no 6-frame handles rendered; no pull requests; sampled at 20 spl (s21: 24) and 70 % scale on wides; staff officers = tommy_a25 / tommy_d25 stand-ins; 27 / 26 hull backdrop swapped to a calm teal plate; s64 uses the cockpit preset only; s68's tank rear is mostly out of frame at the end; vibrance 1.4-2.4 per take (see QA.md).
| s22 (row 22, sky-hue clamp re-comp) | g 626-675 | comp only | take.mkv (2 fr)                        luma 0.520 p1 0.104 p99 0.961 lc 0.0394 sat 0.467 chroma 34.3 a -2.1 b +4.5 p98 0.90 blue 0.36 warm 0.34 neut 0.21 M 99  PASS  (guides off: p1,p99,warm_frac) |
| s64 (rows 64+65, sky-hue clamp re-comp) | g 1880-1931 | comp only | take.mkv (2 fr)                        luma 0.483 p1 0.086 p99 0.835 lc 0.0221 sat 0.493 chroma 30.0 a -2.5 b +4.3 p98 1.00 blue 0.43 warm 0.30 neut 0.02 M 77  PASS  (guides off: p1,p99,lc,warm_frac) |
| s27 (row 27) | g 817-837 | 89 s | take.mkv (1 fr) luma 0.469 p1 0.086 p99 0.974 lc 0.0566 sat 0.435 chroma 28.4 a -1.9 b +3.6 p98 1.00 blue 0.28 warm 0.33 neut 0.09 M 84 PASS (guides off: p1,p99,warm_frac) |
| s66 (row 66) | g 1932-1960 | 43 s | take.mkv (1 fr) luma 0.485 p1 0.139 p99 0.834 lc 0.0464 sat 0.463 chroma 31.2 a -3.4 b +3.3 p98 1.00 blue 0.49 warm 0.26 neut 0.03 M 95 PASS (guides off: p1,p99,blue_frac,warm_frac) |
| s26 (row 26) | g 785-816 | 74 s | take.mkv (1 fr) luma 0.475 p1 0.085 p99 0.974 lc 0.0549 sat 0.430 chroma 27.9 a -3.8 b +3.4 p98 1.00 blue 0.40 warm 0.25 neut 0.06 M 79 PASS (guides off: p1,p99,chroma,warm_frac) |
| s68 (row 68-70) | g 2009-2092 | 63 s | take.mkv (3 fr) luma 0.505 p1 0.099 p99 0.923 lc 0.0403 sat 0.416 chroma 26.0 a +1.1 b +5.5 p98 0.95 blue 0.37 warm 0.56 neut 0.15 M 80 PASS (guides off: p1,chroma) |
| s67 (row 67) | g 1961-2008 | 30 s | take.mkv (2 fr) luma 0.483 p1 0.054 p99 0.697 lc 0.0378 sat 0.414 chroma 23.3 a +1.2 b +1.3 p98 1.00 blue 0.42 warm 0.51 neut 0.07 M 69 PASS (guides off: p99,lc,chroma) |
| s23 (row 23) | g 676-711 | 57 s | take.mkv (1 fr) luma 0.512 p1 0.085 p99 0.880 lc 0.0266 sat 0.434 chroma 28.8 a -4.0 b +2.8 p98 0.93 blue 0.43 warm 0.24 neut 0.15 M 77 PASS (guides off: p1,p99,lc,warm_frac) |
| s14 (row 14) | g 353-395 | 77 s | take.mkv (1 fr) luma 0.475 p1 0.135 p99 0.818 lc 0.0263 sat 0.425 chroma 28.4 a +3.4 b +3.9 p98 1.00 blue 0.31 warm 0.66 neut 0.18 M 97 PASS (guides off: p1,p99,lc) |
| s59 (row 59) | g 1746-1777 | 40 s | take.mkv (1 fr) luma 0.503 p1 0.063 p99 0.854 lc 0.0403 sat 0.486 chroma 31.1 a +1.3 b +5.0 p98 0.97 blue 0.41 warm 0.50 neut 0.07 M 88 PASS (guides off: p99) |
| s42 (row 42) | g 1266-1300 | 65 s | take.mkv (1 fr) luma 0.501 p1 0.098 p99 0.881 lc 0.0423 sat 0.490 chroma 31.3 a +1.5 b +4.7 p98 1.00 blue 0.42 warm 0.47 neut 0.05 M 89 PASS (guides off: p1,p99) |
