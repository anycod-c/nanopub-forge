#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""validate_nanopubs.py — 断言卡质量校验器(题面四大问题里"对得上/拆得细/读得懂"
的机器把关;不调用模型、不改数据,只报告)。

每条断言卡(np)逐项检查:

硬失败(fail,exit 1):
    H1 anchor_page      evidence.quote 归一化后必须是所指页文本的子串(逐字摘录)
    H2 anchor_block     有 block_id 时,quote 必须落在该块;跨相邻块 → 降级为警告
    H3 spo_complete     assertion.subject/predicate/object 均非空
    H4 vocab            predicate ∈ 受控词表(内置词表,--vocab 可覆盖)
    H5 number_traceable 断言里的每个数字串必须能在 quote 或 qualifiers 中找到
                        (数值必须可回原文,防止臆造/改写数字)
    H6 id_consistent    np_id 与内容 hash 一致(finalize 后未被手改)
    H7 page_range       evidence.page 在 1..总页数
    H8 quote_too_short  归一化 quote < 6 字符(区分度不足)

警告(warn,不影响 exit code,但计入 quality-report 供改进):
    W1 compound         并列/对照标记(, and / ; / while / whereas / 以及 / 同时 …)
                        出现 → 疑似复合断言,按 atomization-rules.md 复核拆分
    W2 not_minimal      quote 长度 > 3×断言长度+60 → 疑似超摘(最小充分性)
    W3 inference_chain  evidence_kind=inference 但只有 1 条 quote → 推理链未给全
    W4 negation         negated=true 但断言文本无否定标记且谓词非否定类
    W5 near_duplicate   finalize 阶段标记的近似重复
    W6 caption_evidence quote 来自题注块(flag_caption)而断言未标注涉及图表
    W7 no_block_id      证据未给 block_id(有 paragraphs.json 时应给,便于精确定位)

usage:
    python validate_nanopubs.py <nanopubs.json> <paper_pages.json> <paragraphs.json> \
        [--report out.json] [--vocab vocab.json] [--no-block-check]
退出码: 0 全部通过;1 存在硬失败;2 输入/结构错误。
报告: {ok, total, passed, failed, warn_count, per_check, failures, warnings,
       hard_fail_ids}
失败不致命:只修 failures 对应条目,重跑本脚本直到通过。
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys

PUNCT_MAP = {
    "\u2018": "'", "\u2019": "'", "\u201c": '"', "\u201d": '"',
    "\u2013": "-", "\u2014": "-", "\u2212": "-", "\u00ad": "",
    "\u2026": "...", "\u00a0": " ", "\t": " ",
}

# 内置受控谓词词表(与 references/relation-vocab.md 保持一致;--vocab 可覆盖)
DEFAULT_VOCAB = [
    "proposes", "achieves", "outperforms", "underperforms", "matches",
    "improves", "correlates_with", "causes", "enables", "requires",
    "limits", "reports", "confirms", "contradicts", "generalizes_to",
    "fails_to", "uses", "other",
]
NEG_PRED = {"fails_to", "contradicts", "limits", "underperforms"}
NEG_MARK = re.compile(
    r"\b(not|no|without|cannot|can't|fail|fails|failed|unlikely|unlikely|"
    r"neither|nor|never| insufficient|lack|reduces?|decreas\w*|worse)\b|"
    r"不|未|无|没有|不能|无法|并未|并未", re.IGNORECASE)
COMPOUND_MARK = re.compile(
    r",\s*and\b|;\s|\bwhile\b|\bwhereas\b|\bbut\b|\bhowever\b|\bmoreover\b|"
    r"\band\s+that\b|\bas\s+well\s+as\b|；|，并且|，同时|以及|;而|。而且", re.IGNORECASE)
NUM_TOKEN = re.compile(r"\d+(?:[.,]\d+)*")

GRAMMAR_NUM_RANGE = re.compile(r"^(\d{4})$")  # 年份等不强制?仍要求可溯源——保留强制


def normalize(s: str) -> str:
    if not s:
        return ""
    for k, v in PUNCT_MAP.items():
        s = s.replace(k, v)
    s = s.lower()
    s = re.sub(r"(\w)-\s*\n\s*(\w)", r"\1\2", s)
    s = re.sub(r"(\w)-\s+(\w)", r"\1\2", s)
    s = re.sub(r"\s+", " ", s)
    return s.strip()


def content_id(a_norm: str, subj_norm: str, pred: str, q_norm: str, skey: str) -> str:
    h = hashlib.sha1("\x1f".join((a_norm, subj_norm, pred.lower(), q_norm, skey)).encode("utf-8"))
    return "np-" + h.hexdigest()[:12]


