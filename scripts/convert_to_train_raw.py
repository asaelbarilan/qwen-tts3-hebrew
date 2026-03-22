#!/usr/bin/env python3
"""Convert generic JSONL (audio path + transcript) to Qwen train_raw.jsonl format."""

import argparse
import json


def main():
    parser = argparse.ArgumentParser(description="Convert JSONL to Qwen train_raw.jsonl format")
    parser.add_argument("--input", "-i", required=True, help="Input JSONL")
    parser.add_argument("--output", "-o", required=True, help="Output train_raw.jsonl path")
    parser.add_argument("--ref_audio", required=True, help="Path to reference speaker wav (same for all samples)")
    parser.add_argument("--audio_key", default="wav_path", help="Key for audio path (default: wav_path)")
    parser.add_argument("--text_key", default="transcript", help="Key for transcript (default: transcript)")
    args = parser.parse_args()

    count = 0
    with open(args.input, "r", encoding="utf-8") as fin, open(args.output, "w", encoding="utf-8") as fout:
        for line in fin:
            line = line.strip()
            if not line:
                continue
            data = json.loads(line)
            rec = {
                "audio": data[args.audio_key],
                "text": data[args.text_key],
                "ref_audio": args.ref_audio,
            }
            fout.write(json.dumps(rec, ensure_ascii=False) + "\n")
            count += 1

    print(f"Wrote {count} samples to {args.output}")


if __name__ == "__main__":
    main()
