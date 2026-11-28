#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""segment_paragraphs.py — 段块清单与稳定地址(确定性,不调用模型)。

用途:
    读 extract_pdf.py 的页级文本与 split_sections.py 的章节地图,把每页正文切成
    带**稳定块地址**的段块,并做句子级切分:

        block_id = "p{page:02d}-b{seq:03d}"   (页内从 001 递增)

    这是"对得上"的地址基础:每条断言的证据片段用 {page, block_id, quote} 定位,
    validate_nanopubs.py 逐字校验 quote 确实落在所指页/所指标块。

切块规则(保守,宁多分不误并):
    1) 新块起点:上一行以句终标点结尾且当前行以大写字母/CJK 开头(句界换段);
    2) 题注行(Figure 3:/Table 2:/图3/表2…)强制开新块,块打 flag_caption;
    3) 列表行(- • * 1. 2))强制开新块,块打 flag_list;
    4) 跨行连字断词("super-\\nvision")在块内合并;
    5) 空行只作分隔,不产生空块。

句子切分(保护项):
    - 常见缩写 e.g./i.e./cf./et al./Fig./Eq./No./vs./Sec./approx./Dr./Prof. 等;
    - 小数与比例 27.3 / 1.5x / 0.95;
    - 省略号与引号内句点。
    切分是启发式,只为断言拆解提供候选单元;边界错误不传播为错误断言,
    上层按语义自行修正(记入 uncertainties 可选项,不强制)。

章节归属:按 section 的 page_start..page_end 页级映射,标 section="page-level";
    同页多节时归属可能近似,soft 信息,不阻塞证据校验。

输入:
    python segment_paragraphs.py <paper_pages.json> <sections.json> <out_paragraphs.json>
输出 paragraphs.json:
    {
      "ok": true,
      "paragraphs": [
        {"block_id": "p08-b003", "page": 8, "seq": 3,
         "section": "6.1", "section_confidence": "page-level",
         "text": "...", "char_count": 512,
         "sentences": [{"sid": 1, "text": "..."}],
         "flag_caption": false, "flag_list": false},
        ...],
      "stats": {"blocks": N, "sentences": M, "captions": K, "pages": P}
    }
