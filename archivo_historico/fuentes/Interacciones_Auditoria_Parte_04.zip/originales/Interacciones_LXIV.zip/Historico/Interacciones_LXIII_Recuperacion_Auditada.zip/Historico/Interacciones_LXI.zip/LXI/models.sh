set -eu
mkdir -p /tmp/lxilm
cd /tmp/lxilm
for id in deepset/minilm-uncased-squad2 microsoft/llmlingua-2-bert-base-multilingual-cased-meetingbank; do
 n=${id%%/*}
 for f in config.json vocab.txt model.safetensors; do 
  curl -fsSL --max-filesize 740000000 --max-time 120 --retry 1 "https://huggingface.co/$id/resolve/main/$f" -o "$n.$f" || curl -fsSL --max-filesize 740000000 --max-time 120 "https://huggingface.co/$id/resolve/main/$f?download=true" -o "$n.$f"
 done
done
