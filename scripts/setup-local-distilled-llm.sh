#!/usr/bin/env bash
# Prepare the CPU-only, local ErişSTEM distilled tutor runtime.
#
# This deliberately uses a verified Q4 GGUF base plus the project's existing
# PEFT adapter as a runtime LoRA. It never replaces the adapter with a base
# model and never downloads a model while a learner is waiting for a reply.
set -euo pipefail

root="$(cd -- "$(dirname -- "$0")/.." && pwd)"
runtime="$root/data/private/local-distilled-llm-v1"
base_dir="$runtime/base"
tools_dir="$runtime/llama.cpp"
venv_dir="$runtime/converter-venv"
adapter="$root/data/private/models/llm/history-tutor-qwen3-4b-distilled-qlora-v1/adapter"
model="$base_dir/Qwen3-4B-Q4_K_M.gguf"
lora="$runtime/history-tutor-qwen3-4b-distilled-qlora-v1.f16.gguf"
expected_model_sha256="7485fe6f11af29433bc51cab58009521f205840f5b4ae3a32fa7f92e8534fdf5"
expected_adapter_sha256="ef6d670c2f1f288f33c3a76538421879a52c40808e05444290e2149df3405925"
model_url="https://huggingface.co/Qwen/Qwen3-4B-GGUF/resolve/main/Qwen3-4B-Q4_K_M.gguf?download=true"

for command in curl sha256sum git cmake python3; do
    command -v "$command" >/dev/null || { echo "Eksik araç: $command" >&2; exit 1; }
done
[[ -f "$adapter/adapter_config.json" && -f "$adapter/adapter_model.safetensors" ]] ||
    { echo "Distilled öğrenci adapteri bulunamadı." >&2; exit 1; }
[[ "$(sha256sum "$adapter/adapter_model.safetensors" | awk '{print $1}')" == "$expected_adapter_sha256" ]] ||
    { echo "Distilled öğrenci adapteri checksum uyuşmuyor." >&2; exit 1; }

mkdir -p "$base_dir"
if [[ ! -f "$model" ]] || [[ "$(sha256sum "$model" | awk '{print $1}')" != "$expected_model_sha256" ]]; then
    echo "Resmî Qwen3-4B Q4 temel modeli indiriliyor veya kaldığı yerden sürdürülüyor (2.50 GB)..."
    curl --fail --location --retry 4 --retry-delay 4 --speed-limit 1024 --speed-time 90 --continue-at - \
        --output "$model" "$model_url"
fi
[[ "$(sha256sum "$model" | awk '{print $1}')" == "$expected_model_sha256" ]] ||
    { echo "Qwen GGUF checksum uyuşmuyor; dosya kullanılmayacak." >&2; exit 1; }

if [[ ! -d "$tools_dir/.git" ]]; then
    git clone --depth 1 https://github.com/ggml-org/llama.cpp.git "$tools_dir"
fi
cmake -S "$tools_dir" -B "$tools_dir/build" -DCMAKE_BUILD_TYPE=Release -DGGML_NATIVE=ON -DGGML_OPENMP=ON
cmake --build "$tools_dir/build" --target llama-server -j 4

if [[ ! -x "$venv_dir/bin/python" ]]; then
    python3 -m venv "$venv_dir"
    "$venv_dir/bin/pip" install --upgrade pip
fi
"$venv_dir/bin/pip" install --index-url https://download.pytorch.org/whl/cpu torch
"$venv_dir/bin/pip" install "transformers>=4.51,<6" safetensors sentencepiece requests
if [[ ! -f "$lora" ]]; then
    "$venv_dir/bin/python" "$tools_dir/convert_lora_to_gguf.py" \
        --base-model-id Qwen/Qwen3-4B --outtype f16 --outfile "$lora" "$adapter"
fi

echo "Yerel distilled LLM hazır."
echo "Model: $model"
echo "Adapter: $lora"
