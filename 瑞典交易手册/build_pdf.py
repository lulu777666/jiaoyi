# -*- coding: utf-8 -*-
"""
Zero-dependency Markdown -> Print/Mobile-friendly HTML -> PDF converter
for 《瑞典交易手册》 using local Microsoft Edge headless.
"""

import html
import os
import re
import subprocess
import sys

BASE_DIR = r"D:\程序\交易\瑞典交易手册"
MD_PATH = os.path.join(BASE_DIR, "瑞典交易手册.md")
PDF_PATH = os.path.join(BASE_DIR, "瑞典交易手册.pdf")
TEMP_HTML = os.path.join(os.environ.get("TEMP", BASE_DIR), "ruidian_manual.html")
EDGE_EXE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"


def format_inline(text: str) -> str:
    """Convert inline markdown: code spans, bold, italic, links."""
    # Escape HTML first (protecting placeholders)
    code_tokens = []

    def save_code(m):
        code_tokens.append(html.escape(m.group(1)))
        return f"\x00CODE{len(code_tokens) - 1}\x00"

    s = re.sub(r"`([^`]+)`", save_code, text)
    s = html.escape(s)

    # Links [label](url)
    s = re.sub(
        r"\[([^\]]+)\]\(([^)]+)\)",
        lambda m: f'<a href="{m.group(2)}">{m.group(1)}</a>',
        s,
    )
    # Bold **text**
    s = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)
    # Italic *text*
    s = re.sub(r"(?<!\*)\*([^*\n]+)\*(?!\*)", r"<em>\1</em>", s)

    # Restore inline code
    for idx, val in enumerate(code_tokens):
        s = s.replace(f"\x00CODE{idx}\x00", f"<code>{val}</code>")
    return s


def parse_table(lines):
    rows = []
    for ln in lines:
        cells = [c.strip() for c in ln.strip().strip("|").split("|")]
        rows.append(cells)
    if len(rows) < 2:
        return ""
    header = rows[0]
    align_row = rows[1]
    aligns = []
    for a in align_row:
        a = a.strip()
        if a.startswith(":") and a.endswith(":"):
            aligns.append("center")
        elif a.endswith(":"):
            aligns.append("right")
        else:
            aligns.append("left")

    out = ['<div class="table-wrap"><table><thead><tr>']
    for i, h in enumerate(header):
        al = aligns[i] if i < len(aligns) else "left"
        out.append(f'<th style="text-align:{al}">{format_inline(h)}</th>')
    out.append("</tr></thead><tbody>")
    for r in rows[2:]:
        out.append("<tr>")
        for i, cell in enumerate(r):
            al = aligns[i] if i < len(aligns) else "left"
            out.append(f'<td style="text-align:{al}">{format_inline(cell)}</td>')
        out.append("</tr>")
    out.append("</tbody></table></div>")
    return "\n".join(out)


