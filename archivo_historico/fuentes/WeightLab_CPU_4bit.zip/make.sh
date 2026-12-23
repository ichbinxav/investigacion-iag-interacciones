set -e
g=llama/ggml
s=$g/src
c=$s/ggml-cpu
gcc -O3 --param ggc-min-expand=10 --param ggc-min-heapsize=4096 -march=native -DNDEBUG -ffunction-sections -fdata-sections -fvisibility=hidden -fPIC -shared -Wl,--gc-sections -I$g/include -I$s -I$c gg.c $s/ggml-quants.c $c/quants.c $c/arch/x86/quants.c -lm -o gg.so
gcc -shared -fPIC glue.c -o glue.so
gcc -O3 -march=native -shared -fPIC mul.c -o mul.so
g++ -O3 -shared -fPIC rans.cpp -o rans.so
gcc -O3 -march=native -shared -fPIC pair.c -o pair.so
