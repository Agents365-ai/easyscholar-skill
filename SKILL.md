---
name: easyscholar
description: >-
  Look up journal ranks on easyScholar (easyscholar.cc) through its open API:
  JCR impact factor, 5-year impact factor, JCI and quartile, 中科院分区 (major
  and minor category, Top, warning list), 新锐学术分区, ESI subject, EI, CSCD,
  北大核心, CSSCI, CCF, ABS/AJG, FT50, UTD24, and Chinese university journal
  lists. Handles one journal or a list. Use for "影响因子", "中科院分区",
  "几区", "是不是 Top 期刊", "期刊预警", "JCR 分区", "期刊等级", "easyScholar",
  or to add ranks to a list of journals or papers. Prefer it over journal-if
  for a JCR impact factor or any Chinese partition. Not for article-level
  citations, and not for a search by topic: the API needs a journal name.
license: LicenseRef-MITNC-1.0
homepage: https://github.com/Agents365-ai/easyscholar-skill
---

# easyScholar

One script calls `https://www.easyscholar.cc/open/getPublicationRank`. The API
is free, needs a SecretKey, and permits 2 requests per second. In the commands,
`<skill-dir>` is the directory that contains this file.

```bash
S=<skill-dir>/scripts/easyscholar.py
python3 $S "Nature Medicine" "J Clin Oncol"          # core fields
python3 $S --fields sciif,sci,sciUp,sciUpTop "Cell"  # selected fields
python3 $S --all "Nature Medicine"                   # all returned fields
python3 $S --format tsv -f journals.txt > ranks.tsv  # one journal per line
python3 $S --list-fields                             # field codes and meanings
```

`--format json` gives machine-readable output. The exit code is 1 if one or more
journals have a status other than `ok`:

| Status | Meaning |
|---|---|
| `not_found` | The API has no ranks for this name |
| `no_value` | The journal exists, but none of the selected fields has a value |
| `error: ...` | The request failed, or the script did not send it |

- **Time.** The script waits between requests, so a list takes approximately
  0.7 s for each journal. Do not run copies in parallel. For more than 25
  journals, run the script in the background.
- **Duplicates.** The script removes duplicate names, so the output can have
  fewer rows than the input. Join on the `query` column, not on the row number.
- **Proxy.** The script connects directly and ignores the system proxy and the
  proxy environment variables.

## Key

The script reads `EASYSCHOLAR_SECRET_KEY`, then
`~/.pi/agent/secrets/easyscholar_secret_key` (mode 600). Never print the key,
and never show a full request URL, because the key is in the query string.

If the API returns `40002 Key错误`, ask the user to copy the key from
<https://www.easyscholar.cc/console/user/open> into that file. The skill does
not need the website cookies.

## Main fields

| Code | Meaning |
|---|---|
| `sciif`, `sciif5`, `jci` | JCR impact factor, 5-year impact factor, JCI |
| `sci`, `ssci` | JCR quartile |
| `sciUp`, `sciUpSmall`, `sciUpTop` | 中科院升级版: major category, minor category, Top |
| `sciBase` | 中科院基础版 |
| `xr`, `xrSmall`, `xrTop` | 新锐学术: major category, minor category, Top |
| `sciwarn`, `xrWarn` | Warning lists: 中科院, 新锐学术 |

## Read the result correctly

- **The API gives no data year.** Report the value as "easyScholar, queried on
  <date>". Do not state a JCR or 中科院 edition year. For a formal document,
  tell the user to confirm the value in JCR.
- **`Q1` and `1区` are different systems.** Always name the system. 中科院 and
  新锐 can also disagree: Science & Justice is 医学4区 in `sciUp` and 医学3区 in
  `xr`.
- **An absent field means that easyScholar has no value.** Do not report it as
  zero. An absent warning field is not proof that a journal is safe.
- **`not_found` is not proof that a journal has no rank.** The name must be
  correct: `Nature Medicin` finds nothing. Case, `&` or `and`, and standard
  abbreviations (`PNAS`, `J Clin Oncol`) work. Try the full official name next.
- **The API does not return the matched journal name.** If a name is ambiguous,
  use the full official name.
- **Do not use an ISSN.** The API replies with success but gives unrelated
  partial data. The script rejects ISSNs.
- **Do not fill a missing value from memory.** The
  [`journal-if`](https://github.com/Agents365-ai/journal-if) skill, if it is
  installed, has a bundled table of JCR impact factors with a data year and a
  status for each row. Use it when the user needs the year, and report both.
  Rows with the status `easyscholar` came from this API and their year is
  inferred, so they are not an independent check. For other journals,
  `journal-if` gives an OpenAlex value. Label that value as approximate, not
  as JCR.

## API facts

Checked on 2026-12-24 against the document on the console page and live calls.

- `GET` with `secretKey` and `publicationName` (URL-encoded).
- `data.officialRank.all` has all ranks. `data.officialRank.select` has only the
  datasets that the user selected in the browser extension. The script uses `all`.
- `data.customRank` has user-made datasets. Each `rank` item is
  `<uuid>&&&<1-5>`, and the script converts it to the dataset name and level text.
- An unknown journal returns `code: 200` with `all: null`. An empty name returns
  `40004`. An incorrect key returns `40002`.

After an edit to the script, run `python3 $S --self-test` (offline).
