#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""finalize_nanopubs.py — 断言卡定型:确定性 ID、去重、稳定排序(不调用模型)。

用途:
    模型逐段拆解后产出的 nanopubs.json 草稿,经本脚本定型:

    1) **确定性 np_id**:内容寻址
       np_id = "np-" + sha1(归一化断言文本 \x1f 归一化 quote \x1f source_key)[:12]
       - 同一内容重复运行得到同一 ID(可复现);
       - 已有 np_id 会重算核对,不一致报错(防止手改 ID 造成断言-身份错位)。
    2) **精确去重**:归一化断言+归一化 quote 相同 → 保留首条,余者记入 dedup_log
       (不静默丢弃信息:被合并条目原文记在 result 的 changes 可引用)。
    3) **近似重复标记**:归一化断言相似度 ≥0.92(quote 不同)→ 双方互标
       near_duplicate_of,交上层人工/模型判断是否合并,不自动合并。
    4) **稳定排序**:按第一条证据的 (page, block_id) 升序;无证据排最后。
    5) **结构补全**:缺 source_key 时从 source_meta 取 title/arxiv/doi;
       缺 quality.confidence 时置 "medium" 并记入 notes。

结构要求(草稿必须满足,缺了会报错而不是编造):
    nanopubs[]: {assertion:{text, predicate, ...}, evidence:{quote, page, ...}}
    顶层可含 source_meta / status / uncertainties / changes。

用法:
    python finalize_nanopubs.py <draft.json> <out_final.json>
