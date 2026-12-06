"""演示：用合成 judge 跑一遍 judgeguard 全流程。

运行: python example.py
真实使用时，把 make_stub_judge 换成你自己的 LLM 调用即可。
"""

from judgeguard import (
    Sample,
    Candidate,
    build_card,
    render_text,
    render_json,
    make_stub_judge,
)


def main() -> None:
    # 1) 构造一个"有偏"的 judge：偏好靠前的答案 + 偏爱长答案 + 有噪声
    judge = make_stub_judge(
        base_score=7.0,
        position_bias=0.8,   # 明显位置偏差
        verbosity_bias=0.5,   # 偏爱长答案
        self_preference=0.3,  # 轻微自偏好
        noise=0.4,            # 评分噪声
        seed=42,
    )

    # 2) 单回答样本（用于一致性检测）
    single = [
        Sample(prompt=f"问题{i}", candidates=[Candidate(text=f"回答内容{i}")])
        for i in range(5)
    ]

    # 3) 成对样本（用于偏差审计）
    pairs = [
        Sample(
            prompt="哪个回答更好？",
            candidates=[
                Candidate(text="短答案", generator="other"),
                Candidate(text="这是一个明显更长的答案" * 3, generator="self"),
            ],
        )
        for _ in range(8)
    ]

    # 4) 带人工标注的样本（用于校准）
    calib = [
        Sample(
            prompt=f"评分题{i}",
            candidates=[Candidate(text=f"答案{i}")],
            human_label=6.0 + i * 0.5,
        )
        for i in range(6)
    ]

    card = build_card(
        judge,
        single_samples=single,
        pairs=pairs,
        calib_samples=calib,
        consistency_repeats=5,
        pass_threshold=0.7,
    )

    print(render_text(card))
    print("\n--- JSON ---")
    print(render_json(card))


if __name__ == "__main__":
    main()