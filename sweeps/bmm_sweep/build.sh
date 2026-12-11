#!/bin/bash
# Build bmm into ./bin (clang++ is about 15% faster than g++ here; either works).
set -e
cd "$(dirname "$0")"; mkdir -p bin
CXX=${CXX:-$(command -v clang++ || echo g++)}
$CXX -O3 -march=native -o bin/bmm src/bmm.cpp
echo "built bin/bmm with $CXX"
