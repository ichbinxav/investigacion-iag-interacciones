set -eu
mkdir -p "$1";cd "$1"
for lang in 'Chinese-GSD/zh_gsd' 'Japanese-GSD/ja_gsd' 'Korean-GSD/ko_gsd' 'Hindi-HDTB/hi_hdtb' 'Arabic-PADT/ar_padt' 'Spanish-AnCora/es_ancora' 'English-EWT/en_ewt' 'Russian-SynTagRus/ru_syntagrus';do
(curl -fsSL --max-time 100 "https://raw.githubusercontent.com/UniversalDependencies/UD_${lang%/*}/r2.15/${lang#*/}-ud-test.conllu" -o "${lang#*/}.txt" && wc -c "${lang#*/}.txt") & done
wait
