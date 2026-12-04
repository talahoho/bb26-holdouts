#!/bin/bash
# Build farx against Kissat 4.0.4 (commit pinned) with profile-guided optimisation. Output: bin/farx
set -e
cd "$(dirname "$0")"; H=$PWD; mkdir -p bin build
[ -d build/kissat ] || git clone -q https://github.com/arminbiere/kissat build/kissat
git -C build/kissat checkout -q 8af8e56f174b778aef3aa45af9f739b2a5f492c2
cd build/kissat; rm -rf build "$H/build/pgo"; ./configure >/dev/null
sed -i "s#^CC=gcc \(.*\)\$#CC=gcc \1 -march=native -flto -fprofile-generate=$H/build/pgo#" build/makefile
make -C build -j"$(nproc)" libkissat.a >/dev/null
cxx(){ g++ -O3 -march=native -flto -DUSE_KISSAT -Isrc "$H/src/farx.cpp" build/libkissat.a -lm -o "$H/bin/farx" "$@" 2>/dev/null; }
cxx -fprofile-generate="$H/build/pgo"
for d in 6 7; do "$H/bin/farx" d=$d conf=10000 a0=1 sym=0 k.stable=2 k.simplify=0 < "$H/pilots/pgo_train.tsv" >/dev/null; done
sed -i 's/-fprofile-generate=/-fprofile-use=/' build/makefile; rm -f build/*.o build/libkissat.a
make -C build -j"$(nproc)" libkissat.a >/dev/null
cxx -fprofile-use="$H/build/pgo"
echo "built $H/bin/farx"
