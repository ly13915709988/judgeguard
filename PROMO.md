# judgeguard 发布推广文案

## 1. Hacker News（英文，标题要短）

**Title:** Show HN: Judgeguard – CI gate for LLM-as-a-judge reliability

**Body:**
```
I built judgeguard because I kept making decisions based on LLM-as-a-judge scores without ever verifying the judge itself was trustworthy.

The judge has biases:
- Position bias (favors the first answer)
- Verbosity bias (favors longer answers)
- Self-preference (favors its own outputs)
- Score drift (same input, different scores across runs)
- Miscalibration (judge says 8, human says 5)

judgeguard runs three checks (consistency, bias audit, calibration) and outputs a judge-card with a trust_score. It plugs into CI as a gate — if the judge's reliability drops below baseline, the PR fails.

It's open source (MIT), zero dependencies, works with any OpenAI-compatible endpoint.

Repo: https://github.com/ly13915709988/judgeguard

Would love feedback on the trust_score methodology.
```

---

## 2. Reddit r/LocalLLaMA（英文）

**Title:** Judgeguard: open-source CI gate for LLM-as-a-judge reliability

**Body:**
```
TL;DR: judgeguard audits your LLM judge for position/verbosity/self-preference bias, score drift, and human calibration — then gates CI on it.

I kept seeing people (including myself) trust judge scores without checking if the judge was biased. Built this to catch that.

- 3 checks: consistency, bias audit, calibration
- Outputs a judge-card (JSON) with trust_score 0-1
- GitHub Action: PR fails if reliability drops > tolerance
- Zero deps, works with any OpenAI-compatible API (Ollama, vLLM, GPT-4o, Claude, local)

Repo: https://github.com/ly13915709988/judgeguard

Happy to answer questions about the methodology.
```

---

## 3. 掘金（中文）

**标题：** 你的 AI 评委自己可信吗？我用 judgeguard 给 LLM-as-a-Judge 做体检

**正文：**
```
你在用 GPT-4o 给 Agent 输出打分做上线决策，但你有没有想过——这个裁判本身可能是个惯犯？

位置偏差、冗长偏差、自偏好、分数漂移、不校准……这些都在悄悄影响你的决策。

judgeguard 就是给 judge 做体检的工具：
- 一致性检测：同一答案多次打分，看波动
- 偏差审计：交换顺序/对比长短/检查自评
- 人工校准：judge 分 vs 人工分的相关性

输出一份 judge-card，一个 trust_score 告诉你可不可信。能接 CI 当门禁，PR 里可信度下降就拦住。

开源 MIT，零依赖，接任何 OpenAI 兼容接口。
https://github.com/ly13915709988/judgeguard
```

---

## 4. V2EX（中文）

**标题：** judgeguard — 给 LLM-as-a-Judge 做可信度体检的开源工具

**正文：**
```
用 LLM 给 Agent 输出打分很普遍，但 judge 本身有位置偏差、冗长偏差、自偏好、分数漂移等问题，没人验证。

judgeguard 跑三项检测（一致性/偏差/校准），输出 judge-card + trust_score，可接 CI 门禁。零依赖，MIT，接任何 OpenAI 兼容接口。

https://github.com/ly13915709988/judgeguard
```

---

## 5. Twitter/X（英文，thread）

```
1/ Your LLM judge has biases it doesn't tell you about:

🎯 Position bias (favors first answer)
📏 Verbosity bias (favors longer)
🪞 Self-preference (favors itself)
🎢 Score drift (8 today, 6 tomorrow)

You're making decisions on a rigged scale.

2/ I built judgeguard to fix this. It runs 3 checks:
• Consistency (score stability)
• Bias audit (position/verbosity/self)
• Calibration (vs human labels)

Outputs a trust_score. Plugs into CI.

3/ Open source, zero deps, works with any OpenAI-compatible endpoint.

https://github.com/ly13915709988/judgeguard

Star if you've ever been burned by a flaky judge.
```