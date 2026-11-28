#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""check_output.py — 提交前终检 result.json(硬门槛,交付前最后一道闸)。

检查项(对应题面"Skill 运行后的输出要求"逐条):
    1) result.json 存在且为合法 JSON,UTF-8
    2) case_id 存在且与 case.json 一致
    3) output_contract 全部字段在顶层存在,类型与声明一致,非空字符串
    4) status ∈ {success, partial, cannot_determine, refused};
       partial/cannot_determine/refused 必须带非空 status_reason
    5) uncertainties 是数组(可空,但必须显式存在)
    6) nanopubs 非空数组(成功状态时),每条含 np_id / assertion.text /
       assertion.predicate / evidence.quote / evidence.page
    7) nanopubs.jsonl 存在且逐行可解析,行数 = nanopub_count
    8) nanopub-report.md 存在
    9) evidence 数组结构与 quote/page 齐(能否回原文由 validate_nanopubs.py 负责,
       此处查结构)

用法:
    python check_output.py <case.json> <out_dir>
退出码: 0 通过;1 存在失败(逐条列出);2 用法错误。
"""
from __future__ import annotations

import json
import os
import sys

VALID_STATUS = {"success", "partial", "cannot_determine", "refused"}
TYPE_CHECK = {
    "string": lambda v: isinstance(v, str),
    "array": lambda v: isinstance(v, list),
    "number": lambda v: isinstance(v, (int, float)) and not isinstance(v, bool),
    "integer": lambda v: isinstance(v, int) and not isinstance(v, bool),
    "object": lambda v: isinstance(v, dict),
    "boolean": lambda v: isinstance(v, bool),
}


def main() -> int:
    if len(sys.argv) != 3:
        print("usage: check_output.py <case.json> <out_dir>", file=sys.stderr)
        return 2
    case_path, out_dir = sys.argv[1:3]
    problems = []

    with open(case_path, "r", encoding="utf-8") as f:
        case = json.load(f)

    rp = os.path.join(out_dir, "result.json")
    if not os.path.isfile(rp):
        print(json.dumps({"ok": False, "problems": [f"missing {rp}"]}))
        return 1
    try:
        with open(rp, "r", encoding="utf-8") as f:
            result = json.load(f)
    except Exception as e:  # noqa: BLE001
        print(json.dumps({"ok": False, "problems": [f"result.json invalid: {e}"]}))
        return 1

    if result.get("case_id") != case.get("case_id"):
        problems.append(f"case_id mismatch: result={result.get('case_id')!r} "
                        f"case={case.get('case_id')!r}")

    contract = case.get("output_contract") or {}
    for field, spec in contract.items():
        want = spec.get("type") if isinstance(spec, dict) else (spec if isinstance(spec, str) else None)
        if field not in result:
            problems.append(f"missing contract field: {field}")
            continue
        if want and want in TYPE_CHECK and not TYPE_CHECK[want](result[field]):
            problems.append(f"type mismatch: {field} declared {want}, "
                            f"got {type(result[field]).__name__}")
        if isinstance(result[field], str) and not result[field].strip():
            problems.append(f"empty string value: {field}")

    status = result.get("status")
    if status not in VALID_STATUS:
        problems.append(f"invalid status: {status!r} (must be one of {sorted(VALID_STATUS)})")
    if status in ("partial", "cannot_determine", "refused"):
        if not str(result.get("status_reason", "")).strip():
            problems.append(f"status={status} but status_reason empty")

    if not isinstance(result.get("uncertainties"), list):
        problems.append("uncertainties must be a list (可空,但必须显式存在)")

    nps = result.get("nanopubs")
    if not isinstance(nps, list):
        problems.append("nanopubs must be a list")
    elif status in ("success", "partial") and not nps:
        problems.append(f"status={status} but nanopubs empty(应有断言卡产出)")
    else:
        for i, c in enumerate(nps):
            if not isinstance(c, dict):
                problems.append(f"nanopubs[{i}] not an object")
                continue
            for path in ("np_id", "assertion.text", "assertion.predicate",
                         "evidence.quote", "evidence.page"):
                cur = c
                ok = True
                for part in path.split("."):
                    if not isinstance(cur, dict) or part not in cur:
                        problems.append(f"nanopubs[{i}] missing {path}")
                        ok = False
                        break
                    cur = cur[part]
                if ok and isinstance(cur, str) and not cur.strip():
                    problems.append(f"nanopubs[{i}] empty {path}")

    jp = os.path.join(out_dir, "nanopubs.jsonl")
    if not os.path.isfile(jp):
        problems.append("missing nanopubs.jsonl(机器可读逐行导出)")
    else:
        lines = 0
        try:
            with open(jp, "r", encoding="utf-8") as f:
                for ln in f:
                    if ln.strip():
                        json.loads(ln)
                        lines += 1
            if isinstance(nps, list) and lines != len(nps):
                problems.append(f"nanopubs.jsonl lines={lines} != nanopubs={len(nps)}")
        except Exception as e:  # noqa: BLE001
            problems.append(f"nanopubs.jsonl unparseable: {e}")

    if not os.path.isfile(os.path.join(out_dir, "nanopub-report.md")):
        problems.append("missing nanopub-report.md(可读报告产物)")

    ev = result.get("evidence")
    if not isinstance(ev, list):
        problems.append("evidence must be a list")
    elif status in ("success", "partial") and len(ev) == 0:
        problems.append("status=success but evidence empty(关键结论需锚点证据)")

    ok = not problems
    print(json.dumps({"ok": ok, "checked": True, "problems": problems},
                     ensure_ascii=False))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
