#!/bin/bash
cd "$(dirname "$0")"
python3 proof2.py ba > out/log_ba.txt 2>&1; echo "ba done $(date +%T)" >> out/progress.txt
python3 proof2.py lineup > out/log_lineup.txt 2>&1; echo "lineup done $(date +%T)" >> out/progress.txt
python3 proof2.py walk > out/log_walk.txt 2>&1; echo "walk done $(date +%T)" >> out/progress.txt
python3 proof2.py check > out/log_check.txt 2>&1; echo "check done $(date +%T)" >> out/progress.txt
python3 proof2.py outline > out/log_outline.txt 2>&1; echo "outline done $(date +%T)" >> out/progress.txt
