#!/usr/bin/env python3
"""paper.md -> two-column A4 paper (HTML -> Edge headless PDF -> running header/page numbers).

Markdown extensions used by paper.md:
  @fig wide|col <path>   next non-empty line is the caption
  [@key; @key2]          citation, numbered by first appearance
  @refs                  reference list
"""
import re
import subprocess
import sys
from html import escape
from pathlib import Path

import fitz
import markdown
from PIL import Image

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "paper.md"
HTML = ROOT / "paper.html"
WIDE_TABLES = {1, 2}
PDF = ROOT / "[26-2-10][논문]엔지니어 업무 흐름 학습 기반 반도체 품질 분석 시스템 설계.pdf"
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
HEADER = "대학원 인공지능 전공 프로젝트 · 조번호 26-2-10"

# Reference entries: (first-author surname + initials, title, venue (italic), tail)
REFS = {
    "wu2015": 'Wu, M.-J. et al., "Wafer map failure pattern recognition and similarity ranking for large-scale data sets," <i>IEEE Trans. Semicond. Manuf.</i>, <b>28</b>(1), pp. 1-12, 2015. doi:10.1109/TSM.2014.2364237',
    "batool2021": 'Batool, U. et al., "A systematic review of deep learning for silicon wafer defect recognition," <i>IEEE Access</i>, <b>9</b>, pp. 116572-116593, 2021. doi:10.1109/ACCESS.2021.3106171',
    "kim2022": 'Kim, T. et al., "Advances in machine learning and deep learning applications towards wafer map defect recognition and classification: a review," <i>J. Intell. Manuf.</i>, 2022. doi:10.1007/s10845-022-01994-1',
    "dobrovsky2025": 'Dobrovsky, A. et al., "Intelligent assistants for the semiconductor failure analysis with LLM-based planning agents," <i>Proc. ISTFA 2025</i> (ASM), pp. 41-58, 2025. doi:10.31399/asm.cp.istfa2025p0041',
    "toolformer2023": 'Schick, T. et al., "Toolformer: Language models can teach themselves to use tools," <i>Adv. Neural Inf. Process. Syst.</i>, <b>36</b>, pp. 68539-68551, 2023.',
    "react2023": 'Yao, S. et al., "ReAct: Synergizing reasoning and acting in language models," <i>Proc. Int. Conf. Learn. Represent. (ICLR)</i>, 2023.',
    "gorilla2024": 'Patil, S. G. et al., "Gorilla: Large language model connected with massive APIs," <i>Adv. Neural Inf. Process. Syst.</i>, <b>37</b>, pp. 126544-126565, 2024.',
    "toolllm2024": 'Qin, Y. et al., "ToolLLM: Facilitating large language models to master 16000+ real-world APIs," <i>Proc. ICLR</i>, 2024.',
    "agentbench2024": 'Liu, X. et al., "AgentBench: Evaluating LLMs as agents," <i>Proc. ICLR</i>, 2024.',
    "agenttuning2024": 'Zeng, A. et al., "AgentTuning: Enabling generalized agent abilities for LLMs," <i>Findings of the Association for Computational Linguistics: ACL 2024</i>, pp. 3053-3077, 2024.',
    "fireact2023": 'Chen, B. et al., "FireAct: Toward language agent fine-tuning," <i>arXiv:2310.05915</i>, 2023.',
    "dagger2011": 'Ross, S. et al., "A reduction of imitation learning and structured prediction to no-regret online learning," <i>Proc. Int. Conf. Artif. Intell. Stat. (AISTATS)</i>, <b>15</b>, pp. 627-635, 2011.',
    "gong2025": 'Gong, W. et al., "Harnessing collective intelligence of multi-agent LLM systems for sensor failure reasoning in smart manufacturing," <i>J. Ind. Inf. Integr.</i>, <b>49</b>, 101012, 2025.',
    "hdbscan2013": 'Campello, R. J. G. B. et al., "Density-based clustering based on hierarchical density estimates," <i>Proc. Pacific-Asia Conf. Knowl. Discov. Data Min. (PAKDD)</i>, 2013. doi:10.1007/978-3-642-37456-2_14',
    "convnext2023": 'Woo, S. et al., "ConvNeXt V2: Co-designing and scaling ConvNets with masked autoencoders," <i>Proc. IEEE/CVF Conf. Comput. Vis. Pattern Recognit. (CVPR)</i>, pp. 16133-16142, 2023.',
    "carinthia2024": 'Kofler, C. et al., "Carinthia dataset," version 2, <i>Zenodo</i>, 2024. doi:10.5281/zenodo.10715190',
    "lora2022": 'Hu, E. J. et al., "LoRA: Low-rank adaptation of large language models," <i>Proc. ICLR</i>, 2022.',
    "dpo2023": 'Rafailov, R. et al., "Direct preference optimization: Your language model is secretly a reward model," <i>Adv. Neural Inf. Process. Syst.</i>, <b>36</b>, pp. 53728-53741, 2023.',
    "grpo2024": 'Shao, Z. et al., "DeepSeekMath: Pushing the limits of mathematical reasoning in open language models," <i>arXiv:2402.03300</i>, 2024.',
    "rag2020": 'Lewis, P. et al., "Retrieval-augmented generation for knowledge-intensive NLP tasks," <i>Adv. Neural Inf. Process. Syst.</i>, <b>33</b>, pp. 9459-9474, 2020.',
}

