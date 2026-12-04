#!/bin/bash
# Build all tools into ./bin  (needs g++/gcc on a 64-bit Linux/macOS machine; uses unsigned __int128)
set -e
cd "$(dirname "$0")"; mkdir -p bin
for t in hlb hlb2 hlx hlz hcasc; do g++ -O3 -march=native -o bin/$t src/$t.cpp; done
# cfgchk.cpp does  #include "hlb.cpp"  so compile it from src/
(cd src && g++ -O3 -march=native -o ../bin/cfgchk cfgchk.cpp)
for t in plain plain2 plain31 brent; do gcc -O3 -o bin/$t src/$t.c; done
ls -l bin
