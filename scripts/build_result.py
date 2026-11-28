#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""build_result.py — 组装最终输出(确定性,不调用模型)。

产出三个文件到输出目录:

    result.json      — case_id + output_contract 全部字段(顶层) + status/uncertainties/
                       changes/evidence + nanopubs 完整数组 + source_meta + quality_summary
    nanopubs.jsonl   — 一条断言一行(UTF-8),下游程序直接逐行解析
    nanopub-report.md — 人类可读报告:来源元数据、逐条断言卡(带 [p页 §节 块] 锚点)、
                       质量摘要、不确定性

contract_map 机制(与 output_contract 对接;缺字段报错,不编造):
    {"<contract字段>": "<工作文件顶层字段名>"}       # 取 nanopubs.json 顶层字段
    {"<contract字段>": {"value": <字面值>}}          # 常量
    {"<contract字段>": {"nanopub_field": "<np内路径>"}}  # 取某条断言卡内路径,如
                                                      # "assertion.text"(取首条)
类型转换规则:contract 声明 string/array/number/integer/object/boolean 时按声明
    coerce;未声明则透传。

用法:
    python build_result.py <case.json> <nanopubs.json> <contract_map.json> <out_dir> \
        [--quality-report work/quality-report.json]
退出码: 0 成功;2 用法/输入错误;3 contract 字段缺失或类型不符(列明细)。
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import datetime, timezone


def coerce(value, want):
    if want is None:
        return value
    if value is None:
        raise TypeError("value is None(映射指向的字段缺失)")
    if want == "string":
        if isinstance(value, str):
            return value
        if isinstance(value, list):
            return "\n".join(str(x) for x in value)
        if isinstance(value, dict):
            return json.dumps(value, ensure_ascii=False, indent=1)
        return str(value)
    if want in ("array", "list"):
        return value if isinstance(value, list) else [value]
    if want in ("number", "integer", "float"):
        if isinstance(value, (int, float)) and not isinstance(value, bool):
            return value
        raise TypeError(f"expected {want}, got {type(value).__name__}")
    if want in ("object", "dict"):
        if isinstance(value, dict):
            return value
        raise TypeError(f"expected {want}, got {type(value).__name__}")
    if want in ("boolean", "bool"):
        if isinstance(value, bool):
            return value
        raise TypeError(f"expected {want}, got {type(value).__name__}")
    return value


def get_by_path(obj, path: str):
    cur = obj
    for part in path.split("."):
        if not isinstance(cur, dict) or part not in cur:
            return None
        cur = cur[part]
    return cur


