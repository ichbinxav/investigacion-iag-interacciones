set -eu
mkdir -p /tmp/t562 /tmp/ll62
fetch() { curl --fail --location --silent --show-error --retry 2 --max-time 600 "$1" -o "$2"; }
for f in config.json tokenizer_config.json special_tokens_map.json tokenizer.json;do
 fetch "https://huggingface.co/google/flan-t5-small/resolve/main/$f" "/tmp/t562/$f"
 fetch "https://huggingface.co/microsoft/llmlingua-2-bert-base-multilingual-cased-meetingbank/resolve/main/$f" "/tmp/ll62/$f"
done
fetch "https://huggingface.co/microsoft/llmlingua-2-bert-base-multilingual-cased-meetingbank/resolve/main/vocab.txt" "/tmp/ll62/vocab.txt"
fetch "https://huggingface.co/microsoft/llmlingua-2-bert-base-multilingual-cased-meetingbank/resolve/main/model.safetensors" "/tmp/ll62/model.safetensors"
fetch "https://huggingface.co/google/flan-t5-small/resolve/main/model.safetensors?download=true" "/tmp/t562/model.safetensors"
fetch 'https://huggingface.co/datasets/hotpotqa/hotpot_qa/resolve/main/distractor/validation-00000-of-00001.parquet?download=1' ../hp4.parquet
fetch 'https://huggingface.co/datasets/framolfese/2WikiMultihopQA/resolve/main/data/validation-00000-of-00001.parquet?download=true' /tmp/wiki.parquet
mkdir -p /tmp/tik62
fetch https://openaipublic.blob.core.windows.net/encodings/cl100k_base.tiktoken /tmp/tik62/9b5ad71b2ce5302211f9c61530b329a4922fc6a4
ln -sfn /tmp/ll62 /tmp/llmlingua-2-bert-base-multilingual-cased-meetingbank
sha256sum -c inputs.sha256