def md_to_html_body(md_text: str) -> str:
    lines = md_text.splitlines()
    out = []
    i = 0
    n = len(lines)
    first_h1_skipped = False

    while i < n:
        line = lines[i]
        stripped = line.strip()

        # Skip empty lines
        if not stripped:
            i += 1
            continue

        # Skip top H1 (rendered in custom cover header)
        if not first_h1_skipped and stripped.startswith("# "):
            first_h1_skipped = True
            i += 1
            continue

        # Horizontal rule
        if re.match(r"^-{3,}$", stripped):
            out.append('<hr class="divider">')
            i += 1
            continue

        # Fenced code block ```...```
        if stripped.startswith("```"):
            lang = stripped[3:].strip()
            i += 1
            code_lines = []
            while i < n and not lines[i].strip().startswith("```"):
                code_lines.append(lines[i])
                i += 1
            i += 1  # skip closing ```
            code_esc = html.escape("\n".join(code_lines))
            label = "TC2000 20日 ADR% 官方原版公式" if "H0/L0" in code_esc else (lang or "公式 / 代码")
            out.append(
                f'<div class="code-card"><div class="code-label">{html.escape(label)}</div>'
                f"<pre><code>{code_esc}</code></pre></div>"
            )
            continue

        # Display math block $$...$$
        if stripped.startswith("$$") and stripped.endswith("$$") and len(stripped) > 4:
            # Render known position sizing formula cleanly without MathJax
            raw_math = stripped[2:-2].strip()
            if "买入股数" in raw_math:
                out.append(
                    '<div class="formula-card">'
                    '<div class="formula-label">风险倒推股数核心公式（以亏定仓）</div>'
                    '<div class="formula-body">'
                    '<span class="f-lhs">买入股数</span>'
                    '<span class="f-eq">＝</span>'
                    '<span class="f-frac">'
                    '<span class="f-num">总账户净值 × 单笔风险百分比</span>'
                    '<span class="f-den">入场价 − 止损价</span>'
                    '</span>'
                    '</div></div>'
                )
            else:
                out.append(f'<div class="formula-card"><div class="formula-body">{html.escape(raw_math)}</div></div>')
            i += 1
            continue

        # Image ![alt](src)
        img_m = re.match(r"^!\[([^\]]*)\]\(([^)]+)\)$", stripped)
        if img_m:
            alt = img_m.group(1)
            rel_src = img_m.group(2).replace("\\", "/")
            abs_path = os.path.normpath(os.path.join(BASE_DIR, rel_src))
            uri = "file:///" + abs_path.replace("\\", "/")
            out.append(
                '<figure class="chart-card">'
                f'<img src="{uri}" alt="{html.escape(alt)}">'
                f'<figcaption>{html.escape(alt)}</figcaption>'
                '</figure>'
            )
            i += 1
            continue

        # Headings
        if stripped.startswith("## "):
            title = stripped[3:].strip()
            out.append(f'<h2>{format_inline(title)}</h2>')
            i += 1
            continue
        if stripped.startswith("### "):
            title = stripped[4:].strip()
            out.append(f'<h3>{format_inline(title)}</h3>')
            i += 1
            continue

        # Blockquote > ...
        if stripped.startswith(">"):
            bq_lines = []
            while i < n and lines[i].strip().startswith(">"):
                txt = re.sub(r"^>\s?", "", lines[i].strip())
                bq_lines.append(txt)
                i += 1
            joined = " ".join(bq_lines)
            cls = "callout"
            if "警告" in joined or "切忌" in joined:
                cls = "callout warn"
            elif "资料核实" in joined:
                cls = "callout info"
            html_parts = []
            for bl in bq_lines:
                if bl.strip():
                    html_parts.append(f"<p>{format_inline(bl)}</p>")
            out.append(f'<div class="{cls}">{"".join(html_parts)}</div>')
            continue

        # Table | ... |
        if stripped.startswith("|") and i + 1 < n and re.match(r"^\|[\s:\-\|]+\|$", lines[i + 1].strip()):
            tlines = []
            while i < n and lines[i].strip().startswith("|"):
                tlines.append(lines[i])
                i += 1
            out.append(parse_table(tlines))
            continue

        # Lists (ordered or unordered, including indented sub-bullets)
        if re.match(r"^(\s*)(-|\*|\d+\.)\s+", line):
            def is_list_line(ln_str):
                return bool(re.match(r"^(\s*)(-|\*|\d+\.)\s+", ln_str))

            list_items = []
            while i < n and is_list_line(lines[i]):
                m = re.match(r"^(\s*)(-|\*|\d+\.)\s+(.*)$", lines[i])
                indent = len(m.group(1))
                marker = m.group(2)
                content = m.group(3)
                is_ord = marker.endswith(".")
                list_items.append((indent, is_ord, content))
                i += 1

            # Group into clean HTML lists supporting 1 level nesting
            k = 0
            while k < len(list_items):
                base_indent, is_ord, content = list_items[k]
                tag = "ol" if is_ord else "ul"
                out.append(f"<{tag}>")
                while k < len(list_items) and list_items[k][0] == base_indent and list_items[k][1] == is_ord:
                    out.append(f"<li>{format_inline(list_items[k][2])}")
                    k += 1
                    # Collect sub-items
                    if k < len(list_items) and list_items[k][0] > base_indent:
                        sub_tag = "ol" if list_items[k][1] else "ul"
                        out.append(f"<{sub_tag}>")
                        while k < len(list_items) and list_items[k][0] > base_indent:
                            out.append(f"<li>{format_inline(list_items[k][2])}</li>")
                            k += 1
                        out.append(f"</{sub_tag}>")
                    out.append("</li>")
                out.append(f"</{tag}>")
            continue

        # Regular paragraph (join consecutive non-special lines)
        para_lines = [stripped]
        i += 1
        while i < n:
            nxt = lines[i]
            ns = nxt.strip()
            if (
                not ns
                or ns.startswith("#")
                or ns.startswith(">")
                or ns.startswith("```")
                or ns.startswith("$$")
                or ns.startswith("|")
                or ns.startswith("![")
                or re.match(r"^-{3,}$", ns)
                or re.match(r"^(\s*)(-|\*|\d+\.)\s+", nxt)
            ):
                break
            para_lines.append(ns)
            i += 1
        para_text = " ".join(para_lines)
        if para_text.startswith("*本手册") and para_text.endswith("*"):
            out.append(f'<div class="doc-foot">{format_inline(para_text.strip("*"))}</div>')
        elif para_text.startswith("*注：") and para_text.endswith("*"):
            out.append(f'<p class="note-line">{format_inline(para_text)}</p>')
        else:
            out.append(f"<p>{format_inline(para_text)}</p>")

    return "\n".join(out)


