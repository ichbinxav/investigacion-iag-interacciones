set -eu
curl -fLsS 'https://huggingface.co/datasets/hotpotqa/hotpot_qa/resolve/main/distractor/validation-00000-of-00001.parquet?download=1' -o ../hp4.parquet
curl -fLsS 'https://huggingface.co/datasets/framolfese/2WikiMultihopQA/resolve/main/data/validation-00000-of-00001.parquet?download=true' -o /tmp/wiki.parquet
sha256sum -c inputs.sha256
