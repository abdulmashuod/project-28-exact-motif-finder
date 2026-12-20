# Measured comparisons vs derived bounds

Bounds: lower = n-m+1 (every alignment needs >= 1 comparison), upper = (n-m+1)*m (every alignment compares all m characters).
These tables are supporting evidence only; they do not prove complexity.

| family | n | m | lower bound | min | mean | max | upper bound | mean / upper | within bounds |
|---|---|---|---|---|---|---|---|---|---|
| motif_poor | 50 | 2 | 49 | 56 | 58.8 | 61 | 98 | 0.600 | yes |
| motif_poor | 50 | 4 | 47 | 57 | 59 | 62 | 188 | 0.314 | yes |
| motif_poor | 50 | 8 | 43 | 52 | 56.4 | 63 | 344 | 0.164 | yes |
| motif_poor | 100 | 2 | 99 | 116 | 120 | 127 | 198 | 0.606 | yes |
| motif_poor | 100 | 4 | 97 | 122 | 130.2 | 146 | 388 | 0.336 | yes |
| motif_poor | 100 | 8 | 93 | 122 | 126.2 | 130 | 744 | 0.170 | yes |
| motif_poor | 200 | 2 | 199 | 238 | 241.8 | 253 | 398 | 0.608 | yes |
| motif_poor | 200 | 4 | 197 | 244 | 253.8 | 261 | 788 | 0.322 | yes |
| motif_poor | 200 | 8 | 193 | 246 | 260.6 | 276 | 1544 | 0.169 | yes |
| motif_poor | 400 | 2 | 399 | 473 | 490.2 | 503 | 798 | 0.614 | yes |
| motif_poor | 400 | 4 | 397 | 504 | 532.6 | 554 | 1588 | 0.335 | yes |
| motif_poor | 400 | 8 | 393 | 514 | 521.6 | 528 | 3144 | 0.166 | yes |
| motif_rich | 50 | 2 | 49 | 64 | 67 | 74 | 98 | 0.684 | yes |
| motif_rich | 50 | 4 | 47 | 72 | 85.8 | 98 | 188 | 0.456 | yes |
| motif_rich | 50 | 8 | 43 | 69 | 87.6 | 109 | 344 | 0.255 | yes |
| motif_rich | 100 | 2 | 99 | 133 | 144.2 | 158 | 198 | 0.728 | yes |
| motif_rich | 100 | 4 | 97 | 148 | 187.6 | 242 | 388 | 0.484 | yes |
| motif_rich | 100 | 8 | 93 | 164 | 188.8 | 228 | 744 | 0.254 | yes |
| motif_rich | 200 | 2 | 199 | 268 | 282.2 | 301 | 398 | 0.709 | yes |
| motif_rich | 200 | 4 | 197 | 344 | 357.4 | 383 | 788 | 0.454 | yes |
| motif_rich | 200 | 8 | 193 | 339 | 380.4 | 404 | 1544 | 0.246 | yes |
| motif_rich | 400 | 2 | 399 | 546 | 549 | 556 | 798 | 0.688 | yes |
| motif_rich | 400 | 4 | 397 | 619 | 674.2 | 769 | 1588 | 0.425 | yes |
| motif_rich | 400 | 8 | 393 | 657 | 725.8 | 773 | 3144 | 0.231 | yes |
| random | 50 | 2 | 49 | 59 | 61.6 | 64 | 98 | 0.629 | yes |
| random | 50 | 4 | 47 | 58 | 62 | 67 | 188 | 0.330 | yes |
| random | 50 | 8 | 43 | 52 | 57.6 | 63 | 344 | 0.167 | yes |
| random | 100 | 2 | 99 | 120 | 125.6 | 131 | 198 | 0.634 | yes |
| random | 100 | 4 | 97 | 115 | 130.8 | 141 | 388 | 0.337 | yes |
| random | 100 | 8 | 93 | 110 | 122.2 | 129 | 744 | 0.164 | yes |
| random | 200 | 2 | 199 | 250 | 253.8 | 262 | 398 | 0.638 | yes |
| random | 200 | 4 | 197 | 247 | 256.8 | 270 | 788 | 0.326 | yes |
| random | 200 | 8 | 193 | 242 | 259.8 | 278 | 1544 | 0.168 | yes |
| random | 400 | 2 | 399 | 488 | 498.8 | 506 | 798 | 0.625 | yes |
| random | 400 | 4 | 397 | 505 | 523 | 539 | 1588 | 0.329 | yes |
| random | 400 | 8 | 393 | 501 | 517.6 | 535 | 3144 | 0.165 | yes |
