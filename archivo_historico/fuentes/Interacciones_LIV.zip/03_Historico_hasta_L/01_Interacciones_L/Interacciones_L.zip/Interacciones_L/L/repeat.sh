set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
curl -fsSL https://researchdata.gla.ac.uk/1215/2/Dataset_1215.zip -o photons.zip
fetch(){
 curl -fsSL "https://codeload.github.com/$1/zip/$2" -o "$3.zip"
 unzip -oq "$3.zip"
 mv "$3-$2" "$3-main"
}
fetch fan-jh/JLSAE 320256e2dbfc39c896a622f9de2db0d7bb1e186d JLSAE
fetch ChengXi-1217/DFAN-HAD d2a5fdf8f3b7705fbb1f7d9af1992db661482b56 DFAN-HAD
cp DFAN-HAD-main/Data/Salians.mat JLSAE-main/data/
sha256sum -c assets.sha256
for t in localized optical frontier shared checknoise adaptive validate analysis50;do python "$t.py" > "$t.replay.log";done
python repair_joint.py >greedy.replay.log
python motor.py
python fresh.py >fresh.replay.log
for t in HYDICE Salians;do
 python -u run_jl.py "$t.mat" half > "jl$t.log"
 python -u run_d.py --data_dir "JLSAE-main/data/$t.mat" > "df$t.log"
done
python compare.py
