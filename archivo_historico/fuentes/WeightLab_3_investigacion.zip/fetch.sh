set -eu
for n in 70 160 410; do
 test -f "$n.safetensors" || curl --fail -LsS "https://huggingface.co/EleutherAI/pythia-${n}m/resolve/main/model.safetensors" -o "$n.safetensors"
done
for s in test validation train; do
 test -f "$s.parquet" || curl --fail -LsS "https://huggingface.co/datasets/Salesforce/wikitext/resolve/main/wikitext-2-raw-v1/${s}-00000-of-00001.parquet" -o "$s.parquet"
done
curl -fLsS 'https://huggingface.co/EleutherAI/pythia-70m/resolve/main/tokenizer.json' -o tokenizer.json
sha256sum -c checksums.txt
python data.py tokenizer.json
python prior.py tokenizer.json
