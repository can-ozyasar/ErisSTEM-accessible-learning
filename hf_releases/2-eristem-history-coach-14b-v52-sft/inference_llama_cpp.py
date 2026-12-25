"""Inference example using llama.cpp (`llama-server --reasoning-format none`) + SocraGate."""
from __future__ import annotations

import os
from openai import OpenAI

from prompt_contract import build_tutor_messages_v5, check_socra_gate, extract_thinking_block, strip_thinking_block


def main() -> None:
    base_url = os.environ.get("LLAMA_SERVER_URL", "http://127.0.0.1:8000/v1")
    client = OpenAI(base_url=base_url, api_key="not-needed")

    messages = build_tutor_messages_v5(
        question_text="Aşağıdakilerden hangisi 1924 Anayasası ile yapılan temel düzenlemelerden biri olarak değerlendirilebilir?",
        choices=[
            "Tek meclisli ve güçler birliği-görevler ayrılığı ilkesine dayalı sistemin benimsenmesi",
            "Saltanat kurumunun yeniden yürürlüğe alınması",
            "Çok partili demokratik hayatın kesintisiz başlaması",
            "Yargı yetkisinin yürütmeye devredilmesi",
            "Yasama yetkisinin eyalet meclislerine bırakılması",
        ],
        evidence_text="1924 Anayasası karma hükümet sistemini (güçler birliği, görevler ayrılığı) benimsemiş; yasama yetkisini TBMM'ye, yürütmeyi meclis içinden seçilen Cumhurbaşkanı ve Bakanlar Kuruluna, yargıyı bağımsız mahkemelere bırakmıştır.",
        answer_revealed=False,
        learner_message="Güçler birliği ile görevler ayrılığı tam olarak ne demek, kafam karıştı.",
    )

    resp = client.chat.completions.create(
        model="eristem-history-coach",
        messages=messages,
        temperature=0.6,
        top_p=0.95,
        extra_body={"top_k": 20, "repeat_penalty": 1.0},
        max_tokens=512,
    )
    raw = resp.choices[0].message.content or ""
    thinking = extract_thinking_block(raw)
    spoken = strip_thinking_block(raw)
    gate = check_socra_gate(spoken, answer_revealed=False)

    print("=== INTERNAL <think> ===")
    print(thinking)
    print("\n=== TTS-READY SPOKEN REPLY ===")
    print(spoken)
    print("\n=== SOCRAGATE ===", gate)


if __name__ == "__main__":
    main()
