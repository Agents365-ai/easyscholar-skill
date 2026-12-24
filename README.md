# easyscholar-skill: journal ranks from the easyScholar API

[![License: MITNC-1.0](https://img.shields.io/badge/License-MITNC--1.0-red.svg)](LICENSE)
[![GitHub stars](https://img.shields.io/github/stars/Agents365-ai/easyscholar-skill?style=flat&logo=github)](https://github.com/Agents365-ai/easyscholar-skill/stargazers)
[![GitHub forks](https://img.shields.io/github/forks/Agents365-ai/easyscholar-skill?style=flat&logo=github)](https://github.com/Agents365-ai/easyscholar-skill/network/members)
[![Last Commit](https://img.shields.io/github/last-commit/Agents365-ai/easyscholar-skill?logo=github)](https://github.com/Agents365-ai/easyscholar-skill/commits/main)
[![Agent Skills](https://img.shields.io/badge/Agent%20Skills-compatible-2ea44f)](https://agentskills.io)

**English** · [中文](README_CN.md)

This agent skill gets journal ranks from the [easyScholar](https://www.easyscholar.cc)
open API: JCR impact factor and quartile, 中科院分区 (CAS partition), 新锐学术分区,
warning lists, ESI subject, EI, CSCD, 北大核心, CSSCI, CCF, ABS/AJG, FT50, UTD24, and
the journal lists of Chinese universities. It accepts one journal or a list.

```text
$ python3 <skill-dir>/scripts/easyscholar.py --fields sciif,sci,sciUp,xr "Science & Justice"
Science & Justice  [ok]
  sciif       1.8  (JCR impact factor)
  sci         Q2  (JCR quartile (SCI))
  sciUp       医学4区  (中科院升级版大类分区)
  xr          医学3区  (新锐学术大类分区)
```

The script contains no journal data. All values come from easyScholar at the time of the
query. This project is not affiliated with easyScholar.

This README is for people. Agents load `SKILL.md`, which has the full rules. If the two
disagree, use `SKILL.md`.

## Install

Clone the repository into the skills directory of your agent:

```bash
# Claude Code
git clone https://github.com/Agents365-ai/easyscholar-skill.git ~/.claude/skills/easyscholar
# OpenClaw
git clone https://github.com/Agents365-ai/easyscholar-skill.git ~/.openclaw/skills/easyscholar
```

Other agents that read the [Agent Skills](https://agentskills.io) format can also use it.
You can also run the script without an agent. `<skill-dir>` is the path of the clone.

The script needs Python 3.9 or later. It uses only the standard library.

## Get a key

1. Sign in to easyScholar and copy your SecretKey from
   <https://www.easyscholar.cc/console/user/open>. The API is free.
2. Set the environment variable:

   ```bash
   export EASYSCHOLAR_SECRET_KEY="<your key>"
   ```

As an alternative, write the key to `~/.pi/agent/secrets/easyscholar_secret_key` and set
its mode to 600. Do not commit the key. The API puts the key in the request URL, so do
not share a full request URL.

## Use

Ask your agent, for example: "What is the 中科院分区 of Nature Medicine?" or "Add impact
factors to this list of journals." You can also run the script directly:

```bash
S=<skill-dir>/scripts/easyscholar.py
python3 $S "Nature Medicine" "J Clin Oncol"          # core fields
python3 $S --fields sciif,sci,sciUp,sciUpTop "Cell"  # selected fields
python3 $S --all "Nature Medicine"                   # all returned fields
python3 $S --format tsv -f journals.txt > ranks.tsv  # one journal per line
python3 $S --format json "Cell"                      # machine-readable output
python3 $S --list-fields                             # field codes and meanings
```

| Status | Meaning |
|---|---|
| `ok` | One or more of the selected fields have a value |
| `not_found` | The API has no ranks for this name |
| `no_value` | The journal exists, but none of the selected fields has a value |
| `error: ...` | The request failed, or the script did not send it |

The exit code is 0 only if all journals have the status `ok`.

## Limits

- The API gives no data year. Confirm a value in JCR before you use it in a formal document.
- `Q1` (JCR) and `1区` (中科院 or 新锐) are different systems. Always name the system.
- An absent warning field is not proof that a journal is safe.
- The API needs a journal name or a standard abbreviation. It does not accept an ISSN.
- The API permits 2 requests per second. A list takes approximately 0.7 s for each
  journal. Do not run copies in parallel.
- The script removes duplicate names. Join the output on the `query` column.
- The script connects directly and ignores proxy settings.

## Self-check

Run this command after each change to the script. It does not need a network or a key:

```bash
python3 <skill-dir>/scripts/easyscholar.py --self-test
```

## 👤 Author

**Agents365-ai**

- GitHub: <https://github.com/Agents365-ai>
- Bilibili: <https://space.bilibili.com/441831884>

## 📄 License

[MITNC-1.0](LICENSE) (MIT + NO CLAUDE): MIT terms for everyone except Anthropic, PBC, its affiliates and its products, which get no rights. Independent users may run the skill with any tool, Claude Code included (section 2(c)). This is a source-available license, not OSI open source.
