#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
pdf_layout.py — 科研 PDF 版面感知提取引擎。

产出每页的 word/line/block（带边界框），按栏还原阅读顺序，识别
表格、章节标题、页眉页脚，保留公式符号，并给出逐项页码定位。

后端自动选择（按可用性）：
  1) PyMuPDF (fitz)：词坐标 + 表格框线 + find_tables
  2) pdftotext -bbox：poppler 词坐标（解析 HTML）
  3) pypdf：纯文本（无可靠坐标，顺序近似，记 warning）

用法：
  python3 pdf_layout.py INPUT.pdf --json out.json
  python3 pdf_layout.py INPUT.pdf --json out.json --pages 1-4 --render /app/work/pages

输出 JSON 结构见 output-schema.md。
"""
import argparse, json, math, os, re, subprocess, sys, tempfile

def log(msg):
    print(msg, file=sys.stderr)

# ----------------------------------------------------------------------
# 基础几何
# ----------------------------------------------------------------------
def mid_x(w):
    return (w["x0"] + w["x1"]) / 2.0

def cluster_into_lines(words, x_split_factor=3.0):
    """按 y 聚行，并在大 x 间距处拆分（把同一 y 带上分属不同栏的词分开）。"""
    ws = sorted(words, key=lambda w: (w["y0"], w["x0"]))
    ygroups = []
    for w in ws:
        placed = False
        for g in ygroups:
            if min(w["y1"], g["y1"]) - max(w["y0"], g["y0"]) > 1.0:
                g["words"].append(w)
                g["y0"] = min(g["y0"], w["y0"]); g["y1"] = max(g["y1"], w["y1"])
                placed = True
                break
        if not placed:
            ygroups.append({"words": [w], "y0": w["y0"], "y1": w["y1"]})

    lines = []
    for g in ygroups:
        ws2 = sorted(g["words"], key=lambda w: w["x0"])
        gaps = []
        for i in range(1, len(ws2)):
            gaps.append(ws2[i]["x0"] - ws2[i - 1]["x1"])
        gaps.sort()
        median_gap = gaps[len(gaps) // 2] if gaps else 5.0
        threshold = max(median_gap * x_split_factor, median_gap + 12.0)
        subs = [[ws2[0]]]
        for i in range(1, len(ws2)):
            gap = ws2[i]["x0"] - ws2[i - 1]["x1"]
            if gap > threshold:
                subs.append([ws2[i]])
            else:
                subs[-1].append(ws2[i])
        for s in subs:
            y0 = min(w["y0"] for w in s); y1 = max(w["y1"] for w in s)
            x0 = min(w["x0"] for w in s); x1 = max(w["x1"] for w in s)
            text = " ".join(w["text"] for w in s)
            lines.append({"bbox": [x0, y0, x1, y1], "words": s, "text": text})
    lines.sort(key=lambda l: (l["bbox"][1], l["bbox"][0]))
    return lines

def line_spans(line, cuts, width, tol=0.04):
    """整行是否横跨所有栏（通栏标题/图/表）。"""
    if not cuts:
        return False
    lo = min(cuts); hi = max(cuts)
    return line["bbox"][0] < lo - width * tol and line["bbox"][2] > hi + width * tol

def find_column_cuts(words, width):
    """用"跨线词数 + 空白缝宽度"找竖直分栏切点。返回切点 x 列表（升序）。

    一条竖直线上跨过它的词少、两侧都有足够多的词，且该处存在真实横向
    空白缝（而不是词间窄间隔）时，取该缝中心为切点。跨栏标题等少量词
    允许跨越（straddle 阈值），不会因此漏掉栏缝。
    """
    if len(words) < 10:
        return []
    total = len(words)
    min_x = min(w["x0"] for w in words)
    max_x = max(w["x1"] for w in words)
    step = max(1.0, (max_x - min_x) / 150.0)
    min_gutter = max(8.0, (max_x - min_x) * 0.02)

    centers = set()
    c = min_x + step
    while c < max_x - step:
        straddle = 0
        left_words = []
        right_words = []
        for w in words:
            if w["x0"] < c < w["x1"]:
                straddle += 1
            elif w["x1"] <= c:
                left_words.append(w)
            elif w["x0"] >= c:
                right_words.append(w)
        left = len(left_words); right = len(right_words)
        if (left >= 0.06 * total and right >= 0.06 * total
                and straddle <= max(1, total * 0.02)):
            left_edge = max(w["x1"] for w in left_words)
            right_edge = min(w["x0"] for w in right_words)
            gap = right_edge - left_edge
            if gap >= min_gutter:
                centers.add(round((left_edge + right_edge) / 2.0, 1))
        c += step

    # 同一条缝上的多个采样点会得到同一个中心，已去重；再合并过近的中心
    cuts = sorted(centers)
    merged = []
    for cc in cuts:
        if merged and cc - merged[-1] < width * 0.08:
            continue
        merged.append(cc)
    return merged[:2]

def assign_column(w, cuts):
    col = 0
    for i, c in enumerate(cuts):
        if mid_x(w) > c:
            col = i + 1
    return col

# ----------------------------------------------------------------------
# 后端选择
# ----------------------------------------------------------------------
def select_pages(n, spec):
    if not spec:
        return list(range(n))
    out = []
    for part in spec.split(","):
        part = part.strip()
        if not part:
            continue
        if "-" in part:
            a, b = part.split("-", 1)
            a = int(a) if a else 1
            b = int(b) if b else n
            out.extend(range(a - 1, min(b, n)))
        else:
            out.append(int(part) - 1)
    return [i for i in out if 0 <= i < n]

def extract_pymupdf(path, page_spec):
    import fitz
    doc = fitz.open(path)
    pages = []
    for i in select_pages(doc.page_count, page_spec):
        pg = doc[i]
        words = []
        for w in pg.get_text("words"):
            words.append({"x0": w[0], "y0": w[1], "x1": w[2], "y1": w[3], "text": w[4]})
        rects = []
        try:
            for d in pg.get_drawings():
                r = d["rect"]
                if r.width >= 0.5 and r.height >= 0.5:
                    rects.append({"x0": r.x0, "y0": r.y0, "x1": r.x1, "y1": r.y1,
                                  "stroke": bool(d.get("stroke")), "fill": bool(d.get("fill"))})
        except Exception as e:
            log(f"[warn] get_drawings p{i+1}: {e}")
        tables = []
        try:
            for tab in pg.find_tables():
                rows = []
                for row in tab.rows:
                    cells = []
                    for c in row.cells:
                        cells.append((c.text or "").strip() if c is not None else "")
                    rows.append(cells)
                tables.append({"bbox": [tab.bbox[0], tab.bbox[1], tab.bbox[2], tab.bbox[3]],
                               "rows": rows})
        except Exception as e:
            log(f"[warn] find_tables p{i+1}: {e}")
        pages.append({"page": i + 1, "width": pg.rect.width, "height": pg.rect.height,
                      "words": words, "rects": rects, "tables_raw": tables})
    doc.close()
    return pages

def extract_pdftotext(path, page_spec):
    tmp = tempfile.mkdtemp(prefix="pdflayout_")
    out_html = os.path.join(tmp, "out.html")
    subprocess.run(["pdftotext", "-bbox", path, out_html], check=True, capture_output=True)
    html = open(out_html, encoding="utf-8", errors="replace").read()
    pages = []
    page_re = re.compile(r'<page width="([\d.]+)" height="([\d.]+)"[^>]*>(.*?)</page>', re.S)
    word_re = re.compile(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</word>', re.S)
    allowed = None
    for pi, m in enumerate(page_re.finditer(html), start=1):
        if allowed is None:
            n_pages = len(page_re.findall(html))
            allowed = set(select_pages(n_pages, page_spec))
        if pi - 1 not in allowed:
            continue
        w = float(m.group(1)); h = float(m.group(2))
        words = []
        for wm in word_re.finditer(m.group(3)):
            txt = re.sub(r"<[^>]+>", "", wm.group(5))
            txt = txt.replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">")
            words.append({"x0": float(wm.group(1)), "y0": float(wm.group(2)),
                          "x1": float(wm.group(3)), "y1": float(wm.group(4)), "text": txt})
        pages.append({"page": pi, "width": w, "height": h, "words": words, "rects": [], "tables_raw": []})
    return pages

def extract_pypdf(path, page_spec):
    from pypdf import PdfReader
    r = PdfReader(path)
    pages = []
    for i in select_pages(len(r.pages), page_spec):
        try:
            txt = r.pages[i].extract_text() or ""
        except Exception as e:
            txt = ""
            log(f"[warn] pypdf extract p{i+1} failed: {e}")
        words = []
        y = 0.0
        for ln in txt.splitlines():
            x = 0.0
            for tok in ln.split():
                words.append({"x0": x, "y0": y, "x1": x + len(tok) * 6, "y1": y + 10, "text": tok})
                x += (len(tok) + 1) * 6
            y += 12.0
        pages.append({"page": i + 1, "width": 612.0, "height": 792.0,
                      "words": words, "rects": [], "tables_raw": []})
    return pages

# ----------------------------------------------------------------------
# 结构重建
# ----------------------------------------------------------------------
HEADING_RE = re.compile(r"^\s*(\d+(\.\d+)*\.?)\s+[A-Za-z\u4e00-\u9fff]", re.U)
MATH_CHARS = set("∑∫∏±×÷=≠<>≤≥∞∂∇√≈∈∉⊂∪∩∧∨→↔°′″αβγδεζηθικλμνξπρστυφχψω")
CAPTION_RE = re.compile(r"^\s*(Fig\.?\s*\d+|Figure\s*\d+|Table\s*\d+|图\s*\d+|表\s*\d+)\b", re.I)
FIGURE_RE = re.compile(r"^\s*(Fig\.?|Figure|图)\s*\d+", re.I)
REFERENCE_RE = re.compile(r"^\s*\[\d{1,3}\]")
FOOTNOTE_RE = re.compile(r"^\s*[*\u2217\u2020\u2021\u00a7\u00b6#]\s")
EXACT_HEADINGS = {
    "abstract", "introduction", "method", "methods", "materials", "results",
    "discussion", "conclusion", "conclusions", "references", "acknowledgment",
    "acknowledgements", "acknowledgments", "appendix", "appendices", "background",
    "related work", "experiments", "experimental", "setup", "approach", "overview",
    "summary", "limitations", "supplementary", "摘要", "引言", "方法", "结果",
    "讨论", "结论", "参考文献", "致谢", "附录", "背景", "相关工作", "实验",
}
UNNUMBERED_HEADINGS = {
    "abstract", "introduction", "method", "methods", "materials", "results",
    "discussion", "conclusion", "conclusions", "references", "acknowledgment",
    "acknowledgements", "acknowledgments", "appendix", "appendices", "background",
    "related", "experiment", "experiments", "experimental", "setup", "approach",
    "overview", "summary", "limitations", "implementation", "evaluation", "training",
    "inference", "dataset", "datasets", "supplementary",
}
CN_HEADINGS = {
    "摘要", "引言", "方法", "结果", "讨论", "结论", "参考文献", "致谢", "附录",
    "背景", "相关工作", "实验", "评估", "总结", "概述", "实现", "训练", "推理",
    "数据集", "局限",
}

def line_median_height(line):
    hs = sorted(w["y1"] - w["y0"] for w in line["words"])
    return hs[len(hs) // 2] if hs else 0.0

def filter_artifact_words(words):
    """剔除异常高的"词"（水印、旋转竖排文本、超大字形）。

    某些 PDF 的页边水印被 pdftotext/PyMuPDF 报成横跨整栏高度的大包围盒，
    会把按 y 聚行的结果污染成一条巨行。用相对字号阈值过滤。
    """
    if not words:
        return words
    hs = sorted(w["y1"] - w["y0"] for w in words)
    median_h = hs[len(hs) // 2]
    threshold = max(median_h * 3.0, 30.0)
    kept = [w for w in words if (w["y1"] - w["y0"]) <= threshold]
    return kept

def looks_like_formula(line_text):
    t = line_text
    if re.search(r"\(\d+(\.\d+)*\)\s*$", t) and len(t) < 80:
        return True
    m = sum(1 for ch in t if ch in MATH_CHARS)
    return m >= 2 or (m >= 1 and len(t) < 60)

def split_line_into_cells(words):
    """把一行词按大 x 间隔拆成单元格。

    单元格之间的空白缝通常远大于词间空格；用固定阈值（约 2–3 倍词间距）
    拆分，避免用本行中位数在单词格行上失效。
    """
    ws = sorted(words, key=lambda w: w["x0"])
    if len(ws) < 2:
        return [ws]
    threshold = 14.0
    cells = [[ws[0]]]
    for i in range(1, len(ws)):
        if ws[i]["x0"] - ws[i - 1]["x1"] > threshold:
            cells.append([ws[i]])
        else:
            cells[-1].append(ws[i])
    return cells

def detect_borderless_tables(words, page_w, page_h):
    """检测无框线表格：连续多行、每行 >=2 单元格、列边界横向对齐。"""
    if len(words) < 25:
        return []
    ws = sorted(words, key=lambda w: (w["y0"], w["x0"]))
    yrows = []
    for w in ws:
        placed = False
        for r in yrows:
            overlap = min(w["y1"], r["y1"]) - max(w["y0"], r["y0"])
            if overlap > 0.5 * min(w["y1"] - w["y0"], r["y1"] - r["y0"]):
                r["words"].append(w)
                r["y0"] = min(r["y0"], w["y0"]); r["y1"] = max(r["y1"], w["y1"])
                placed = True
                break
        if not placed:
            yrows.append({"words": [w], "y0": w["y0"], "y1": w["y1"]})
    yrows.sort(key=lambda r: r["y0"])

    tables = []
    i = 0
    n = len(yrows)
    while i < n:
        cells_i = split_line_into_cells(yrows[i]["words"])
        if len(cells_i) < 2:
            i += 1
            continue
        grid_rows = []
        col_edges = None
        j = i
        while j < n:
            cells = split_line_into_cells(yrows[j]["words"])
            if len(cells) < 2 or len(cells) != len(cells_i):
                break
            edges = [(min(w["x0"] for w in c), max(w["x1"] for w in c)) for c in cells]
            if col_edges is None:
                col_edges = edges
            else:
                # 列边界由左边缘决定；右边缘随单元格文本宽度变化，不参与对齐
                aligned = all(abs(edges[k][0] - col_edges[k][0]) < 20
                              for k in range(len(edges)))
                if not aligned:
                    break
            grid_rows.append((yrows[j], cells))
            j += 1
        if len(grid_rows) >= 4:
            x0 = min(min(w["x0"] for w in r["words"]) for r, _ in grid_rows)
            x1 = max(max(w["x1"] for w in r["words"]) for r, _ in grid_rows)
            y0 = grid_rows[0][0]["y0"]; y1 = grid_rows[-1][0]["y1"]
            rows = [[" ".join(w["text"] for w in c).strip() for c in cells]
                    for _, cells in grid_rows]
            # 排除"作者列表/参考文献/引文/可视化"式误判：
            #   - 单元格含邮箱 @（作者列表）
            #   - 平均单元格过长（引文/长句，非表格）
            #   - 行内容大量重复（注意力可视化等重复样本，非表格）
            flat = " ".join(" ".join(r) for r in rows)
            cell_lens = [len(c) for r in rows for c in r]
            avg_cell = sum(cell_lens) / len(cell_lens) if cell_lens else 0
            joined = [" | ".join(r) for r in rows]
            dup_ratio = 1.0 - len(set(joined)) / len(joined)
            if "@" in flat or avg_cell > 40 or dup_ratio > 0.4:
                i += 1
                continue
            tables.append({"bbox": [x0, y0, x1, y1], "rows": rows})
            i = j
        else:
            i += 1
    return tables

def classify_block(txt, line_h, median_h, is_first_page, page_index):
    """判定块的类型（按优先级）。"""
    t = txt.strip()
    if CAPTION_RE.match(t):
        return "figure_caption" if FIGURE_RE.match(t) else "table_caption"
    if t.lower().rstrip(".") in EXACT_HEADINGS:
        return "heading"
    if HEADING_RE.match(t):
        return "heading"
    if REFERENCE_RE.match(t):
        return "reference"
    if FOOTNOTE_RE.match(t):
        return "footnote"
    first_word = t.split()[0].rstrip(".:").lower() if t.split() else ""
    if (line_h > median_h * 1.25 and len(t) < 80
            and (first_word in UNNUMBERED_HEADINGS or first_word in CN_HEADINGS)):
        return "heading"
    if looks_like_formula(t):
        return "formula"
    return "paragraph"

def build_document(pages):
    doc = {"pages": [], "sections": [], "formulas": [], "tables": [], "warnings": []}
    all_h = []
    for pg in pages:
        for ln in cluster_into_lines(pg["words"]):
            all_h.append(line_median_height(ln))
    median_h = sorted(all_h)[len(all_h) // 2] if all_h else 10.0

    for pi, pg in enumerate(pages):
        words = filter_artifact_words(pg["words"])
        W, H = pg["width"], pg["height"]
        is_first = (pi == 0)

        # 1) 框线表格（find_tables）+ 无框线表格（词格聚类），标掉表格内词
        used = set()
        tables = []
        for t in pg["tables_raw"]:
            bx = t["bbox"]
            tid = f"p{pg['page']}-t{len(tables)+1}"
            tables.append({"id": tid, "page": pg["page"], "bbox": bx,
                           "rows": t["rows"], "type": "table", "continuation": False})
            for wi, w in enumerate(words):
                if w["x0"] >= bx[0]-2 and w["x1"] <= bx[2]+2 and w["y0"] >= bx[1]-2 and w["y1"] <= bx[3]+2:
                    used.add(wi)
        rem_now = [w for wi, w in enumerate(words) if wi not in used]
        for bt in detect_borderless_tables(rem_now, W, H):
            bx = bt["bbox"]
            tid = f"p{pg['page']}-t{len(tables)+1}"
            tables.append({"id": tid, "page": pg["page"], "bbox": bx,
                           "rows": bt["rows"], "type": "table",
                           "continuation": False, "borderless": True})
            for wi, w in enumerate(words):
                if w["x0"] >= bx[0]-2 and w["x1"] <= bx[2]+2 and w["y0"] >= bx[1]-2 and w["y1"] <= bx[3]+2:
                    used.add(wi)

        rem_words = [w for wi, w in enumerate(words) if wi not in used]
        cuts = find_column_cuts(rem_words, W)
        lines = cluster_into_lines(rem_words)

        decor = []
        body_lines = []
        for l in lines:
            y0, y1 = l["bbox"][1], l["bbox"][3]
            if y1 < H * 0.08 or y0 > H * 0.92:
                decor.append(l)
            else:
                body_lines.append(l)

        for l in body_lines:
            span = line_spans(l, cuts, W) if cuts else False
            l["span_full_width"] = bool(span)
            if span or not cuts:
                l["column"] = None
            else:
                l["column"] = assign_column(sorted(l["words"], key=mid_x)[0], cuts)

        # 栏优先阅读顺序
        spanning = sorted([l for l in body_lines if l["span_full_width"]],
                          key=lambda l: (l["bbox"][1], l["bbox"][0]))
        cols = {}
        for l in body_lines:
            if not l["span_full_width"]:
                cols.setdefault(l["column"] if l["column"] is not None else 0, []).append(l)
        for c in cols:
            cols[c].sort(key=lambda l: (l["bbox"][1], l["bbox"][0]))
        ordered = spanning[:]
        for c in sorted(cols):
            ordered.extend(cols[c])

        blocks = []
        block_id = 0
        for l in ordered:
            block_id += 1
            txt = l["text"]
            lh = line_median_height(l)
            btype = classify_block(txt, lh, median_h, is_first, pi)
            bid = f"p{pg['page']}-b{block_id}"
            if btype == "formula":
                doc["formulas"].append({"page": pg["page"], "block_id": bid,
                                        "text": txt, "bbox": l["bbox"]})
            elif btype == "heading":
                m = HEADING_RE.match(txt)
                number = m.group(1).rstrip(".") if m else None
                level = (txt.count(".") + 1 if (number and "." in number) else
                         (1 if number else 1))
                doc["sections"].append({"level": level, "number": number,
                                        "title": txt, "page": pg["page"], "block_id": bid})
            blocks.append({"id": bid, "page": pg["page"], "type": btype,
                           "bbox": l["bbox"], "text": txt,
                           "span_full_width": l["span_full_width"], "column": l["column"]})

        doc["pages"].append({"page": pg["page"], "width": W, "height": H,
                             "blocks": blocks, "tables": tables,
                             "page_decor": [d["text"] for d in decor],
                             "column_cuts": cuts})
        if is_first:
            annotate_front_matter(doc, blocks)

    # 汇总顶层表格 + 跨页续表合并
    for p in doc["pages"]:
        doc["tables"].extend(p.get("tables", []))
    doc = merge_continued_tables(doc)
    return doc

def annotate_front_matter(doc, blocks):
    """标记首页的标题、作者与摘要，并汇入 doc 顶层字段。"""
    abs_idx = None
    first_section = None
    for i, b in enumerate(blocks):
        if b["type"] == "heading" and b["text"].strip().lower().startswith("abstract"):
            abs_idx = i
        if b["type"] == "heading" and HEADING_RE.match(b["text"]) and first_section is None:
            first_section = i
    limit = abs_idx if abs_idx is not None else first_section
    if limit is None:
        limit = len(blocks)

    # 标题：摘要/首个章节之前、非题注块里字号最大者
    candidates = [b for b in blocks[:limit] if b["type"] == "paragraph"]
    title = None
    if candidates:
        title = max(candidates, key=lambda b: b["bbox"][3] - b["bbox"][1])
        title["type"] = "title"
        doc["title"] = title["text"]
        ti = blocks.index(title)
        # 标题之前的块视为页眉/许可等前置装饰
        for b in blocks[:ti]:
            if b["type"] == "paragraph":
                b["type"] = "page_decor"
        # 标题之后、摘要之前的块判为作者/单位
        authors = []
        for b in blocks[ti + 1:limit]:
            if b["type"] == "paragraph":
                b["type"] = "author"
                authors.append(b["text"])
        doc["authors"] = authors

    # 摘要正文：Abstract 标题之后、首个编号标题/脚注之前
    if abs_idx is not None:
        end = len(blocks)
        for i in range(abs_idx + 1, len(blocks)):
            if blocks[i]["type"] in ("heading", "footnote"):
                end = i
                break
        parts = []
        for b in blocks[abs_idx + 1:end]:
            if b["type"] == "paragraph":
                b["type"] = "abstract"
                parts.append(b["text"])
        doc["abstract"] = " ".join(parts)

def merge_continued_tables(doc):
    """把跨页续表标记为同一逻辑表的续接。"""
    pages = doc["pages"]
    for pi in range(1, len(pages)):
        prev_tables = pages[pi - 1].get("tables", [])
        cur_tables = pages[pi].get("tables", [])
        for ct in cur_tables:
            by = ct["bbox"]
            # 当前表起始靠近页顶，前页有表结束靠近页底
            if by[1] > pages[pi]["height"] * 0.18:
                continue
            for pt in prev_tables:
                pb = pt["bbox"]
                if pb[3] < pages[pi - 1]["height"] * 0.80:
                    continue
                if (pt.get("rows") and ct.get("rows")
                        and len(pt["rows"][0]) == len(ct["rows"][0])):
                    ct["continuation"] = True
                    ct["continuation_of"] = pt["id"]
                    break
    return doc

# ----------------------------------------------------------------------
# 入口
# ----------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pdf")
    ap.add_argument("--json", required=True)
    ap.add_argument("--pages", default=None)
    ap.add_argument("--render", default=None)
    a = ap.parse_args()

    pages = None
    backend = None
    try:
        pages = extract_pymupdf(a.pdf, a.pages); backend = "pymupdf"
    except Exception as e:
        log(f"[info] pymupdf unavailable: {e}")
    if pages is None:
        try:
            pages = extract_pdftotext(a.pdf, a.pages); backend = "pdftotext"
        except Exception as e:
            log(f"[info] pdftotext unavailable: {e}")
    if pages is None:
        pages = extract_pypdf(a.pdf, a.pages); backend = "pypdf"
        log("[warn] falling back to pypdf: no reliable coordinates; reading order is approximate")

    doc = build_document(pages)
    doc["source"] = os.path.abspath(a.pdf)
    doc["backend"] = backend
    doc["page_count"] = len(pages)

    if a.render:
        os.makedirs(a.render, exist_ok=True)
        for p in pages:
            base = os.path.join(a.render, f"page-{p['page']:04d}")
            subprocess.run(["pdftoppm", "-png", "-r", "150", "-f", str(p["page"]),
                            "-l", str(p["page"]), a.pdf, base],
                           check=True, capture_output=True)

    with open(a.json, "w", encoding="utf-8") as f:
        json.dump(doc, f, ensure_ascii=False, indent=2)
    log(f"wrote {a.json} (backend={backend}, pages={len(pages)})")

if __name__ == "__main__":
    main()
