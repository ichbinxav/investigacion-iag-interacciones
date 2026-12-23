set -eu
url=https://huggingface.co/microsoft/llmlingua-2-bert-base-multilingual-cased-meetingbank/resolve/main/model.safetensors
f=/tmp/ll62/model.safetensors
curl -fsSL --max-time 1200 -C - "$url?download=true" -o "$f" || curl -fsSL --max-time 1200 "$url" -o "$f"
echo "22b9ecde52fec5c97e8c54a293be768727df95a81c6c8dccb03f262a50c58324  $f"|sha256sum -c
