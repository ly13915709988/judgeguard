# 发布到 GitHub Marketplace（judgeguard action）

本文件是把 judgeguard 变成「可被 `uses:` 调用」的发布清单。

## 1. 仓库结构要求

Marketplace action 要求 action.yml 在仓库根目录（已满足）。发布前确认：

```
judgeguard/                # 仓库根
  action.yml               # ✅ 已存在
  judgeguard/              # Python 包
  .github/workflows/       # CI
  ci/                      # 示例配置
```

## 2. 发布前检查清单

- [ ] `action.yml` 的 `inputs` 有默认值，`runs.using` 为 composite
- [ ] 语义化版本 tag，如 `v0.1.0`
- [ ] README 顶部有徽章 + 用法
- [ ] LICENSE 文件（MIT）
- [ ] 示例 `ci/card.config.json` 可直接跑

## 3. 打 tag 并发布

```bash
git tag v0.1.0
git push origin v0.1.0
```

然后在 GitHub 仓库 Releases 页「Draft a new release」→ 选 tag → 勾选
**Publish this action to the GitHub Marketplace**。

## 4. 发布后验证

在任意仓库创建 `.github/workflows/judge.yml`：

```yaml
name: judge
on: [pull_request]
jobs:
  t:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: judgeguard/judgeguard@v0
        with:
          config: judgeguard.config.json
```

## 5. 引流钩子（badge）

README 嵌入（把 URL 换成你仓库的 raw 链接）：

```markdown
![judge-trust](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/ly13915709988/judgeguard/main/ci/judge-badge.json)
```

CI 每次运行会重新生成 `judge-badge.json`，提交回仓库即自动更新徽章。

## 6. 变现衔接（Open Core）

- 开源版：CLI + Action + badge（引流）
- 企业版：私有化部署、团队权限、审计日志、SSO（付费）
- 在 README 留 `enterprise@judgeguard.dev` 承接线索