退出码: 0 成功;2 输入错误。
"""
from __future__ import annotations

import json
import re
import sys

# 句终标点(含成对收尾引号/括号)
SENT_END = re.compile(r'[.!?。！？][\"\'"")】]*\s*$')
# 新句/新段行首:大写字母、CJK、引号内大写、数字(表格数字行除外,由调用方过滤)
LINE_START_NEW = re.compile(r'^(?:[A-Z\u00C0-\u024F\u4e00-\u9fff\"\'"“(【]|[-\u2022*]\s|\d{1,2}[.)]\s)')
CAPTION = re.compile(r'^(?:Figure|Fig\.?|Table|Listing|Algorithm|图|表|算法)\s*[A-G0-9]', re.IGNORECASE)
LISTITEM = re.compile(r'^(?:[-\u2022*]\s+|\d{1,2}[.)]\s+|[（(]\d{1,2}[)）]\s+)')
HYPHEN_JOIN = re.compile(r'(\w)-\s*\n\s*(\w)')
# 缩写保护:句点后不切
ABBREV = (
    "e.g", "i.e", "cf", "et al", "Fig", "fig", "Eq", "eq", "No", "no", "vs",
    "Sec", "sec", "Tab", "Tab", "approx", "Dr", "Prof", "Mr", "Jr", "St",
    "resp", "w.r.t", "a.k.a", "etc", "Ref", "Refs", "p", "pp", "vol", "Vol",
    "Ch", "ca", "resp", "lat", "ext", "dist", "max", "min", "resp",
)
SENT_STARTER = re.compile(r'[A-Z\u00C0-\u024F\u4e00-\u9fff"\'"(【\d]')
CLOSERS = '"\')】]】»"'


def clean_join(lines: list[str]) -> str:
    """行拼接为段文本:折叠换行;合并连字断词。"""
    t = "\n".join(lines)
    t = HYPHEN_JOIN.sub(r"\1\2", t)
    t = re.sub(r"\s*\n\s*", " ", t)
    return re.sub(r"\s+", " ", t).strip()


def split_sentences(text: str) -> list[str]:
    """句界手工扫描:句终标点(+收尾引号/括号)后遇 空白+新句起始符 才切。
    缩写/小数/省略号先用占位符保护,切完还原。"""
    prot = {}

    def _p(m):
        key = f"\x00{len(prot)}\x00"
        prot[key] = m.group(0)
        return key

    for ab in ABBREV:
        text = re.sub(rf"(?<![A-Za-z]){re.escape(ab)}\.", _p, text)
    text = re.sub(r"\.\.\.", _p, text)                    # 省略号
    text = re.sub(r"(?<=\d)\.(?=\d)", _p, text)           # 小数 27.3

    parts, buf = [], []
    i, n = 0, len(text)
    while i < n:
        ch = text[i]
        buf.append(ch)
        if ch in ".!?。！？":
            j = i + 1
            while j < n and text[j] in CLOSERS:            # 收尾引号/括号并入本句
                buf.append(text[j])
                j += 1
            k = j
            while k < n and text[k] in " \t":
                k += 1
            if k > j and k < n and SENT_STARTER.match(text[k]):
                s = re.sub(r"\x00\d+\x00", lambda m: prot.get(m.group(0), m.group(0)),
                           "".join(buf)).strip()
                if s:
                    parts.append(s)
                buf = []
                i = k
                continue
            i = j
            continue
        i += 1
    tail = re.sub(r"\x00\d+\x00", lambda m: prot.get(m.group(0), m.group(0)),
                  "".join(buf)).strip()
    if tail:
        parts.append(tail)
    return parts or ([text.strip()] if text.strip() else [])


def page_sections(sections: list[dict]) -> list[tuple[int, int, str]]:
    """(page_start, page_end, section_id) 列表,按起点排序。"""
    out = []
    for s in sections:
        ps, pe = s.get("page_start"), s.get("page_end")
        if isinstance(ps, int) and isinstance(pe, int):
            out.append((ps, pe, str(s.get("section_id", s.get("title", "?")))))
    return sorted(out)


def assign_section(page: int, spans: list[tuple[int, int, str]]):
    hits = [sid for ps, pe, sid in spans if ps <= page <= pe]
    if len(hits) == 1:
        return hits[0], "page-level"
    if len(hits) > 1:
        return hits[0], "page-level-ambiguous"
    return None, "unknown"


def main() -> int:
    if len(sys.argv) != 4:
        print("usage: segment_paragraphs.py <paper_pages.json> <sections.json> <out.json>",
              file=sys.stderr)
        return 2
    with open(sys.argv[1], "r", encoding="utf-8") as f:
        paper = json.load(f)
    try:
        with open(sys.argv[2], "r", encoding="utf-8") as f:
            secdata = json.load(f)
        sections = secdata.get("sections", [])
    except Exception:  # noqa: BLE001 — 章节地图可选,缺失时块地址仍可用
        sections = []

    pages = paper.get("pages", [])
    if not pages:
        print(json.dumps({"ok": False, "error": "no pages in input"}))
        return 2
    spans = page_sections(sections)

    blocks = []
    captions = 0
    for p in pages:
        pg = p["page"]
        raw_lines = (p.get("text") or "").split("\n")
        # 丢弃纯页码行与空白
        lines = []
        for ln in raw_lines:
            s = ln.strip()
            if not s:
                continue
            if re.fullmatch(r"\d{1,4}", s):  # 独立页码行
                continue
            lines.append(s)
        seq = 0
        cur: list[str] = []
        cur_flags = {"caption": False, "list": False}

        def flush():
            nonlocal seq, cur, cur_flags
            if not cur:
                return
            seq += 1
            text = clean_join(cur)
            sec, conf = assign_section(pg, spans)
            sents = split_sentences(text)
            blocks.append({
                "block_id": f"p{pg:02d}-b{seq:03d}",
                "page": pg,
                "seq": seq,
                "section": sec,
                "section_confidence": conf,
                "text": text,
                "char_count": len(text),
                "sentences": [{"sid": i + 1, "text": s} for i, s in enumerate(sents)],
                "flag_caption": cur_flags["caption"],
                "flag_list": cur_flags["list"],
            })
            cur = []
            cur_flags = {"caption": False, "list": False}

        for ln in lines:
            is_caption = bool(CAPTION.match(ln))
            is_list = bool(LISTITEM.match(ln)) and not is_caption
            new_block = is_caption or is_list
            if cur and not new_block:
                prev = cur[-1]
                if SENT_END.search(prev) and LINE_START_NEW.match(ln):
                    new_block = True
            if new_block:
                flush()
            if is_caption:
                cur_flags["caption"] = True
            if is_list:
                cur_flags["list"] = True
            cur.append(ln)
        flush()

    n_sent = sum(len(b["sentences"]) for b in blocks)
    n_cap = sum(1 for b in blocks if b["flag_caption"])
    out = {
        "ok": True,
        "paragraphs": blocks,
        "stats": {
            "blocks": len(blocks),
            "sentences": n_sent,
            "captions": n_cap,
            "pages": len(pages),
        },
    }
    with open(sys.argv[3], "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print(json.dumps({"ok": True, **out["stats"]}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
