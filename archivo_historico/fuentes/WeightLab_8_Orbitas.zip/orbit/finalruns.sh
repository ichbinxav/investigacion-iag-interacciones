set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
for k in '1000:ud:straight' '70:ud:straight' '70:ud:pkg25' '1000:last1000:straight' '1000:last1000:ref' '70:last70:straight' '70:last70:safe' '70:last70:utf' '70:last70:pkg3' '70:last70:pkg25' '1000:last1000:mix' '70:last70:fp' '70:new8:straight' '1000:new8:straight';do
 IFS=: read -r n setname tag <<<"$k"
 if test -s "${n}_${tag}_${setname}.json";then continue;fi
 if [ "$setname" = ud ];then
  python -u multilingual.py "$1" "$n" "$tag" || echo "$k FAILED $?"
 else
  python -u evaluate.py "$n" "$setname" "$tag" || echo "$k FAILED $?"
 fi
done
