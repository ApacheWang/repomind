# repomind

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.9+-blue.svg" alt="Python 3.9+">
  <img src="https://img.shields.io/badge/License-MIT-green.svg" alt="MIT License">
  <img src="https://img.shields.io/badge/CLI-Tool-orange.svg" alt="CLI Tool">
  <img src="https://img.shields.io/badge/AI-Powered-purple.svg" alt="AI Powered">
</p>

> **终端中的 AI 驱动 Git 仓库智能分析工具。** 扫描任意代码仓库，秒级获取代码健康度、架构、依赖和风险洞察。

[**English**](README.md) | **中文**

---

## ✨ 功能特性

- 🔍 **代码健康分析** — 复杂度指标、代码异味、重复度检测
- 🏗️ **架构检测** — 自动识别项目结构、设计模式、技术栈
- 📊 **依赖审计** — 追踪依赖项，标记过时/有漏洞的包
- 🤖 **AI 摘要** — 生成智能项目摘要和 README 草稿
- 🚨 **风险检测** — 发现硬编码密钥、安全反模式等隐患
- 📋 **精美报告** — 终端富文本输出 + 可导出 Markdown/JSON
- ⚡ **极速运行** — Python 实现，零重依赖，适配任意仓库规模
- 🔌 **插件扩展** — 内置插件系统，支持自定义分析器和格式化器

## 🚀 快速开始

```bash
# 安装
pip install repomind

# 分析当前目录
repomind analyze .

# 分析远程仓库
repomind analyze https://github.com/user/repo

# 生成完整报告
repomind report . --output report.md

# 检查密钥和安全风险
repomind audit . --severity high
```

## 📸 效果演示

```
$ repomind analyze .

  ╔══════════════════════════════════════════════════════╗
  ║                  🧠 RepoMind v0.1.0                  ║
  ║         AI-Powered Repository Intelligence          ║
  ╚══════════════════════════════════════════════════════╝

  📁 分析中: my-project
  ├─ 📝 文件数: 1,247
  ├─ 📝 代码行数: 89,432
  ├─ 🗂️ 语言: Python (72%), TypeScript (18%), Shell (7%), 其他 (3%)
  ├─ 🔧 技术栈: FastAPI, React, PostgreSQL, Redis, Docker
  └─ 📦 依赖: 142 个 (23 ⚠️ 过时, 2 🔴 有漏洞)

  🏥 健康评分: 78/100
  ├─ ✅ 复杂度: 良好 (平均圈复杂度: 4.2)
  ├─ ⚠️ 重复度: 12.3% (3 个文件重复率 > 50%)
  ├─ ✅ 测试覆盖率: 67% (目标: 80%)
  └─ ✅ 文档: README 已存在, 3/5 模块有文档

  🚨 安全问题: 3 个
  ├─ 🔴 高危: src/config.py:42 发现硬编码 API Key
  ├─ 🟡 中危: src/db/query.py:118 存在 SQL 注入风险
  └─ 🟡 中危: PyYAML 过时 (6.0 → 6.0.1 CVE-2020-14343)

  💡 AI 摘要:
  这是一个使用 FastAPI 后端 + React 前端的全栈 Web 应用。
  项目遵循 MVC 架构但缺少全面的测试。
  建议补充集成测试并更新有漏洞的依赖。

  ⏱️ 分析完成，耗时 2.3s
```

## 🛠️ 安装方式

### PyPI 安装（推荐）

```bash
pip install repomind
```

### 从源码安装

```bash
git clone https://github.com/ApacheWang/repomind.git
cd repomind
pip install -e .
```

## 📖 使用指南

### 分析仓库

```bash
# 当前目录
repomind analyze .

# 指定路径
repomind analyze /path/to/repo

# 远程仓库（自动克隆到临时目录）
repomind analyze https://github.com/user/repo
```

### 生成完整报告

```bash
# Markdown 格式
repomind report . --format markdown --output report.md

# JSON 格式（适合 CI/CD 集成）
repomind report . --format json --output report.json
```

### 安全审计

```bash
# 所有级别问题
repomind audit .

# 仅高危
repomind audit . --severity high

# 包含依赖漏洞
repomind audit . --include-deps
```

### AI 功能（需要 API Key）

```bash
# 设置 API Key
export REPO_MIND_API_KEY=sk-xxx

# AI 生成项目摘要
repomind ai summary .

# AI 生成 README
repomind ai readme .

# AI 解释代码文件
repomind ai explain src/core/engine.py
```

## 🔌 插件开发

通过简洁的插件接口创建自定义分析器：

```python
# my_plugin.py
from repomind.plugin import AnalyzerPlugin

class MyAnalyzer(AnalyzerPlugin):
    name = "my-analyzer"
    description = "我的自定义分析器"

    def analyze(self, repo_path: str) -> dict:
        # 你的分析逻辑
        return {"metric": "value"}

    def format_result(self, result: dict) -> str:
        return f"自定义结果: {result}"
```

## 🎯 为什么选择 RepoMind？

| 特性 | RepoMind | 其他工具 |
|------|----------|----------|
| 无需注册账号 | ✅ | ❌ (SonarQube, CodeClimate) |
| 离线运行 | ✅ | ❌ |
| 零配置 | ✅ | ❌ |
| AI 智能洞察 | ✅ | 有限 |
| 1 秒内完成设置 | ✅ | ❌ |
| 开源免费 | ✅ | 💰💰💰 |

## 🛡️ 安全扫描能力

RepoMind 内置多种安全检测规则：

| 检测类型 | 说明 |
|---------|------|
| 🔑 硬编码密钥 | AWS Key、GitHub Token、Slack Token、Google API Key |
| 🔒 私钥泄露 | RSA/EC/DSA/SSH 私钥文件 |
| 🗄️ 数据库连接串 | 含凭据的 MongoDB/MySQL/Postgres/Redis URL |
| 💉 SQL 注入 | 字符串拼接构建查询的危险模式 |
| 🐍 代码注入 | eval()、pickle.loads() 等危险调用 |
| ⚙️ 命令注入 | subprocess shell=True 模式 |
| 🐛 调试模式 | 生产代码中启用的 debug 模式 |
| 📄 敏感文件 | .env、credentials.json、.htpasswd 等 |

## 🤝 参与贡献

欢迎贡献代码！请先阅读 [贡献指南](CONTRIBUTING.md)。

1. Fork 本仓库
2. 创建特性分支 (`git checkout -b feature/amazing`)
3. 提交改动 (`git commit -m 'Add amazing feature'`)
4. 推送分支 (`git push origin feature/amazing`)
5. 发起 Pull Request

## 📄 开源协议

本项目基于 MIT 协议开源 — 详见 [LICENSE](LICENSE) 文件。

## 🙏 鸣谢

- 灵感来源于 [cloc](https://github.com/AlDanial/cloc)、[radare2](https://github.com/radareorg/radare2)、[SonarQube](https://www.sonarqube.org/)
- 基于 [Click](https://click.palletsprojects.com/) 和 [Rich](https://rich.readthedocs.io/) 构建

---

<p align="center">
  由 <a href="https://github.com/ApacheWang">ApacheWang</a> 用 ❤️ 打造
  <br>
  如果觉得有用，请给个 ⭐！
</p>