import re as _re
REFS = {k: _re.sub(r"<b>(\d+)</b>", lambda m: "<b>Vol. " + m.group(1) + "</b>", v) for k, v in REFS.items()}

CSS = """
@page { size: A4; margin: 17mm 15mm 15mm 15mm; }
* { box-sizing: border-box; }
html { font-family: "Times New Roman", Batang, "바탕", serif; font-size: 10pt; color: #111; }
body { margin: 0; line-height: 1.46; }
.front { margin-bottom: 4mm; }
.front h1 { font: 700 20pt/1.28 "Malgun Gothic", sans-serif; margin: 0 0 2mm; letter-spacing: -0.3pt; }
.front .en { font: 400 10.5pt/1.35 "Times New Roman", serif; font-style: italic; color: #333; margin: 0 0 3.2mm; }
.front .au { font: 700 12pt/1.3 "Malgun Gothic", sans-serif; margin: 0; }
.front .af { font: 400 9pt/1.4 "Malgun Gothic", sans-serif; color: #444; margin: 0.6mm 0 3.4mm; }
.front .abs { font-weight: 700; -webkit-text-stroke: 0.3pt #111; text-align: justify; margin: 0; padding: 2.6mm 3.2mm; background: #f4f6f8; border-top: 1.4pt solid #1b3a5c; border-bottom: 0.6pt solid #9aa7b4; line-height: 1.46; }
.front .kw { font-size: 9.2pt; margin: 2mm 0 0; }
.front .kw b { font-family: "Malgun Gothic", sans-serif; }
main { column-count: 2; column-gap: 5mm; text-align: justify; word-break: keep-all; overflow-wrap: break-word; }
main p { margin: 0 0 1.2mm; text-indent: 5mm; orphans: 2; widows: 2; }
h2, h3, h4 { font-family: "Malgun Gothic", sans-serif; break-after: avoid; text-align: left; text-indent: 0; }
h2 { font-size: 12pt; margin: 5mm 0 1.6mm; padding-bottom: 0.6mm; border-bottom: 0.7pt solid #1b3a5c; color: #1b3a5c; }
h3 { font-size: 10.4pt; margin: 3.2mm 0 1mm; }
h4 { font-size: 10pt; margin: 2.4mm 0 0.8mm; color: #222; }
main > h2:first-child { margin-top: 0; }
p strong { font-family: "Malgun Gothic", sans-serif; font-size: 9.4pt; }
figure { margin: 2.2mm 0 3.2mm; padding: 0; text-indent: 0; text-align: left; break-inside: avoid; }
figure img { display: block; width: 100%; height: auto; }
figure.wide { column-span: all; margin: 2.6mm 0 3.6mm; }
figure.wide img { width: 100%; }
figcaption { font: 400 9pt/1.42 "Batang", serif; margin-top: 1.4mm; text-align: justify; word-break: keep-all; }
figcaption b { font-family: "Malgun Gothic", sans-serif; font-size: 8.8pt; }
.tbl.wide { column-span: all; }
.tbl.wide td:first-child { white-space: nowrap; }
.tbl.long { break-inside: auto; }
.tbl.long tr { break-inside: avoid; }
.tbl { margin: 2.2mm 0 3.2mm; break-inside: avoid; text-indent: 0; text-align: left; }
.tbl .cap { font: 400 9pt/1.42 "Batang", serif; margin: 0 0 1.2mm; text-indent: 0; }
.tbl .cap b { font-family: "Malgun Gothic", sans-serif; font-size: 8.8pt; }
table { border-collapse: collapse; width: 100%; font: 400 8.6pt/1.38 "Batang", serif; border-top: 1.3pt solid #000; border-bottom: 1.3pt solid #000; text-align: left; word-break: keep-all; }
th { font: 700 8.6pt/1.38 "Malgun Gothic", sans-serif; border-bottom: 0.7pt solid #000; padding: 1.1mm 1.3mm; text-align: left; }
td { padding: 0.9mm 1.3mm; vertical-align: top; }
td:first-child { font-family: "Malgun Gothic", sans-serif; font-size: 8.3pt; }
table { table-layout: auto; max-width: 100%; }
td.ok { background: #E6F3EA; color: #1b6b3a; font-weight: 700; text-align: center; }
td.bad { background: #F8DDD9; color: #a02818; font-weight: 700; text-align: center; }
td, th { overflow-wrap: break-word; }
.refs p { font-size: 9pt; line-height: 1.38; margin: 0 0 1mm; padding-left: 6mm; text-indent: -6mm; text-align: left; word-break: normal; overflow-wrap: anywhere; }
code { font-family: Consolas, monospace; font-size: 8.4pt; word-break: break-all; }
sup { font-size: 7pt; line-height: 0; }
"""


