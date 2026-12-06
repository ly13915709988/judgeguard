# 你的 AI 评委自己可信吗？我用 judgeguard 给 LLM-as-a-Judge 做体检

> 开源项目地址：https://github.com/ly13915709988/judgeguard
> License: MIT ｜ 零依赖 ｜ 接任何 OpenAI 兼容接口

---

## 一、一个被所有人忽略的问题

你在用 GPT-4o 给 Agent 输出打分，然后基于分数做上线决策、模型选型、prompt 迭代。

但你有没有想过——**这个裁判本身，可能是个惯犯？**

```
❌ 把 A 答案放前面 → judge 偏向 A        （位置偏差）
❌ 答案写得更长     → judge 给更高分      （冗长偏差）
❌ 让模型评自己的输出 → 它给自己打高分     （自偏好）
❌ 同一份答案        → 今天 8 分明天 6 分  （分数漂移）
❌ judge 说 8 分      → 人工说 5 分         （不校准）
```

这不是理论问题。2025 年 ACL 上有多篇论文专门研究 LLM-as-a-Judge 的偏差，发现**原始准确率掩盖了这些系统性失败**。你看到 judge 准确率 85%，但它在低资源语言上可能只有 55%。

**你不是在评估 Agent，你是在用一个不可信的尺子量东西。**
所有上线决策、模型选型、prompt 迭代，都建在沙子上。

---

## 二、现有工具解决了什么，没解决什么

我调研了一圈（LangSmith、Langfuse、Braintrust、DeepEval、RAGAS、Promptfoo、AgentBench、TraceReplay、Chronicle……），发现：

| 工具类型 | 解决了 | 没解决 |
|---|---|---|
| 观测平台（LangSmith/Langfuse） | tracing + 监控 | 不检验 judge 本身可信度 |
| 评测库（DeepEval/RAGAS） | 用 judge 打分 | judge 可不可信？不管 |
| 回归测试（AgentBench/TraceReplay） | 确定性重放 | 只解决"可复现"，不解决"判得准" |
| judge 偏差工具（judge-bench 等） | 部分偏差检测 | 偏科、无 CI 门禁、无中文 |

**缝隙很清楚：缺一个"一站式 judge 可信度门禁 + CI 集成 + 报告标准"。**

judgeguard 就是填这个缝隙的。

---

## 三、judgeguard 是什么

一句话：**给 LLM-as-a-Judge 打分的"评委监理"**。

你给它一个 judge（任意 LLM 调用函数）+ 一批样本，它输出一份 **judge-card**，告诉你这个 judge 可不可信、哪里会翻车。

### 三把尺子

```
1. 一致性检测  →  这个 judge 稳不稳？
   同一批样本让 judge 重复评 N 次，算分数标准差。

2. 偏差审计    →  有没有系统性偏见？
   交换 A/B 顺序看结论是否翻转（位置偏差）
   对比长短答案（冗长偏差）
   检查自评（自偏好）

3. 人工校准    →  打分和人工对得上吗？
   用一批人工标注，算 judge 分与人工分的 Spearman 相关和 MAE。
```

`build_card` 把三者合成一个 `trust_score`（0-1），并给出 PASS / FAIL。

### 输出长这样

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

一眼看懂：这个 judge 能不能信、哪里会翻车。

---

## 四、30 秒上手

```bash
pip install judgeguard
```

```python
from judgeguard import make_openai_judge, Sample, Candidate, build_card, render_text

judge = make_openai_judge()          # 你的 judge，任何 OpenAI 兼容接口都行

card = build_card(
    judge,
    single_samples=[Sample(prompt="解释闭包", candidates=[Candidate(text="...")])],
    pairs=[Sample(prompt="哪个好?", candidates=[Candidate(text="A"), Candidate(text="B")])],
)
print(render_text(card))
```

接任何模型，一行环境变量切换：

```bash
$env:OPENAI_API_KEY="sk-..."
$env:OPENAI_BASE_URL="https://your-gateway/v1"   # 兼容接口
$env:JUDGE_MODEL="gpt-4o"
```

> 本机装了 CodeBuddy 的话**零配置**：自动读取 `~/.codebuddy/models.json`。

---

## 五、进 CI，当门禁

这是 judgeguard 的杀手级场景。PR 里 judge 可信度下降？直接拦住。

```yaml
# .github/workflows/judge.yml
on: [pull_request]
jobs:
  judge-trust:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: ly13915709988/judgeguard@v0
        with:
          config: judgeguard.config.json
          baseline: ci/baseline.json   # 有基线才做对比门禁
          tolerance: "0.05"            # 下降超过 5% 就 fail
```

本地等价：

```bash
python -m judgeguard.cli verify --config judgeguard.config.json --baseline ci/baseline.json
```

`verify` 在可信度下降超过 tolerance 或没过阈值时返回非 0，CI 自动失败。

**这意味着：改 prompt、换模型、调 judge，都会自动跑一次可信度体检，不让静默劣化溜进生产。**

---

## 六、和 LangSmith / DeepEval 什么关系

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

## 七、技术实现要点

- **零依赖**：核心只用 Python 标准库，统计函数（Spearman、Cohen's Kappa）自己实现
- **judge 抽象**：任何 `Callable[[Sample], JudgeResult]` 都能当 judge，不绑定框架
- **judge-card 标准**：JSON 格式，可 diff、可进 CI、可生成 badge
- **合成 judge**：内置可控偏差的合成 judge，无 key 也能跑 demo 和单测

---

## 八、路线图

- [x] 一致性 / 偏差 / 校准三大检测
- [x] judge-card 报告标准（JSON + 文本）
- [x] GitHub Action + CI 门禁
- [x] shields 徽章
- [ ] 中文偏差基准
- [ ] 多模态轨迹评估
- [ ] 评估→优化闭环

---

## 九、为什么做这个

因为我自己就踩过坑：改了个 prompt，judge 分数看起来没变，上线后用户投诉暴增。后来才发现 judge 有位置偏差，换序后结论完全翻转。

**你不是在评估 Agent，你是在用一个不可信的尺子量东西。**
judgeguard 就是那根校准过的标准尺。

---

## 开源地址

https://github.com/ly13915709988/judgeguard

MIT License，欢迎 star + issue + PR。

如果对你有帮助，点个赞让更多人看到。