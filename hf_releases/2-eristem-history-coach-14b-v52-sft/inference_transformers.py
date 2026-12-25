"""Inference example using Hugging Face `transformers` + `peft` (DoRA+rsLoRA adapter on Qwen/Qwen3-14B)."""
from __future__ import annotations

import os
import torch
from peft import PeftModel
from transformers import AutoModelForCausalLM, AutoTokenizer

from prompt_contract import build_tutor_messages_v5, extract_thinking_block, strip_thinking_block


def main() -> None:
    base_model_id = "Qwen/Qwen3-14B"
    adapter_id = os.environ.get("ERISTEM_ADAPTER_PATH", "canoz3/eristem-history-coach-14b-v52-sft")
    subfolder = None if os.path.isdir(adapter_id) else "sft_adapter"

    tokenizer = AutoTokenizer.from_pretrained(base_model_id)
    base = AutoModelForCausalLM.from_pretrained(
        base_model_id,
        torch_dtype=torch.bfloat16,
        device_map="auto",
    )
    model = PeftModel.from_pretrained(base, adapter_id, subfolder=subfolder)
    model.eval()

    messages = build_tutor_messages_v5(
        question_text="Aşağıdaki gelişmelerden hangisi Türk tarihinde yerleşik hayata geçişin doğrudan kanıtlarından biri sayılabilir?",
        choices=[
            "Taşınabilir çadırların kullanılması",
            "Sulama kanalları ve tarım araçlarının yaygınlaşması",
            "Hayvancılığa dayalı yaylak-kışlak yaşamı",
            "Süvari birliklerinin hafif silahlanması",
            "Mevsimlik göç yollarının izlenmesi",
        ],
        evidence_text="Uygurlar döneminde tapınak ve saray mimarisi ile sulama kanallarının inşası yerleşik yaşam ve tarımsal üretimin temel göstergeleri olarak kabul edilir.",
        answer_revealed=False,
        learner_message="Yaylak kışlak ile yerleşik yaşam arasındaki farkı karıştırıyorum.",
    )

    prompt = tokenizer.apply_chat_template(
        messages,
        tokenize=False,
        add_generation_prompt=True,
        enable_thinking=True,
    )
    inputs = tokenizer(prompt, return_tensors="pt").to(model.device)

    with torch.no_grad():
        output_ids = model.generate(
            **inputs,
            max_new_tokens=512,
            do_sample=True,
            temperature=0.6,
            top_p=0.95,
            top_k=20,
            repetition_penalty=1.0,
        )
    raw = tokenizer.decode(output_ids[0][inputs["input_ids"].shape[-1]:], skip_special_tokens=True)
    print("=== <think> ===\n", extract_thinking_block(raw))
    print("\n=== SPOKEN REPLY ===\n", strip_thinking_block(raw))


if __name__ == "__main__":
    main()
