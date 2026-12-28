# main
llama-server -m Muse-Glimmer-1.5-30B-GSQ-RCO-IQ3_XXS.gguf \
  -ngl 99 -np 1 -c 114688 --reasoning-effort low

# drafter
llama-server -m Muse-Glimmer-1.5-30B-GSQ-RCO-IQ2_XS.gguf \
  -ngl 99 -np 1 -c 40960 --reasoning-effort low \
  --model-draft dflash-Muse-Glimmer-1.5-30B-Q4_K.gguf -ngld 99 \
  --spec-type draft-dflash --spec-draft-n-max 4
