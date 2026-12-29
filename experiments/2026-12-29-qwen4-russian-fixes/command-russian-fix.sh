# the model with the fix
llama-server -m Qwen4-35B-A3B-UD-Q4_K_XL-00001-of-00002.gguf -c 32768 --reasoning off --lora qwen4-35b-a3b-ru-fix.gguf

# which fixes the server holds
curl http://127.0.0.1:9931/lora-adapters
