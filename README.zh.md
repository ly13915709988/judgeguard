[English](README.md) | [中文](README.zh.md)

# judgeguard

![judge-trust](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/ly13915709988/judgeguard/main/ci/judge-badge.json)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![CI](https://github.com/ly13915709988/judgeguard/actions/workflows/ci.yml/badge.svg)](https://github.com/ly13915709988/judgeguard/actions)
[![PyPI](https://img.shields.io/badge/pypi-judgeguard-blue)](https://pypi.org/project/judgeguard/)

> **你的 AI 评委，自己可信吗？**
> judgeguard 是 LLM-as-a-Judge 的「评委监理」——3 分钟告诉你，那个给 Agent 打分的 judge 到底靠不靠谱。

---

## 为什么你需要它

你让 GPT-4o 给 Agent 输出打分，然后基于分数做上线决策。
但你有没有想过——**这个裁判本身可能是个惯犯？**

```
❌ 把 A 答案放前面 → judge 偏向 A        （位置偏差）
❌ 答案写得更长     → judge 给更高分      （冗长偏差）
❌ 让模型评自己的输出 → 它给自己打高分     （自偏好）
❌ 同一份答案        → 今天 8 分明天 6 分  （分数漂移）
❌ judge 说 8 分      → 人工说 5 分         （不校准）
```

**你不是在评估 Agent，你是在用一个不可信的尺子量东西。**
所有上线决策、模型选型、prompt 迭代，都建在沙子上。

judgeguard 就是那根**校准过的标准尺**。

---

## 30 秒上手

```bash
pip install judgeguard
```

```python
from judgeguard import make_openai_judge, Sample, Candidate, build_card, render_text

judge = make_openai_judge()          # 你的 judge（GPT-4o / Claude / 本地模型都行）

card = build_card(
    judge,
    single_samples=[Sample(prompt="解释闭包", candidates=[Candidate(text="...")])],
    pairs=[Sample(prompt="哪个好?", candidates=[Candidate(text="A"), Candidate(text="B")])],
)
print(render_text(card))
```

输出长这样：

```
========================================================
 judge-card : openai:gpt-4o
========================================================
 [一致性] repeats=3 mean_std=0.31 -> 稳定
 [偏差]   position=+0.50 verbosity=-0.20 self=+0.10 flips=3
 [校准]   spearman=0.85 mae=0.62 reliability=0.81 -> 可信
--------------------------------------------------------
 综合可信度 trust_score = 0.74
 门禁结果     -> PASS
========================================================
```

**一眼看懂：这个 judge 能不能信、哪里会翻车。**

---

## 安装与测试

```bash
pip install judgeguard          # PyPI
# 或从源码
git clone https://github.com/ly13915709988/judgeguard.git
cd judgeguard
python -m pip install -e .
python -m unittest discover -s tests
```

## 三把尺子，量出可信度

| 检测 | 回答的问题 | 关键指标 |
|---|---|---|
| **一致性** | 这个 judge 稳不稳？ | 多次评分标准差 |
| **偏差审计** | 有没有系统性偏见？ | 位置/冗长/自偏好偏差、翻转次数 |
| **人工校准** | 打分和人工对得上吗？ | Spearman 相关、MAE、可信度 |

`build_card` 把三者合成一个 `trust_score`（0-1），并给出 PASS / FAIL。

---

## 进 CI，当门禁

PR 里 judge 可信度下降？直接拦住，不让上线。

```yaml
# .github/workflows/judge.yml
on: [pull_request]
jobs:
  judge-trust:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: ly13915709988/judgeguard@v0.1.0
        with:
          config: judgeguard.config.json
          baseline: ci/baseline.json   # 有基线才做对比门禁
          tolerance: "0.05"            # 下降超过 5% 就 fail
```

本地等价：

```bash
python -m judgeguard.cli verify --config judgeguard.config.json --baseline ci/baseline.json
```

---

## 接任何模型

OpenAI / Claude / 本地 Ollama / vLLM / 第三方兼容接口，一行环境变量切换：

```bash
$env:OPENAI_API_KEY="sk-..."
$env:OPENAI_BASE_URL="https://your-gateway/v1"   # 兼容接口
$env:JUDGE_MODEL="gpt-4o"
```

> 本机装了 CodeBuddy 的话**零配置**：自动读取 `~/.codebuddy/models.json`。

---

## 和 LangSmith / DeepEval 什么关系？

它们是**用 judge 打分**的工具，judgeguard 是**检验 judge 本身**的工具。
judgeguard 站在它们上游，互补，不竞争。

```
你的 Agent 输出
   ↓
LangSmith / DeepEval  ← 用 judge 打分
   ↓
judgeguard           ← 检验这个 judge 可不可信  ✅ 我们在这一层
```

---

## 谁在用

- AI 团队：给老板/客户证明“我们的质量评估是可信的”
- 开源项目：CI 里守住 judge 质量，别让 prompt 改动静默劣化
- 企业：私有化部署 + 审计日志 + SSO（[企业版](#企业版)）

---

## 路线图

- [x] 一致性 / 偏差 / 校准三大检测
- [x] judge-card 报告标准（JSON + 文本）
- [x] GitHub Action + CI 门禁
- [x] shields 徽章
- [ ] 中文偏差基准
- [ ] 多模态轨迹评估
- [ ] 评估→优化闭环

欢迎 star + issue + PR。

---

## 套件：三个互补项目

| 项目 | 定位 |
|---|---|
| **judgeguard** | LLM-as-a-Judge 监理：检验 judge 可信度 |
| **privy** | 单云端隐私分片代理：分片+加噪+诱饵 |
| **local-first** | 本地特征提取：云端拿不到原文 |

可组合使用。

---

## 企业版

需要私有化部署、团队权限、审计日志、SSO？
📧 enterprise@judgeguard.dev

---

## 赞助

如果 judgeguard 帮你省了排查 judge 的时间，请考虑赞助：

| 档位 | 价格 | 回报 |
|---|---|---|
| ☕ 咖啡 | $5/月 | 你的名字进 README 致谢 |
| 🚀 支持者 | $20/月 | 优先 issue 响应 + 你的 logo 上 README |
| 🏢 企业赞助 | $100/月 | 私有化部署咨询 1 小时 + 企业版折扣 |

👉 [Open Collective](https://opencollective.com/li-yong)

---

## License

MIT