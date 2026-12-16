#!/bin/bash
# Build hlw into ./bin (needs about 700 MB of memory per running process).
set -e
cd "$(dirname "$0")"; mkdir -p bin
CXX=${CXX:-$(command -v clang++ || echo g++)}
$CXX -O3 -march=native -o bin/hlw src/hlw.cpp
echo "built bin/hlw with $CXX"
