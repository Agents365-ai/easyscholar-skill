# easyscholar-skill：用 easyScholar API 查询期刊等级

[![License: MITNC-1.0](https://img.shields.io/badge/License-MITNC--1.0-red.svg)](LICENSE)
[![GitHub stars](https://img.shields.io/github/stars/Agents365-ai/easyscholar-skill?style=flat&logo=github)](https://github.com/Agents365-ai/easyscholar-skill/stargazers)
[![GitHub forks](https://img.shields.io/github/forks/Agents365-ai/easyscholar-skill?style=flat&logo=github)](https://github.com/Agents365-ai/easyscholar-skill/network/members)
[![Last Commit](https://img.shields.io/github/last-commit/Agents365-ai/easyscholar-skill?logo=github)](https://github.com/Agents365-ai/easyscholar-skill/commits/main)
[![Agent Skills](https://img.shields.io/badge/Agent%20Skills-compatible-2ea44f)](https://agentskills.io)

[English](README.md) · **中文**

这个 agent 技能通过 [easyScholar](https://www.easyscholar.cc) 开放接口查询期刊等级，包括
JCR 影响因子和分区、中科院分区、新锐学术分区、期刊预警、ESI 学科、EI、CSCD、北大核心、
CSSCI、CCF、ABS/AJG、FT50、UTD24，以及国内高校的期刊目录。可以查一个期刊，也可以查一份列表。

```text
$ python3 <skill-dir>/scripts/easyscholar.py --fields sciif,sci,sciUp,xr "Science & Justice"
Science & Justice  [ok]
  sciif       1.8  (JCR impact factor)
  sci         Q2  (JCR quartile (SCI))
  sciUp       医学4区  (中科院升级版大类分区)
  xr          医学3区  (新锐学术大类分区)
```

脚本不自带期刊数据，所有数值都是查询时从 easyScholar 获取的。本项目与 easyScholar 无关。

本 README 写给人看。Agent 读取的是 `SKILL.md`，其中有完整规则。两者不一致时，以 `SKILL.md` 为准。

## 安装

克隆到 agent 的技能目录：

```bash
# Claude Code
git clone https://github.com/Agents365-ai/easyscholar-skill.git ~/.claude/skills/easyscholar
# OpenClaw
git clone https://github.com/Agents365-ai/easyscholar-skill.git ~/.openclaw/skills/easyscholar
```

其他能读取 [Agent Skills](https://agentskills.io) 格式的 agent 也可以用。脚本也可以脱离 agent
单独运行。下文用 `<skill-dir>` 表示克隆后的路径。

需要 Python 3.9 或更高版本，只用标准库。

## 获取 key

1. 登录 easyScholar，在 <https://www.easyscholar.cc/console/user/open> 复制你的 SecretKey。接口免费。
2. 设置环境变量：

   ```bash
   export EASYSCHOLAR_SECRET_KEY="<你的 key>"
   ```

也可以把 key 写入 `~/.pi/agent/secrets/easyscholar_secret_key`，并把权限设为 600。不要把 key
提交到仓库。接口要求把 key 放在请求网址里，所以也不要分享完整的请求网址。

## 使用

直接问 agent，例如“Nature Medicine 是中科院几区？”或“给这份期刊列表加上影响因子”。
也可以直接运行脚本：

```bash
S=<skill-dir>/scripts/easyscholar.py
python3 $S "Nature Medicine" "J Clin Oncol"          # 核心字段
python3 $S --fields sciif,sci,sciUp,sciUpTop "Cell"  # 指定字段
python3 $S --all "Nature Medicine"                   # 返回的全部字段
python3 $S --format tsv -f journals.txt > ranks.tsv  # 列表文件，每行一个期刊
python3 $S --format json "Cell"                      # 机器可读输出
python3 $S --list-fields                             # 字段代码和含义
```

| 状态 | 含义 |
|---|---|
| `ok` | 所选字段中至少有一个有值 |
| `not_found` | 接口没有这个名称的等级数据 |
| `no_value` | 期刊存在，但所选字段都没有值 |
| `error: ...` | 请求失败，或脚本没有发送请求 |

所有期刊的状态都是 `ok` 时，退出码才是 0。

## 限制

- 接口不提供数据年份。用于正式文件前，请在 JCR 中确认。
- `Q1`（JCR）和 `1区`（中科院或新锐）是不同的体系，引用时要写明是哪一个。
- 没有预警字段，不能证明期刊安全。
- 接口需要期刊名或标准缩写，不支持 ISSN。
- 接口每秒最多 2 次请求，列表中每个期刊约需 0.7 秒。不要同时运行多个脚本。
- 脚本会去掉重复的期刊名，合并结果时请按 `query` 列匹配。
- 脚本直接连接，忽略代理设置。

## 自检

每次修改脚本后运行，不需要联网，也不需要 key：

```bash
python3 <skill-dir>/scripts/easyscholar.py --self-test
```

## 👤 作者

**Agents365-ai**

- GitHub: <https://github.com/Agents365-ai>
- Bilibili: <https://space.bilibili.com/441831884>

## 📄 许可证

[MITNC-1.0](LICENSE)（MIT + NO CLAUDE）：对所有人沿用 MIT 条款，唯独 Anthropic, PBC 及其关联公司和产品不获任何权利。独立用户可以用任何工具运行本 skill，包括 Claude Code（第 2(c) 条）。这是源码可用（source-available）许可，不属于 OSI 认定的开源许可。
