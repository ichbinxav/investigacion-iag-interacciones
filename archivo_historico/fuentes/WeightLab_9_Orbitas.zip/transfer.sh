set -eu
mkdir -p "$1";cd "$1"
for lang in 'Greek-GDT/el_gdt' 'Hebrew-HTB/he_htb' 'Tamil-TTB/ta_ttb' 'Turkish-IMST/tr_imst' 'Persian-Seraji/fa_seraji' 'Ukrainian-IU/uk_iu' 'Vietnamese-VTB/vi_vtb' 'French-GSD/fr_gsd';do
(curl -fsSL --max-time 100 "https://raw.githubusercontent.com/UniversalDependencies/UD_${lang%/*}/r2.15/${lang#*/}-ud-test.conllu" -o "${lang#*/}.txt" && wc -c "${lang#*/}.txt") & done
wait