def source_key(card: dict, source_meta: dict) -> str:
    sp = (card.get("provenance") or {}).get("source_paper") or source_meta
    for k in ("arxiv", "doi", "title"):
        v = sp.get("identifiers", {}).get(k) if isinstance(sp.get("identifiers"), dict) else None
        if not v:
            v = sp.get(k)
        if v:
            return str(v)
    return "unknown-source"


def numbers_in(s: str) -> list[str]:
    """断言中需要溯源的数字串。
    豁免:紧邻字母的数字(F1 / P100 / T5 等标识符的一部分);
    保留:独立数字、带小数点的数值、以及 M/B/K 量级后缀(36M/45B/37000)。
    """
    out = []
    for m in NUM_TOKEN.finditer(s or ""):
        prev_ch = s[m.start() - 1] if m.start() > 0 else ""
        nxt_ch = s[m.end()] if m.end() < len(s) else ""
        prev_adj = prev_ch.isalpha()
        nxt_adj = nxt_ch.isalpha() and nxt_ch not in "MBKmbk"
        if prev_adj or nxt_adj:
            continue  # 标识符内部数字(F1/P100),非独立断言数值
        out.append(m.group(0).replace(",", ""))
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("nanopubs")
    ap.add_argument("pages")
    ap.add_argument("paragraphs")
    ap.add_argument("--report", default=None)
    ap.add_argument("--vocab", default=None)
    ap.add_argument("--no-block-check", action="store_true",
                    help="跳过块级校验(无 paragraphs.json 或材料为纯文本时)")
    args = ap.parse_args()

    try:
        with open(args.nanopubs, "r", encoding="utf-8") as f:
            data = json.load(f)
    except Exception as e:  # noqa: BLE001
        print(json.dumps({"ok": False, "error": f"nanopubs unreadable: {e}"}))
        return 2
    try:
        with open(args.pages, "r", encoding="utf-8") as f:
            paper = json.load(f)
    except Exception as e:  # noqa: BLE001
        print(json.dumps({"ok": False, "error": f"pages unreadable: {e}"}))
        return 2

    blocks = []
    if not args.no_block_check:
        try:
            with open(args.paragraphs, "r", encoding="utf-8") as f:
                blocks = json.load(f).get("paragraphs", [])
        except Exception as e:  # noqa: BLE001
            print(json.dumps({"ok": False, "error": f"paragraphs unreadable: {e}"}))
            return 2
    block_by_id = {b["block_id"]: b for b in blocks}

    vocab = set(DEFAULT_VOCAB)
    if args.vocab:
        with open(args.vocab, "r", encoding="utf-8") as f:
            v = json.load(f)
        vocab = set(v.get("predicates", v) if isinstance(v, dict) else v)

    page_texts = {p["page"]: normalize(p.get("text", "")) for p in paper.get("pages", [])}
    max_page = max(page_texts) if page_texts else 0
    source_meta = data.get("source_meta") or {}
    nps = data.get("nanopubs") or []
    if not isinstance(nps, list) or not nps:
        print(json.dumps({"ok": False, "error": "no nanopubs to validate"}))
        return 2

    failures, warnings, per_check = [], [], {}
    results = []

    def bump(check, hard):
        k = f"{check}:{'fail' if hard else 'warn'}"
        per_check[k] = per_check.get(k, 0) + 1

    for i, c in enumerate(nps):
        rid = c.get("np_id") or f"nanopubs[{i}]"
        a = c.get("assertion") or {}
        e = c.get("evidence") or {}
        prov = c.get("provenance") or {}
        res_fail, res_warn = [], []

        text = str(a.get("text") or "")
        quote = str(e.get("quote") or "")
        pred = str(a.get("predicate") or "").strip()
        page = e.get("page")
        nq = normalize(quote)

        # H7 page_range
        if not isinstance(page, int):
            res_fail.append("page_missing_or_not_int")
        elif page < 1 or page > max_page:
            res_fail.append(f"page_out_of_range(1..{max_page})")
        else:
            # H1 anchor_page
            if len(nq) < 6:
                res_fail.append("quote_too_short")
            elif nq not in page_texts[page]:
                res_fail.append("quote_not_found_on_page")

        # H2 anchor_block(含跨块降级)
        bid = e.get("block_id")
        if isinstance(page, int) and 1 <= page <= max_page and bid:
            b = block_by_id.get(bid)
            if b is None:
                res_fail.append(f"block_id_not_found:{bid}")
            elif b.get("page") != page:
                res_fail.append(f"block_page_mismatch:{bid}@p{b.get('page')} vs evidence p{page}")
            elif nq and nq not in normalize(b.get("text", "")):
                # 尝试相邻块拼接(句子跨块/切分误差)
                neighbor_ids = sorted(block_by_id)
                pos = neighbor_ids.index(bid) if bid in neighbor_ids else -1
                joined = ""
                if pos >= 0:
                    prev_t = normalize(block_by_id[neighbor_ids[pos - 1]]["text"]) if pos > 0 else ""
                    next_t = normalize(block_by_id[neighbor_ids[pos + 1]]["text"]) if pos + 1 < len(neighbor_ids) else ""
                    joined = normalize(prev_t + " " + b.get("text", "") + " " + next_t)
                if nq in joined:
                    res_warn.append("quote_spans_blocks(句子疑似跨块;地址仍可用)")
                else:
                    res_fail.append("quote_not_in_block(页上存在但块地址不对)")

        # H3 spo_complete
        for f_name in ("subject", "predicate", "object"):
            if not str(a.get(f_name) or "").strip():
                res_fail.append(f"spo_missing:{f_name}")

        # H4 vocab
        if pred and pred not in vocab:
            res_fail.append(f"predicate_not_in_vocab:{pred}")

        # H5 number_traceable(quote 或 qualifiers)
        if nq:
            hay = nq + " " + normalize(" ".join(str(q) for q in (a.get("qualifiers") or [])))
            for num in numbers_in(text + " " + str(a.get("object") or "")):
                if num not in hay.replace(",", ""):
                    res_fail.append(f"number_not_in_evidence:{num}")

        # H6 id_consistent
        skey = source_key(c, source_meta)
        want_id = content_id(normalize(text), normalize(str(a.get("subject") or "")), pred, nq, skey)
        have_id = c.get("np_id")
        if have_id and have_id != want_id:
            res_fail.append(f"np_id_mismatch:{have_id}!={want_id}")
        elif not have_id:
            res_fail.append("np_id_missing")

        # W1 compound
        m = COMPOUND_MARK.search(text)
        if m:
            res_warn.append(f"compound_marker:{m.group(0).strip()!r}(按粒度判据复核)")
        # W2 not_minimal
        ta = len(normalize(text))
        if nq and ta > 0 and len(nq) > 3 * ta + 60:
            res_warn.append("quote_maybe_not_minimal(quote 远长于断言)")
        # W3 inference_chain
        if e.get("evidence_kind") == "inference":
            ev_list = e if isinstance(e, dict) else {}
            extra = ev_list.get("supporting_quotes") or []
            if not extra:
                res_warn.append("inference_without_chain(间接证据未附推理链/补充引文)")
        # W4 negation
        neg = a.get("negated")
        if neg is True and not NEG_MARK.search(text) and pred not in NEG_PRED:
            res_warn.append("negated_true_but_no_negation_marker")
        # W5 near_duplicate
        for f in ((c.get("quality") or {}).get("flags") or []):
            if str(f).startswith("near_duplicate_of"):
                res_warn.append(str(f))
        # W6 caption evidence
        if bid and bid in block_by_id and block_by_id[bid].get("flag_caption"):
            if not (c.get("evidence") or {}).get("involves_figure_or_table"):
                res_warn.append("caption_quote_without_figure_flag(题注证据请标注 involves_figure_or_table)")
        # W7 no_block_id
        if not bid and not args.no_block_check:
            res_warn.append("no_block_id(建议补块地址)")

        for x in res_fail:
            bump(x.split(":")[0].split("(")[0], True)
        for x in res_warn:
            bump(x.split(":")[0].split("(")[0], False)
        if res_fail:
            failures.append({"np_id": rid, "index": i, "reasons": res_fail})
        if res_warn:
            warnings.append({"np_id": rid, "index": i, "notes": res_warn})
        results.append({"np_id": rid, "index": i, "fail": res_fail, "warn": res_warn})

    summary = {
        "ok": len(failures) == 0,
        "total": len(nps),
        "passed": sum(1 for r in results if not r["fail"]),
        "failed": len(failures),
        "warn_count": len(warnings),
        "per_check": per_check,
        "hard_fail_ids": [f["np_id"] for f in failures],
    }
    report = {**summary, "failures": failures, "warnings": warnings, "results": results}
    if args.report:
        with open(args.report, "w", encoding="utf-8") as f:
            json.dump(report, f, ensure_ascii=False, indent=1)
    print(json.dumps(summary, ensure_ascii=False))
    return 0 if not failures else 1


if __name__ == "__main__":
    sys.exit(main())
