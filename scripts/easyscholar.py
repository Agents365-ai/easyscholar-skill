#!/usr/bin/env python3
"""Query journal ranks from the easyScholar open API. Standard library only."""
import argparse
import csv
import http.client
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

URL = "https://www.easyscholar.cc/open/getPublicationRank"
KEY_FILE = Path.home() / ".pi/agent/secrets/easyscholar_secret_key"
INTERVAL = 0.55  # seconds between requests; the documented limit is 2 per second
CORE = ["sciif", "sciif5", "jci", "sci", "ssci", "sciUp", "sciUpSmall", "sciUpTop",
        "xr", "xrSmall", "xrTop", "sciwarn", "xrWarn", "esi"]
CUSTOM = ["one", "two", "three", "four", "five"]
FIELDS = {
    "sciif": "JCR impact factor", "sciif5": "JCR 5-year impact factor",
    "jci": "JCR Journal Citation Indicator", "sci": "JCR quartile (SCI)",
    "ssci": "JCR quartile (SSCI)", "esci": "ESCI (Clarivate JCR)",
    "sciUp": "中科院升级版大类分区", "sciUpSmall": "中科院升级版小类分区",
    "sciUpTop": "中科院升级版 Top", "sciBase": "中科院基础版分区",
    "sciwarn": "中科院预警", "xr": "新锐学术大类分区", "xrSmall": "新锐学术小类分区",
    "xrTop": "新锐学术 Top", "xrWarn": "新锐学术预警", "esi": "ESI subject",
    "ahci": "A&HCI", "eii": "EI", "cscd": "中国科学引文数据库", "pku": "北大中文核心",
    "cssci": "南大核心", "zhongguokejihexin": "中国科技核心", "ccf": "中国计算机学会",
    "ajg": "Academic Journal Guide (ABS)", "fms": "FMS", "ft50": "FT50", "utd24": "UTD24",
    "swufe": "西南财经大学", "cufe": "中央财经大学", "uibe": "对外经济贸易大学",
    "sdufe": "山东财经大学", "xdu": "西安电子科技大学", "swjtu": "西南交通大学",
    "ruc": "中国人民大学", "xmu": "厦门大学", "sjtu": "上海交通大学", "fdu": "复旦大学",
    "hhu": "河海大学", "scu": "四川大学", "cqu": "重庆大学", "nju": "南京大学",
    "xju": "新疆大学", "cug": "中国地质大学", "cju": "长江大学", "zju": "浙江大学",
    "cpu": "中国药科大学",
}


class ApiError(Exception):
    pass


def load_key():
    key = os.environ.get("EASYSCHOLAR_SECRET_KEY", "").strip()
    if not key and KEY_FILE.is_file():
        key = KEY_FILE.read_text().strip()
    if not key:
        sys.exit(f"No SecretKey. Set EASYSCHOLAR_SECRET_KEY or write it to {KEY_FILE}")
    return key


def parse(payload):
    """Return (official ranks, custom ranks) from one API response."""
    if not isinstance(payload, dict):
        raise ApiError("unexpected response, not a JSON object")
    if payload.get("code") != 200:
        raise ApiError(f"{payload.get('code')} {payload.get('msg')}")
    data = payload.get("data") or {}
    official = (data.get("officialRank") or {}).get("all") or {}
    custom_data = data.get("customRank") or {}
    info = {i["uuid"]: i for i in custom_data.get("rankInfo") or []}
    custom = {}
    for item in custom_data.get("rank") or []:
        uuid, _, level = item.partition("&&&")
        if uuid in info and level in ("1", "2", "3", "4", "5"):
            custom[info[uuid]["abbName"]] = info[uuid].get(CUSTOM[int(level) - 1] + "RankText")
    return official, custom


def fetch(name, key):
    query = urllib.parse.urlencode({"secretKey": key, "publicationName": name})
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    # Never put the exception URL in a message: it contains the key.
    try:
        with opener.open(f"{URL}?{query}", timeout=20) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        raise ApiError(f"HTTP {e.code}") from None
    except (OSError, ValueError, http.client.HTTPException) as e:
        raise ApiError(f"request failed: {type(e).__name__}") from None


def lookup(name, key):
    row = {"query": name, "status": "ok", "ranks": {}, "custom": {}}
    if re.fullmatch(r"\d{4}-?\d{3}[\dXx]", name):
        row["status"] = "error: ISSN is not supported, use the journal name"
        return row
    try:
        row["ranks"], row["custom"] = parse(fetch(name, key))
    except ApiError as e:
        row["status"] = f"error: {e}"
        return row
    if not row["ranks"] and not row["custom"]:
        row["status"] = "not_found"
    return row


