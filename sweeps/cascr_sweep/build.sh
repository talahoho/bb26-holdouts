#!/bin/bash
set -e
cd "$(dirname "$0")"; mkdir -p bin
g++ -O3 -march=native -o bin/cascr src/cascr.cpp
echo built bin/cascr
