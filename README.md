[English](README.md) | [中文](README.zh.md)

# judgeguard

![judge-trust](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/ly13915709988/judgeguard/main/ci/judge-badge.json)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![CI](https://github.com/ly13915709988/judgeguard/actions/workflows/ci.yml/badge.svg)](https://github.com/ly13915709988/judgeguard/actions)
[![PyPI](https://img.shields.io/badge/pypi-judgeguard-blue)](https://pypi.org/project/judgeguard/)

> **Can your AI judge be trusted?**
> judgeguard is the "judge supervisor" for LLM-as-a-Judge — in 3 minutes it tells you whether the judge scoring your Agent is actually reliable.

---

## Why you need it

You ask GPT-4o to score your Agent's outputs, then make release decisions based on those scores.
But have you ever wondered — **the referee itself may be a repeat offender?**

```
❌ Put answer A first   → judge favors A            (position bias)
❌ Write a longer answer → judge gives a higher score (verbosity bias)
❌ Let a model judge its own output → it scores itself high (self-preference)
❌ Same answer          → 8 today, 6 tomorrow        (score drift)
❌ Judge says 8         → human says 5               (miscalibration)
```

**You are not evaluating the Agent — you are measuring with an untrustworthy ruler.**
Every release decision, model choice, and prompt iteration is built on sand.

judgeguard is that **calibrated standard ruler**.

---

## 30-second quickstart

```bash
pip install judgeguard
```

```python
from judgeguard import make_openai_judge, Sample, Candidate, build_card, render_text

judge = make_openai_judge()          # your judge (GPT-4o / Claude / local models all work)

card = build_card(
    judge,
    single_samples=[Sample(prompt="explain closures", candidates=[Candidate(text="...")])],
    pairs=[Sample(prompt="which is better?", candidates=[Candidate(text="A"), Candidate(text="B")])],
)
print(render_text(card))
```

Output looks like:

```
========================================================
 judge-card : openai:gpt-4o
========================================================
 [Consistency] repeats=3 mean_std=0.31 -> stable
 [Bias]        position=+0.50 verbosity=-0.20 self=+0.10 flips=3
 [Calibration] spearman=0.85 mae=0.62 reliability=0.81 -> trustworthy
--------------------------------------------------------
 Overall trust_score = 0.74
 Gate result        -> PASS
========================================================
```

**At a glance: can this judge be trusted, and where will it fail?**

---

## Install & test

```bash
pip install judgeguard          # PyPI
# or from source
git clone https://github.com/ly13915709988/judgeguard.git
cd judgeguard
python -m pip install -e .
python -m unittest discover -s tests
```

## Three rulers that measure trustworthiness

| Check | Question answered | Key metric |
|---|---|---|
| **Consistency** | Is this judge stable? | Std. dev. across repeated scores |
| **Bias audit** | Systematic bias? | Position / verbosity / self-preference bias, flip count |
| **Calibration** | Do scores match humans? | Spearman correlation, MAE, reliability |

`build_card` fuses the three into a single `trust_score` (0-1) and a PASS / FAIL verdict.

---

## Gate it in CI

Judge trustworthiness dropped in a PR? Block it before it ships.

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
          baseline: ci/baseline.json   # comparison gate only when a baseline exists
          tolerance: "0.05"            # fail if drop exceeds 5%
```

Local equivalent:

```bash
python -m judgeguard.cli verify --config judgeguard.config.json --baseline ci/baseline.json
```

---

## Works with any model

OpenAI / Claude / local Ollama / vLLM / any OpenAI-compatible endpoint, switched by one env var:

```bash
$env:OPENAI_API_KEY="sk-..."
$env:OPENAI_BASE_URL="https://your-gateway/v1"   # compatible endpoint
$env:JUDGE_MODEL="gpt-4o"
```

> If CodeBuddy is installed locally, **zero config**: it auto-reads `~/.codebuddy/models.json`.

---

## Relationship with LangSmith / DeepEval?

They are tools that **score using a judge**; judgeguard **audits the judge itself**.
judgeguard sits upstream of them — complementary, not competing.

```
Your Agent output
   ↓
LangSmith / DeepEval  ← score with a judge
   ↓
judgeguard           ← audit whether that judge is trustworthy  ✅ this is our layer
```

---

## Who uses it

- AI teams: prove to bosses/clients that "our quality evaluation is trustworthy"
- Open-source projects: guard judge quality in CI, no silent prompt regressions
- Enterprises: private deploy + audit logs + SSO ([Enterprise](#enterprise))

---

## Roadmap

- [x] Three checks: consistency / bias / calibration
- [x] judge-card report standard (JSON + text)
- [x] GitHub Action + CI gate
- [x] shields badge
- [ ] Chinese bias benchmark
- [ ] Multimodal trajectory evaluation
- [ ] Eval → optimize closed loop

Stars, issues, and PRs welcome.

---

## Suite: three complementary projects

| Project | Focus |
|---|---|
| **judgeguard** | LLM-as-a-Judge supervisor: audit judge trustworthiness |
| **privy** | Single-cloud privacy sharding proxy: split + noise + decoy |
| **local-first** | Local feature extraction: cloud never sees raw data |

Can be used together.

---

## Enterprise

Private deploy, team permissions, audit logs, SSO?
📧 enterprise@judgeguard.dev

---

## Sponsorship

If judgeguard saved you time debugging a judge, consider sponsoring:

| Tier | Price | Perks |
|---|---|---|
| ☕ Coffee | $5/mo | Your name in README acknowledgements |
| 🚀 Supporter | $20/mo | Priority issue response + your logo on README |
| 🏢 Enterprise sponsor | $100/mo | 1 hour private-deploy consult + enterprise discount |

👉 [Open Collective](https://opencollective.com/li-yong)

---

## License

MIT