退出码: 0 成功;1 有结构错误(见 errors);2 用法错误。
"""
from __future__ import annotations

import difflib
import hashlib
import json
import re
import sys

PUNCT_MAP = {
    "\u2018": "'", "\u2019": "'", "\u201c": '"', "\u201d": '"',
    "\u2013": "-", "\u2014": "-", "\u2212": "-", "\u00ad": "",
    "\u2026": "...", "\u00a0": " ", "\t": " ",
}


def normalize(s: str) -> str:
    if not s:
        return ""
    for k, v in PUNCT_MAP.items():
        s = s.replace(k, v)
    s = s.lower()
    s = re.sub(r"(\w)-\s*\n\s*(\w)", r"\1\2", s)
    s = re.sub(r"(\w)-\s+(\w)", r"\1\2", s)  # 与 validate_nanopubs 保持一致
    s = re.sub(r"\s+", " ", s)
    return s.strip()


def source_key(card: dict, source_meta: dict) -> str:
    sp = (card.get("provenance") or {}).get("source_paper") or source_meta
    for k in ("arxiv", "doi", "title"):
        v = sp.get("identifiers", {}).get(k) if isinstance(sp.get("identifiers"), dict) else None
        if not v:
            v = sp.get(k)
        if v:
            return str(v)
    return "unknown-source"


def np_id_for(a_norm: str, subj_norm: str, pred: str, q_norm: str, skey: str) -> str:
    h = hashlib.sha1("\x1f".join((a_norm, subj_norm, pred.lower(), q_norm, skey)).encode("utf-8"))
    return "np-" + h.hexdigest()[:12]


def main() -> int:
    if len(sys.argv) != 3:
        print("usage: finalize_nanopubs.py <draft.json> <out_final.json>", file=sys.stderr)
        return 2
    with open(sys.argv[1], "r", encoding="utf-8") as f:
        data = json.load(f)

    nps = data.get("nanopubs")
    if not isinstance(nps, list) or not nps:
        print(json.dumps({"ok": False,
                          "errors": ["nanopubs must be a non-empty list"]},
                         ensure_ascii=False))
        return 1
    source_meta = data.get("source_meta") or {}
    errors, notes, dedup_log = [], [], []

    # Pass 0:结构检查 + 归一化缓存
    items = []
    for i, c in enumerate(nps):
        if not isinstance(c, dict):
            errors.append(f"nanopubs[{i}]: not an object")
            continue
        a = c.get("assertion") or {}
        e = c.get("evidence") or {}
        text = str(a.get("text") or "").strip()
        quote = str(e.get("quote") or "").strip()
        pred = str(a.get("predicate") or "").strip()
        if not text:
            errors.append(f"nanopubs[{i}]: assertion.text empty")
        if not quote:
            errors.append(f"nanopubs[{i}]: evidence.quote empty")
        if not pred:
            errors.append(f"nanopubs[{i}]: assertion.predicate empty")
        if not isinstance(e.get("page"), int):
            errors.append(f"nanopubs[{i}]: evidence.page missing or not int")
        a_norm, q_norm = normalize(text), normalize(quote)
        skey = source_key(c, source_meta)
        items.append({"idx": i, "card": c, "a_norm": a_norm, "q_norm": q_norm,
                      "skey": skey})
    if errors:
        print(json.dumps({"ok": False, "errors": errors}, ensure_ascii=False))
        return 1

    # Pass 1:精确去重(键含 subject/predicate:SPO 不同的卡不静默合并)
    seen: dict[str, int] = {}
    kept = []
    for it in items:
        a = it["card"].get("assertion") or {}
        subj = normalize(str(a.get("subject") or ""))
        pred = str(a.get("predicate") or "").strip().lower()
        key = it["a_norm"] + "\x1f" + subj + "\x1f" + pred + "\x1f" + it["q_norm"] + "\x1f" + it["skey"]
        if key in seen:
            dedup_log.append({"merged_into": f"np-index-{seen[key]}",
                              "duplicate_of": it["card"].get("assertion", {}).get("text", "")[:120],
                              "rule": "exact(normalized assertion+quote+source)"})
            continue
        seen[key] = it["idx"]
        kept.append(it)

    # Pass 2:近似重复标记
    for i in range(len(kept)):
        for j in range(i + 1, len(kept)):
            if kept[i]["skey"] != kept[j]["skey"]:
                continue
            r = difflib.SequenceMatcher(None, kept[i]["a_norm"], kept[j]["a_norm"]).ratio()
            if r >= 0.92:
                ka = kept[i]["card"].setdefault("quality", {}).setdefault("flags", [])
                kb = kept[j]["card"].setdefault("quality", {}).setdefault("flags", [])
                ida = kept[i]["card"].get("np_id", f"np-index-{kept[i]['idx']}")
                idb = kept[j]["card"].get("np_id", f"np-index-{kept[j]['idx']}")
                if idb not in ka:
                    ka.append(f"near_duplicate_of:{idb}(ratio={r:.3f})")
                if ida not in kb:
                    kb.append(f"near_duplicate_of:{ida}(ratio={r:.3f})")

    # Pass 3:np_id 重算/核对 + confidence 补全
    for it in kept:
        c = it["card"]
        a = c.get("assertion") or {}
        subj = normalize(str(a.get("subject") or ""))
        pred = str(a.get("predicate") or "").strip()
        want = np_id_for(it["a_norm"], subj, pred, it["q_norm"], it["skey"])
        have = c.get("np_id")
        if have and have != want:
            errors.append(f"np_id mismatch for {have!r}: content hash recomputes to {want!r}"
                          "(手改 ID 会被拒绝;删掉 np_id 让脚本重算)")
        c["np_id"] = want
        q = c.setdefault("quality", {})
        if not q.get("confidence"):
            q["confidence"] = "medium"
            notes.append(f"{want}: confidence missing → 'medium' (自动补全)")

    if errors:
        print(json.dumps({"ok": False, "errors": errors}, ensure_ascii=False))
        return 1

    # Pass 4:稳定排序(第一条证据的 page, block_id)
    def sort_key(it):
        e = it["card"].get("evidence") or {}
        return (e.get("page", 10**6) if isinstance(e.get("page"), int) else 10**6,
                str(e.get("block_id") or "zzz"))
    kept.sort(key=sort_key)

    data["nanopubs"] = [it["card"] for it in kept]
    data.setdefault("changes", [])
    if dedup_log:
        data["changes"].append({
            "action": "dedup_exact",
            "count": len(dedup_log),
            "detail": dedup_log,
        })
    data["nanopub_stats"] = {
        "input": len(nps),
        "kept": len(kept),
        "merged_exact": len(dedup_log),
        "near_duplicate_flagged": sum(
            1 for it in kept
            if (it["card"].get("quality", {}).get("flags") or []) and any(
                str(f).startswith("near_duplicate_of")
                for f in it["card"]["quality"]["flags"])),
    }

    with open(sys.argv[2], "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    print(json.dumps({"ok": True, **data["nanopub_stats"],
                      "notes": notes[:10]}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
