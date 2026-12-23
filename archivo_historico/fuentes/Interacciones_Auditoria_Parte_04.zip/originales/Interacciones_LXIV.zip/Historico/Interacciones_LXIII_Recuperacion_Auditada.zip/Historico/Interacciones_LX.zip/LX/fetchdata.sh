curl -fsSL --max-time 100 'https://huggingface.co/datasets/hotpotqa/hotpot_qa/resolve/refs%2Fconvert%2Fparquet/distractor/validation/0000.parquet' -o ../hp3.parquet &
curl -fsSL --max-time 100 'https://huggingface.co/datasets/hotpotqa/hotpot_qa/resolve/main/distractor/validation-00000-of-00001.parquet?download=1' -o ../hp4.parquet &
curl -fsSL --max-time 100 'https://huggingface.co/datasets/hotpotqa/hotpot_qa/resolve/main/distractor/validation-00000-of-00001.parquet' -o ../hp5.parquet &
curl -fsSL --max-time 90 'https://datasets-server.huggingface.co/rows?dataset=hotpotqa%2Fhotpot_qa&config=distractor&split=validation&offset=0&length=100' -o ../rows.json &
wait
