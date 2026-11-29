#!/bin/bash
cd $(dirname $0)
./regrade.sh s10 10 232 260 232 259 "PUSH 10 %"
./regrade.sh s11 11 260 285 260 284 "FOLLOW the helmet up (tilt)"
echo ALLDONE2
