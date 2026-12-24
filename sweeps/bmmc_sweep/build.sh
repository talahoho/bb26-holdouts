#!/bin/bash
# Build bmmc into ./bin (clang++ preferred, g++ works).
set -e
cd "$(dirname "$0")"; mkdir -p bin
CXX=${CXX:-$(command -v clang++ || echo g++)}
$CXX -O3 -march=native -w -o bin/bmmc src/bmmc.cpp
echo "built bin/bmmc with $CXX"