def build_html():
    text = SRC.read_text(encoding="utf-8")
    lines = text.splitlines()
    title = lines[0][2:].strip()
    en, author, affil = (lines[i].strip() for i in (2, 4, 6))
    abs_i = next(i for i, l in enumerate(lines) if l.startswith("**Abstract**"))
    abstract = lines[abs_i].replace("**Abstract** - ", "", 1).strip()
    keywords = lines[abs_i + 2].replace("**Keywords:**", "", 1).strip()
    body = "\n".join(lines[abs_i + 3:])

    # citation numbering by first appearance (body text order)
    order = []

    def cite(m):
        nums = []
        for key in re.findall(r"@([A-Za-z0-9]+)", m.group(1)):
            if key not in REFS:
                raise KeyError("unknown reference key: " + key)
            if key not in order:
                order.append(key)
            nums.append(order.index(key) + 1)
        return "[" + ", ".join(str(n) for n in sorted(nums)) + "]"

    body = re.sub(r"\[((?:@[A-Za-z0-9]+(?:;\s*)?)+)\]", cite, body)

    # figures
    def fig(m):
        kind, width, path, caption = m.group(1), m.group(2), m.group(3), m.group(4).strip()
        caption_html = markdown.markdown(caption).removeprefix("<p>").removesuffix("</p>")
        style = f' style="width:{width}%;margin:0 auto"' if width else ""
        return (f'<figure class="{kind}"><img src="{path}" alt=""{style}>'
                f'<figcaption>{caption_html}</figcaption></figure>')

    body = re.sub(r"^@fig (wide|col)(?::(\d+))? (\S+)\n(.+)$", fig, body, flags=re.M)

    # reference list
    refs_html = '<div class="refs">' + "".join(
        f"<p>[{i + 1}] {REFS[k]}</p>" for i, k in enumerate(order)) + "</div>"
    unused = set(REFS) - set(order)
    if unused:
        print("WARNING unused references:", sorted(unused), file=sys.stderr)
    body = body.replace("@refs", "@@REFS@@")

    html_body = markdown.markdown(body, extensions=["tables", "md_in_html"])
    # table captions: <p><strong>Table N.</strong> ...</p> directly before <table>
    html_body = re.sub(r'<p>(<strong>Table \d+\.</strong>.*?)</p>\s*(<table>.*?</table>)',
                       r'<div class="tbl"><p class="cap">\1</p>\2</div>', html_body, flags=re.S)
    def tbl_cls(m):
        num = re.search(r"Table (\d+)\.", m.group(1))
        cls = "tbl"
        if m.group(1).count("<tr>") >= 99:
            cls += " long"
        if num and int(num.group(1)) in WIDE_TABLES:
            cls += " wide"
        return f'<div class="{cls}">' + m.group(1) + "</div>"

    html_body = re.sub(r'<div class="tbl">(.*?)</div>', tbl_cls, html_body, flags=re.S)
    html_body = re.sub(r"<td>(0/\d+\*?)</td>", lambda m: '<td class="ok">' + m.group(1) + '</td>', html_body)
    html_body = re.sub(r"<td>([1-9]\d*/\d+)</td>", lambda m: '<td class="bad">' + m.group(1) + '</td>', html_body)
    html_body = html_body.replace("<strong>Table", "<b>Table").replace("<strong>Figure", "<b>Figure")
    html_body = re.sub(r"(<b>(?:Table|Figure) \d+\.)</strong>", r"\1</b>", html_body)
    html_body = html_body.replace("<p>@@REFS@@</p>", refs_html)

    doc = f"""<!doctype html><html lang="ko"><head><meta charset="utf-8"><title>{escape(title)}</title>
<style>{CSS}</style></head><body>
<section class="front"><h1>{escape(title)}</h1><p class="en">{escape(en)}</p>
<p class="au">{author}</p><p class="af">{affil}</p>
<p class="abs">Abstract - {escape(abstract)}</p><p class="kw"><b>Keywords:</b> {escape(keywords)}</p></section>
<main>{html_body}</main></body></html>"""
    HTML.write_text(doc, encoding="utf-8")
    return len(abstract)