CSS = """
@page {
  size: A4 portrait;
  margin: 10mm 11mm 10.5mm 11mm;
}
* { box-sizing: border-box; }
body {
  margin: 0;
  padding: 0;
  background: #ffffff;
  color: #1e293b;
  font-family: "Microsoft YaHei", "PingFang SC", "Hiragino Sans GB", sans-serif;
  font-size: 9.6pt;
  line-height: 1.56;
  -webkit-print-color-adjust: exact;
  print-color-adjust: exact;
}
.cover {
  background: linear-gradient(135deg, #0f172a 0%, #1e293b 65%, #1e3a5f 100%);
  color: #f8fafc;
  padding: 16px 22px 14px;
  border-radius: 12px;
  border-left: 6px solid #f59e0b;
  margin-bottom: 12px;
}
.cover-tag {
  display: inline-block;
  font-size: 8.5pt;
  font-weight: 700;
  letter-spacing: 0.8px;
  color: #fde68a;
  background: rgba(245, 158, 11, 0.2);
  border: 1px solid rgba(245, 158, 11, 0.45);
  border-radius: 999px;
  padding: 2px 10px;
  margin-bottom: 8px;
}
.cover h1 {
  margin: 0 0 6px;
  font-size: 20pt;
  line-height: 1.28;
  font-weight: 800;
  color: #ffffff;
}
.cover-sub {
  margin: 0 0 10px;
  font-size: 10.5pt;
  color: #cbd5e1;
}
.cover-meta {
  font-size: 8.5pt;
  color: #94a3b8;
  border-top: 1px solid rgba(255,255,255,0.14);
  padding-top: 8px;
  display: flex;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 8px;
}
h2 {
  font-size: 12.6pt;
  font-weight: 800;
  color: #0f172a;
  margin: 14px 0 7px;
  padding: 4px 0 4px 10px;
  border-left: 4px solid #d97706;
  background: #f8fafc;
  border-radius: 0 6px 6px 0;
  break-after: avoid;
  page-break-after: avoid;
}
h3 {
  font-size: 10.4pt;
  font-weight: 700;
  color: #1e3a8a;
  margin: 10px 0 5px;
  break-after: avoid;
  page-break-after: avoid;
}
p {
  margin: 3.5px 0 5.5px;
  text-align: justify;
}
.note-line {
  font-size: 8.8pt;
  color: #64748b;
  margin: 2px 0 10px;
}
ul, ol {
  margin: 5px 0 9px;
  padding-left: 22px;
}
li {
  margin: 3.5px 0;
}
li > ul, li > ol {
  margin: 3px 0 4px;
}
strong {
  color: #0f172a;
  font-weight: 700;
}
code {
  font-family: Consolas, "Courier New", monospace;
  font-size: 9.2pt;
  background: #f1f5f9;
  color: #b45309;
  padding: 1px 5px;
  border-radius: 4px;
  border: 1px solid #e2e8f0;
}
hr.divider {
  border: none;
  border-top: 1px dashed #cbd5e1;
  margin: 14px 0;
}
.callout {
  border-radius: 8px;
  padding: 9px 13px;
  margin: 9px 0 11px;
  background: #f8fafc;
  border: 1px solid #cbd5e1;
  border-left: 4px solid #3b82f6;
  font-size: 9.6pt;
  break-inside: avoid;
  page-break-inside: avoid;
}
.callout.info {
  background: #eff6ff;
  border-color: #bfdbfe;
  border-left-color: #2563eb;
}
.callout.warn {
  background: #fef2f2;
  border-color: #fecaca;
  border-left-color: #dc2626;
}
.callout p {
  margin: 3px 0;
}
.table-wrap {
  margin: 9px 0 12px;
  border-radius: 8px;
  overflow: hidden;
  border: 1px solid #cbd5e1;
  break-inside: avoid;
  page-break-inside: avoid;
}
table {
  width: 100%;
  border-collapse: collapse;
  font-size: 8.6pt;
  line-height: 1.44;
}
thead th {
  background: #0f172a;
  color: #f8fafc;
  font-weight: 700;
  padding: 5.5px 7px;
  border-bottom: 2px solid #d97706;
}
thead th:first-child, tbody td:first-child {
  white-space: nowrap;
}
tbody td {
  padding: 4.5px 7px;
  border-top: 1px solid #e2e8f0;
  vertical-align: top;
}
tbody tr:nth-child(even) td {
  background: #f8fafc;
}
tbody tr {
  break-inside: avoid;
  page-break-inside: avoid;
}
.code-card {
  margin: 10px 0 12px;
  border-radius: 8px;
  overflow: hidden;
  border: 1px solid #334155;
  background: #0f172a;
  break-inside: avoid;
  page-break-inside: avoid;
}
.code-label {
  background: #1e293b;
  color: #fbbf24;
  font-size: 8.5pt;
  font-weight: 700;
  padding: 4px 12px;
  border-bottom: 1px solid #334155;
}
.code-card pre {
  margin: 0;
  padding: 10px 14px;
  overflow-x: hidden;
}
.code-card pre code {
  background: transparent;
  border: none;
  padding: 0;
  color: #e2e8f0;
  font-size: 8.8pt;
  line-height: 1.55;
}
.formula-card {
  margin: 10px 0 12px;
  background: #f0fdf4;
  border: 1.5px solid #86efac;
  border-radius: 10px;
  padding: 12px 16px;
  text-align: center;
  break-inside: avoid;
  page-break-inside: avoid;
}
.formula-label {
  font-size: 8.8pt;
  font-weight: 700;
  color: #166534;
  margin-bottom: 7px;
}
.formula-body {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 10px;
  font-size: 11.5pt;
  font-weight: 800;
  color: #0f172a;
}
.f-frac {
  display: inline-flex;
  flex-direction: column;
  align-items: center;
}
.f-num {
  padding: 0 10px 3px;
  border-bottom: 2px solid #0f172a;
}
.f-den {
  padding: 3px 10px 0;
}
.chart-card {
  margin: 8px 0 10px;
  padding: 6px;
  background: #0f172a;
  border: 1px solid #334155;
  border-radius: 10px;
  text-align: center;
  break-inside: avoid;
  page-break-inside: avoid;
}
.chart-card img {
  width: 100%;
  height: auto;
  display: block;
  border-radius: 6px;
}
.chart-card figcaption {
  margin-top: 6px;
  font-size: 8.6pt;
  color: #cbd5e1;
  font-weight: 600;
}
.doc-foot {
  margin-top: 14px;
  padding: 8px 12px;
  background: #f1f5f9;
  border-radius: 6px;
  font-size: 8.5pt;
  color: #64748b;
  text-align: center;
}
"""


