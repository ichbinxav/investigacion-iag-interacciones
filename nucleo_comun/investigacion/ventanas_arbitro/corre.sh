#!/bin/zsh
./media 2 12 22 > media.txt
./costes 15 > costes.txt
: > bloque7.txt
for K in 5 6 7; do perl -e 'alarm 18; exec @ARGV' ./bloque7 $K $(tr -d '\n' < ../ventanas_certificado/juego_k${K}_g1.json | sed 's/.*"pesos": \[\([^]]*\)\].*/\1/' | tr -d ',') >> bloque7.txt || echo "k=$K cortado" >> bloque7.txt; done
