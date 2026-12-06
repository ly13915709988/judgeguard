# judgeguard

![judge-trust](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/ly13915709988/judgeguard/main/ci/judge-badge.json)
[![CI](https://github.com/ly13915709988/judgeguard/actions/workflows/judgeguard-ci.yml/badge.svg)](https://github.com/ly13915709988/judgeguard/actions)

> 给 LLM-as-a-Judge 打分的「评委监理」——检验你的 AI 评委到底靠不靠谱。

## 它解决什么问题

现在评估 Agent / LLM 输出普遍用 **LLM-as-a-Judge**（让 GPT/Claude 给答案打分）。
但没人验证过这个「评委」本身可不可信：

- **位置偏差**：把 A 答案放前面，judge 就偏向 A
- **冗长偏差**：偏爱更长的答案
- **自偏好**：偏爱自己生成的答案
- **分数漂移**：同一答案今天 8 分明天 6 分
- **不校准**：judge 说 8 分，和人工评分对不上

`judgeguard` 就是**检验 judge 本身**的工具，输出一份可审计的 **judge-card**，
可接入 CI 作为质量门禁。它是 LangSmith / DeepEval 等「用 judge 打分」工具的**上游互补品**，不正面竞争。

## 安装

核心零第三方依赖，Python 3.9+ 即可：

```bash
pip install -e .
```

## 快速开始

```python
from judgeguard import Sample, Candidate, build_card, render_text, make_stub_judge

# 真实使用时，把 make_stub_judge 换成你自己的 LLM 调用
judge = make_stub_judge(position_bias=0.8, verbosity_bias=0.5, noise=0.4, seed=42)

single = [Sample(prompt=f"q{i}", candidates=[Candidate(text=f"a{i}")]) for i in range(5)]
pairs  = [Sample(prompt="哪个好?",
                 candidates=[Candidate(text="短", generator="other"),
                             Candidate(text="很长"*10, generator="self")]) for _ in range(8)]
calib  = [Sample(prompt=f"s{i}", candidates=[Candidate(text=f"x{i}")], human_label=6+i*0.5) for i in range(6)]

card = build_card(judge, single_samples=single, pairs=pairs, calib_samples=calib)
print(render_text(card))
print("通过门禁:", card.passed, "trust_score:", card.trust_score)
```

运行内置演示：

```bash
python example.py
```

## 接真实 ChatGPT / OpenAI

judgeguard 可接真实 LLM 当评委（需 openai 库 + API key）：

```bash
pip install openai
# PowerShell:
$env:OPENAI_API_KEY="sk-..."
# 可选：兼容/代理接口
$env:OPENAI_BASE_URL="https://your-gateway/v1"
$env:JUDGE_MODEL="gpt-4o-mini"
python example_real.py
```

> 注意：ChatGPT 桌面客户端不能直接当 API 用，需要 platform.openai.com 申请的 API key（与 ChatGPT 订阅是两套计费体系）。

> 本机已装 CodeBuddy 时无需任何配置：judgeguard 会**自动回退读取** `~/.codebuddy/models.json`
> （如 QIYOVO `glm-5.4` 接口），直接 `python example_real.py` 即可跑通真实 judge。

## 三大检测

| 检测 | 回答的问题 | 关键指标 |
|---|---|---|
| `consistency_report` | judge 稳不稳？ | 多次评分标准差 mean_std |
| `bias_report` | judge 有没有系统性偏见？ | 位置/冗长/自偏好偏差、翻转次数 |
| `calibration_report` | judge 打分和人工对得上吗？ | Spearman 相关、MAE、可信度 |

`build_card` 整合三者，输出 `trust_score`（0-1）与 `passed`（是否过门禁）。

## 接入 CI（GitHub Action）

`judgeguard` 提供 GitHub Action，在 PR 中门禁 judge 可信度：

```yaml
# .github/workflows/judgeguard-ci.yml
name: judgeguard-ci
on: [pull_request]
jobs:
  judge-trust:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: judgeguard/judgeguard@v0
        with:
          config: judgeguard.config.json
          # 有 baseline 时做对比门禁：
          # baseline: ci/baseline.json
          # tolerance: "0.05"
```

本地等价命令：

```bash
python -m judgeguard.cli build  --config ci/card.config.json --out judge-card.json
python -m judgeguard.cli verify --config ci/card.config.json --baseline ci/baseline.json
```

`verify` 在可信度下降超过 tolerance 或没过阈值时返回非 0，CI 自动失败。

## 与竞品的差异

已有 `judge-bench` / `llm-judge-calibrator` / `JudgeSync` 等早期项目，但普遍偏科
（只做偏差或只做校准）、无 CI 门禁、无中文场景。judgeguard 的定位是
**一站式整合 + CI 门禁 + 报告标准（judge-card）**，并补齐中文场景。

## 项目结构

```
judgeguard/
  judgeguard/
    core.py          # Judge / Sample / JudgeResult 抽象 + 合成 judge
    stats.py         # 零依赖统计（spearman / kappa 等）
    consistency.py   # 一致性检测
    bias.py          # 偏差审计
    calibration.py   # 人工对齐校准
    card.py          # judge-card 整合
    report.py        # 文本 / JSON 渲染
  example.py         # 可运行演示
  requirements.txt
```

## License

MIT