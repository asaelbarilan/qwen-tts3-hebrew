# Qwen3-TTS Hebrew Finetuning

[Qwen3-TTS](https://github.com/QwenLM/Qwen3-TTS) fork with fixes for **Windows**, **CPU**, and **Hebrew** fine-tuning.

The upstream finetuning scripts assume Linux/GPU and can fail on Windows/CPU. This repo includes patched scripts and helper tools.

## What's Different

| Change | Purpose |
|--------|---------|
| `Qwen3-TTS/finetuning/prepare_data.py` | UTF-8 support, incremental write, progress logging |
| `Qwen3-TTS/finetuning/sft_12hz.py` | CPU/eager mode, UTF-8, 0.6B embedding fix |
| `scripts/convert_to_train_raw.py` | Convert generic JSONL to Qwen `train_raw.jsonl` format |
| `scripts/create_smoke_subset.py` | Create a small subset for smoke tests |

## Setup

1. Clone this repo:
   ```bash
   git clone https://github.com/asaelbarilan/qwen-tts3-hebrew.git
   cd qwen-tts3-hebrew
   ```

2. Create venv and install Qwen3-TTS:
   ```bash
   python -m venv .venv
   .venv\Scripts\activate
   pip install -U pip
   pip install -e Qwen3-TTS
   ```

3. Download models:
   ```bash
   pip install -U "huggingface_hub[cli]"
   hf download Qwen/Qwen3-TTS-Tokenizer-12Hz --local-dir ./Qwen3-TTS-Tokenizer-12Hz
   hf download Qwen/Qwen3-TTS-12Hz-0.6B-Base --local-dir ./Qwen3-TTS-12Hz-0.6B-Base
   ```
   (Or use HF model IDs in commands; models will auto-download.)

## Workflow

### 1. Convert your data to `train_raw.jsonl`

```bash
python scripts/convert_to_train_raw.py ^
  --input path/to/samples.jsonl ^
  --output Qwen3-TTS/finetuning/train_raw.jsonl ^
  --ref_audio path/to/ref.wav ^
  --audio_key wav_path ^
  --text_key transcript
```

### 2. Preprocess (extract audio codes)

```bash
cd Qwen3-TTS\finetuning
python prepare_data.py --device cpu ^
  --tokenizer_model_path ../../Qwen3-TTS-Tokenizer-12Hz ^
  --input_jsonl train_raw.jsonl ^
  --output_jsonl train_with_codes.jsonl ^
  --batch_size 4
```

### 3. Train

```bash
python sft_12hz.py ^
  --init_model_path ../../Qwen3-TTS-12Hz-0.6B-Base ^
  --output_model_path output_ivrit_ai ^
  --train_jsonl train_with_codes.jsonl ^
  --batch_size 1 --lr 2e-6 --num_epochs 1 ^
  --speaker_name ivrit_ai ^
  --device cpu --attn_implementation eager --dtype float32
```

- **CPU:** `--device cpu --attn_implementation eager --dtype float32`
- **GPU:** `--device cuda:0 --attn_implementation flash_attention_2 --dtype bfloat16`

### 4. Smoke test

```bash
python ../../scripts/create_smoke_subset.py train_with_codes.jsonl train_with_codes_100.jsonl 100
python sft_12hz.py ... --train_jsonl train_with_codes_100.jsonl ...
```

## Fixes Summary

| Issue | Fix |
|-------|-----|
| `UnicodeDecodeError` on Hebrew | UTF-8 encoding in file opens |
| `Torch not compiled with CUDA` | Use `--device cpu` |
| `FlashAttention2` required | `--attn_implementation eager` |
| Tensor shape mismatch (0.6B) | Text projection path before fusion |
| Preprocessing "hangs" | Incremental write + progress logs |

## License

[Apache-2.0](https://www.apache.org/licenses/LICENSE-2.0) (inherited from Qwen3-TTS).