def render_report(data: dict, result: dict) -> str:
    nps = data.get("nanopubs") or []
    sm = data.get("source_meta") or {}
    qs = data.get("quality_summary") or {}
    lines = ["# Nanopublication 断言卡报告", ""]
    lines.append("> 本报告由 build_result.py 从 nanopubs.json 确定性渲染;")
    lines.append("> 每条断言可用 [p页 §节 块] 锚点回原文,quote 经逐字校验。")
    lines.append("")
    lines.append("## 来源元数据(source)")
    for k in ("title", "authors", "year", "venue", "identifiers", "version", "url"):
        if sm.get(k):
            lines.append(f"- **{k}**: {sm[k]}")
    lines.append("")
    lines.append(f"- 断言总数:{len(nps)};状态:{result.get('status', '?')}")
    if qs:
        lines.append(f"- 质量摘要:{json.dumps(qs, ensure_ascii=False)}")
    lines.append("")
    lines.append("## 断言卡")
    for i, c in enumerate(nps, 1):
        a = c.get("assertion") or {}
        e = c.get("evidence") or {}
        prov = c.get("provenance") or {}
        q = c.get("quality") or {}
        loc = f"[p{e.get('page', '?')} §{e.get('section') or prov.get('section') or '?'} {e.get('block_id') or '-'}]"
        lines.append(f"### {i}. {c.get('np_id', '?')}")
        lines.append(f"- **断言**: {a.get('text', '')}")
        lines.append(f"- **结构**: ({a.get('subject', '?')}) --[{a.get('predicate', '?')}]--> ({a.get('object', '?')})")
        if a.get("qualifiers"):
            lines.append(f"- **条件/限定**: {a['qualifiers']}")
        if a.get("negated"):
            lines.append("- **否定**: true")
        lines.append(f"- **证据**{loc}: \"{e.get('quote', '')}\""
                     f" ({e.get('evidence_kind', 'direct')})")
        if e.get("involves_figure_or_table"):
            lines.append(f"- **涉及图表**: {e['involves_figure_or_table']}")
        lines.append(f"- **置信度**: {q.get('confidence', '?')} — {q.get('confidence_basis', '')}")
        if q.get("flags"):
            lines.append(f"- **标记**: {q['flags']}")
        lines.append("")
    unc = data.get("uncertainties") or []
    if unc:
        lines.append("## 不确定与边界")
        for u in unc:
            lines.append(f"- {u}")
        lines.append("")
    lines.append("## 使用边界")
    lines.append("- quote 为逐字摘录并经脚本校验;断言语义正确性由置信度依据披露,")
    lines.append("  机器校验不保证语义解释正确。图内数值、公式语义不臆测。")
    return "\n".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("case")
    ap.add_argument("nanopubs")
    ap.add_argument("contract_map")
    ap.add_argument("out_dir")
    ap.add_argument("--quality-report", default=None,
                    help="validate_nanopubs.py 的 --report 输出;摘要并入 quality_summary")
    args = ap.parse_args()
    case_path, np_path, map_path, out_dir = args.case, args.nanopubs, args.contract_map, args.out_dir

    with open(case_path, "r", encoding="utf-8") as f:
        case = json.load(f)
    with open(np_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    with open(map_path, "r", encoding="utf-8") as f:
        cmap = json.load(f)

    case_id = case.get("case_id")
    contract = case.get("output_contract") or {}
    if not case_id:
        print(json.dumps({"ok": False, "error": "case.json has no case_id"}))
        return 2
    nps = data.get("nanopubs")
    if not isinstance(nps, list) or not nps:
        print(json.dumps({"ok": False, "error": "nanopubs.json has no nanopubs array"}))
        return 2

    # 预派生 evidence(锚点汇总),使 contract_map 可映射派生字段
    def _derive_evidence(cards):
        ev = []
        for c in cards:
            e = c.get("evidence") or {}
            if e.get("quote") and isinstance(e.get("page"), int):
                ev.append({
                    "np_id": c.get("np_id"),
                    "page": e["page"],
                    "block_id": e.get("block_id"),
                    "section": e.get("section") or (c.get("provenance") or {}).get("section"),
                    "quote": e["quote"],
                    "evidence_kind": e.get("evidence_kind", "direct"),
                })
        return ev

    data = dict(data)
    data.setdefault("evidence", _derive_evidence(nps))

    result = {"case_id": case_id}
    missing, type_errors = [], []
    for field, spec in contract.items():
        want = spec.get("type") if isinstance(spec, dict) else (spec if isinstance(spec, str) else None)
        if field in cmap:
            m = cmap[field]
            if isinstance(m, dict) and "value" in m:
                raw = m["value"]
            elif isinstance(m, dict) and "nanopub_field" in m:
                raw = get_by_path(nps[0], m["nanopub_field"])
                if raw is None:
                    missing.append(f"{field}(nanopub_field {m['nanopub_field']!r} 不存在)")
                    continue
            elif isinstance(m, str):
                if m not in data:
                    missing.append(f"{field}(映射指向不存在的工作字段 {m!r})")
                    continue
                raw = data[m]
            else:
                type_errors.append(f"{field}: contract_map 值类型非法")
                continue
        elif field in data:
            raw = data[field]
        else:
            missing.append(field)
            continue
        try:
            result[field] = coerce(raw, want)
        except TypeError as err:
            type_errors.append(f"{field}: {err}")

    if missing or type_errors:
        print(json.dumps({"ok": False,
                          "missing_contract_fields": missing,
                          "type_errors": type_errors,
                          "hint": "补 contract_map.json 或工作字段后重跑;不要编造值"},
                         ensure_ascii=False))
        return 3

    # 诚实性与可核验附加字段
    if args.quality_report:
        try:
            with open(args.quality_report, "r", encoding="utf-8") as f:
                qr = json.load(f)
            data["quality_summary"] = {
                "passed": qr.get("passed"),
                "failed": qr.get("failed"),
                "warn_count": qr.get("warn_count"),
                "per_check": qr.get("per_check", {}),
            }
        except Exception as e:  # noqa: BLE001 — 报告缺失不阻塞,如实留空
            data["quality_summary"] = {"note": f"quality-report unreadable: {e}"}
    result.setdefault("status", data.get("status", "success"))
    result.setdefault("status_reason", data.get("status_reason", ""))
    result.setdefault("uncertainties", data.get("uncertainties", []))
    result.setdefault("changes", data.get("changes", []))
    result.setdefault("source_meta", data.get("source_meta", {}))
    result.setdefault("quality_summary", data.get("quality_summary", {}))
    result["nanopubs"] = nps
    result["nanopub_count"] = len(nps)
    result["evidence"] = data["evidence"]
    result.setdefault("notes_files", ["nanopubs.jsonl", "nanopub-report.md"])
    result.setdefault("generated_at", datetime.now(timezone.utc).isoformat())
    result.setdefault("method", "nanopub-forge v1 (原子断言拆解 + 最小证据绑定 + 来源元数据 + 脚本校验)")

    os.makedirs(out_dir, exist_ok=True)
    rp = os.path.join(out_dir, "result.json")
    with open(rp, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=1)
    with open(os.path.join(out_dir, "nanopubs.jsonl"), "w", encoding="utf-8") as f:
        for c in nps:
            f.write(json.dumps(c, ensure_ascii=False) + "\n")
    with open(os.path.join(out_dir, "nanopub-report.md"), "w", encoding="utf-8") as f:
        f.write(render_report(data, result))
    print(json.dumps({"ok": True, "contract_fields": len(contract),
                      "nanopubs": len(nps),
                      "out": [rp, "nanopubs.jsonl", "nanopub-report.md"]},
                     ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
