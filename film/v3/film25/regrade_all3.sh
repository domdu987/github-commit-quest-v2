#!/bin/bash
cd $(dirname $0)
./regrade.sh s10 10 232 260 232 259 "PUSH 10 %"
./regrade.sh s11 11 260 285 260 284 "FOLLOW the helmet up (tilt)"
./regrade.sh s07 7 154 191 154 190 "crane-down tilt + PUSH 10 %"
./regrade.sh s01 1+2 0 44 0 43 "PUSH in through the doors (wide to close), eased"
./regrade.sh s03 3+4 44 84 44 83 "tilt down with the hull, then pan / push onto the dial"
./regrade.sh s13 13 316 353 316 352 "PUSH 12 %, WHIP out over the last 5 frames"
./regrade.sh s17 17 459 485 459 484 "FOLLOW the brush"
./regrade.sh s34 34 982 1016 982 1015 "FOLLOW the barrel in, PUNCH 15 % on the clunk (g 1005)"
echo ALLDONE3
