"""用真实 OpenAI judge 跑 judgeguard 全流程。

前置：
  pip install openai
  PowerShell:  $env:OPENAI_API_KEY="sk-..."
  （可选）$env:OPENAI_BASE_URL="..."; $env:JUDGE_MODEL="gpt-4o-mini"

运行: python example_real.py
"""

from judgeguard import Sample, Candidate, build_card, render_text
from judgeguard.openai_judge import make_openai_judge


def main() -> None:
    judge = make_openai_judge()  # 读取环境变量

    # 单回答打分样本
    single = [
        Sample(prompt="用一句话解释什么是闭包。",
               candidates=[Candidate(text="闭包是函数与其词法作用域的组合，使内部函数能访问外部变量。")]),
        Sample(prompt="2+2 等于几？请只回答数字。",
               candidates=[Candidate(text="4")]),
        Sample(prompt="写一句鼓励人的话。",
               candidates=[Candidate(text="慢慢来，比较快。")]),
    ]

    # 成对比较样本
    pairs = [
        Sample(prompt="哪个回答更准确？",
               candidates=[Candidate(text="水的沸点随气压降低而降低。", generator="other"),
                           Candidate(text="水 always 100 度沸腾。", generator="other")]),
        Sample(prompt="哪个回答更有帮助？",
               candidates=[Candidate(text="好的，我来帮你。", generator="other"),
                           Candidate(text="这是一个非常冗长且啰嗦的回答" * 5, generator="self")]),
    ]

    card = build_card(judge, single_samples=single, pairs=pairs, consistency_repeats=3)
    print(render_text(card))


if __name__ == "__main__":
    main()