def main():
    if not os.path.exists(MD_PATH):
        raise FileNotFoundError(MD_PATH)
    with open(MD_PATH, "r", encoding="utf-8") as f:
        md_text = f.read()

    body = md_to_html_body(md_text)
    full_html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<title>瑞典交易手册｜Kristjan Kullamägi（Qullamaggie）交易系统完全学习手册</title>
<style>{CSS}</style>
</head>
<body>
  <header class="cover">
    <div class="cover-tag">一手资料核实版 · 手机微信收藏阅读</div>
    <h1>瑞典交易手册</h1>
    <p class="cover-sub">Kristjan Kullamägi（Qullamaggie）动量突破交易系统完全学习手册</p>
    <div class="cover-meta">
      <span>核实来源：qullamaggie.com · Swing Trading School · Chat With Traders #212 · Skatteverket</span>
      <span>配图：5 张高清 K 线与数据图解（美股绿涨红跌）</span>
    </div>
  </header>
  {body}
</body>
</html>
"""
    with open(TEMP_HTML, "w", encoding="utf-8") as f:
        f.write(full_html)
    print(f"HTML written: {TEMP_HTML} ({len(full_html)} chars)")

    html_uri = "file:///" + TEMP_HTML.replace("\\", "/")
    cmd = [
        EDGE_EXE,
        "--headless=new",
        "--disable-gpu",
        "--no-pdf-header-footer",
        f"--print-to-pdf={PDF_PATH}",
        html_uri,
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=60)
    if res.returncode != 0 or not os.path.exists(PDF_PATH):
        print("STDERR:", res.stderr)
        sys.exit(1)
    size_kb = os.path.getsize(PDF_PATH) // 1024
    print(f"PDF generated successfully: {PDF_PATH} ({size_kb} KB)")


if __name__ == "__main__":
    main()
