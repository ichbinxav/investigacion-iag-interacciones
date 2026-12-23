set -eu
test $(df -Pk /tmp|awk 'END{print $4}') -gt 3200000
test $(awk '/MemAvailable/{print $2}' /proc/meminfo) -gt 4000000
curl -fsSL --max-filesize 3015940000 --max-time 700 --speed-limit 300000 --speed-time 45 'https://huggingface.co/Qwen/Qwen2.5-7B-Instruct-GGUF/resolve/main/qwen2.5-7b-instruct-q2_k.gguf' -o /tmp/q63.gguf
echo 'a0fc885ff014d73c02dcc4ad093f110c6dd4e0e308f84efe1accf078d364a87a  /tmp/q63.gguf' | sha256sum -c -
