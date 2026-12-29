# the model with the fix
llama-server -m Qwen4-35B-A3B-UD-Q4_K_XL-00001-of-00002.gguf -c 32768 --reasoning off --temp 0.1 --lora Qwen4-35B-A3B-langleak-fix-LoRA-v1.0-F16.gguf,qwen4-35b-a3b-langleak-head-1.0-F16.gguf
# which fixes the server holds
curl http://127.0.0.1:9931/lora-adapters