def lookup_all(names, key):
    rows = []
    for i, name in enumerate(names):
        if i:
            time.sleep(INTERVAL)
        rows.append(lookup(name, key))
        if rows[-1]["status"].startswith("error: 40002"):  # bad key: later requests fail too
            rows += [{"query": n, "status": "error: not queried, the key was rejected",
                      "ranks": {}, "custom": {}} for n in names[i + 1:]]
            break
    return rows


def mark_no_value(rows, fields):
    """Do not let a journal without any selected field pass as ok."""
    for r in rows:
        if r["status"] == "ok" and not any(f in r["ranks"] for f in fields):
            r["status"] = "no_value"


def split_fields(text):
    return [f.strip() for f in text.split(",") if f.strip()]


def split_names(text):
    """One name per line, without a byte order mark, blank lines, or duplicates."""
    lines = text.removeprefix("\ufeff").splitlines()
    return list(dict.fromkeys(n.strip() for n in lines if n.strip()))


def self_test():
    ok = {"code": 200, "data": {
        "customRank": {"rankInfo": [{"uuid": "9", "abbName": "DUFE", "threeRankText": "B"}],
                       "rank": ["9&&&3"]},
        "officialRank": {"all": {"sciif": "52.3"}, "select": {}}}}
    assert parse(ok) == ({"sciif": "52.3"}, {"DUFE": "B"})
    miss = {"code": 200, "data": {"customRank": {"rankInfo": [], "rank": []},
                                  "officialRank": {"all": None, "select": None}}}
    assert parse(miss) == ({}, {})
    for bad in ({"code": 40002, "msg": "Key错误", "data": None}, None, []):
        try:
            parse(bad)
        except ApiError:
            continue
        raise AssertionError(f"no ApiError for {bad!r}")
    rows = [{"status": "ok", "ranks": {"sciif": "1"}}, {"status": "ok", "ranks": {"esi": "x"}}]
    mark_no_value(rows, ["sciif", "sci"])
    assert [r["status"] for r in rows] == ["ok", "no_value"]
    assert split_fields("sciif, sci,") == ["sciif", "sci"]
    assert split_names("\ufeffCell\n\nImmunity\nCell\n") == ["Cell", "Immunity"]
    assert lookup("1078-8956", "unused")["status"].startswith("error: ISSN")
    print("self-test passed")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("names", nargs="*", help="journal names or standard abbreviations")
    p.add_argument("-f", "--file", help="text file with one journal per line, - for stdin")
    p.add_argument("--fields", help="comma-separated field codes (default: core set)")
    p.add_argument("--all", action="store_true", help="show every returned field")
    p.add_argument("--format", choices=["text", "tsv", "json"], default="text")
    p.add_argument("--list-fields", action="store_true", help="print field codes and exit")
    p.add_argument("--self-test", action="store_true", help="offline check, no key needed")
    a = p.parse_args()

    if a.self_test:
        return self_test()
    if a.list_fields:
        for code, label in FIELDS.items():
            print(f"{code}\t{label}")
        return 0
    fields = split_fields(a.fields or "") or CORE
    unknown = [f for f in fields if f not in FIELDS]
    if unknown:
        p.error(f"unknown fields: {', '.join(unknown)} (see --list-fields)")

    names = list(a.names)
    if a.file:
        names += split_names((sys.stdin if a.file == "-" else open(a.file, encoding="utf-8")).read())
    names = split_names("\n".join(names))
    if not names:
        p.error("give at least one journal name or --file")

    rows = lookup_all(names, load_key())
    if not a.all:
        mark_no_value(rows, fields)
    else:
        returned = {f for r in rows for f in r["ranks"]}
        fields = [f for f in FIELDS if f in returned] + sorted(returned - set(FIELDS))
    if a.format == "json":
        for r in rows:
            r["ranks"] = {f: r["ranks"][f] for f in fields if f in r["ranks"]}
        print(json.dumps(rows, ensure_ascii=False, indent=2))
    elif a.format == "tsv":
        w = csv.writer(sys.stdout, delimiter="\t", lineterminator="\n")
        w.writerow(["query", "status", *fields, "custom"])
        for r in rows:
            custom = "; ".join(f"{k} {v}" for k, v in r["custom"].items())
            w.writerow([r["query"], r["status"], *(r["ranks"].get(f, "") for f in fields), custom])
    else:
        for r in rows:
            print(f"{r['query']}  [{r['status']}]")
            for f in fields:
                if f in r["ranks"]:
                    print(f"  {f:<12}{r['ranks'][f]}  ({FIELDS.get(f, 'undocumented')})")
                elif a.fields and not a.all and r["status"] in ("ok", "no_value"):
                    print(f"  {f:<12}no value  ({FIELDS[f]})")
            for k, v in r["custom"].items():
                print(f"  custom      {k} {v}")
    return 0 if all(r["status"] == "ok" for r in rows) else 1


if __name__ == "__main__":
    sys.exit(main())