def crop_workbench():
    from PIL import ImageDraw, ImageFont
    src = ROOT.parents[2] / "q-agent-map-evidence.png"
    out = ROOT / "figures" / "fig5_workbench_maps.png"
    maps = Image.open(src).convert("RGB").crop((48, 452, 1862, 852))
    strip = 64
    canvas = Image.new("RGB", (maps.width, maps.height + strip), "white")
    canvas.paste(maps, (0, strip))
    draw = ImageDraw.Draw(canvas)
    font = ImageFont.truetype(r"C:\Windows\Fonts\malgunbd.ttf", 40)
    for cx, label in ((230, "(a) Overlay"), (680, "(b) CD"), (1130, "(c) THK"), (1580, "(d) EDS Bin")):
        w = draw.textlength(label, font=font)
        draw.text((cx - w / 2, 8), label, fill="#1a1a1a", font=font)
    canvas.save(out)


def to_pdf():
    tmp = ROOT / "_raw.pdf"
    subprocess.run([EDGE, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                    f"--print-to-pdf={tmp}", HTML.resolve().as_uri()], check=True, timeout=180,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    doc = fitz.open(tmp)
    n = len(doc)
    for i, page in enumerate(doc):
        w = page.rect.width
        page.insert_text((15 * 72 / 25.4, 10.3 * 72 / 25.4), HEADER, fontsize=8.6, fontname="mgb",
                         fontfile=r"C:\Windows\Fonts\malgunbd.ttf", color=(0.1, 0.23, 0.36))
        label = str(i + 1)
        tw = fitz.get_text_length(label, fontname="helv", fontsize=9)
        page.insert_text(((w - tw) / 2, page.rect.height - 7.5 * 72 / 25.4), label, fontsize=9, fontname="helv")
        page.draw_line((15 * 72 / 25.4, 12.6 * 72 / 25.4), (w - 15 * 72 / 25.4, 12.6 * 72 / 25.4),
                       color=(0.1, 0.23, 0.36), width=0.6)
    doc.set_metadata({"title": SRC.read_text(encoding="utf-8").splitlines()[0][2:].strip(), "author": "최호길", "subject": "연구설계서"})
    target = PDF
    try:
        doc.save(target, deflate=True, garbage=3)
    except Exception:  # target is open in a viewer: keep the old file, write a sibling
        target = PDF.with_name(PDF.stem + " (갱신).pdf")
        doc.save(target, deflate=True, garbage=3)
        print("PDF locked, wrote", target.name)
    doc.close()
    tmp.unlink()
    return n


if __name__ == "__main__":
    abs_len = build_html()
    pages = to_pdf()
    print(f"abstract chars={abs_len} pages={pages} -> {PDF.name}")
