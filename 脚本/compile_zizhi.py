# -*- coding: utf-8 -*-
"""资治通鉴全量编译：294卷按时代分7册，含封面+目录+钤印+句读。"""
import re, os, sys, subprocess

SRC = r"C:\git\daizhigev20\史藏\编年\资治通鉴.txt"
OUTDIR = r"C:\Users\Administrator\Desktop\LaTex\资治通鉴\资治通鉴"

CN_NUM = {"一":1,"二":2,"三":3,"四":4,"五":5,"六":6,"七":7,"八":8,"九":9,"十":10}

def cn2int(s):
    units = {"十": 10, "百": 100, "千": 1000}
    s = s.replace("零", "").replace("〇", "")
    result, pending = 0, 0
    for ch in s:
        if ch in units:
            base = units[ch]
            if pending:
                result += pending * base
                pending = 0
            else:
                result += base
        elif ch in CN_NUM:
            pending = CN_NUM[ch]
        else:
            return None
    return result + pending

def cn_num(n):
    digits = "零一二三四五六七八九"
    if n == 0: return "零"
    if n < 10: return digits[n]
    if n < 20: return "十" + (digits[n % 10] if n % 10 else "")
    if n < 100:
        tens, ones = n // 10, n % 10
        return digits[tens] + "十" + (digits[ones] if ones else "")
    hundreds, rest = n // 100, n % 100
    result = digits[hundreds] + "百"
    if rest == 0: return result
    if rest < 10: return result + "零" + digits[rest]
    if rest < 20: return result + "一十" + (digits[rest % 10] if rest % 10 else "")
    tens, ones = rest // 10, rest % 10
    return result + digits[tens] + "十" + (digits[ones] if ones else "")

def parse_volumes(text, vol_range):
    lines = text.split("\n")
    vols = {}
    cur_no, cur = None, []
    for ln in lines:
        m = re.match(r"^●卷第([一二三四五六七八九十百千零〇]+)", ln.strip())
        if m:
            n = cn2int(m.group(1))
            if cur_no is not None:
                vols[cur_no] = cur
            cur_no, cur = n, []
            continue
        if cur_no is None: continue
        body = ln.strip()
        if body: cur.append(body)
    if cur_no is not None:
        vols[cur_no] = cur
    return {n: v for n, v in vols.items() if n in vol_range}

def extract_era_name(paras):
    """从首段【周纪一】提取纪名。"""
    if not paras: return ""
    m = re.match(r"^【(.+?)】", paras[0])
    return m.group(1) if m else ""

def to_judu(s):
    for ch in "\u201c\u201d\u2018\u2019": s = s.replace(ch, "")
    s = s.replace("《", "").replace("》", "")
    s = s.replace("（", "").replace("）", "")
    s = s.replace("(", "").replace(")", "")
    s = s.replace("…", "")
    s = s.replace("；", "、")
    s = s.replace("：", "。")
    s = s.replace("！", "。")
    s = s.replace("？", "。")
    s = s.replace("，", "、")
    return s

def tex_escape(s):
    s = s.replace("\\", r"\textbackslash{}")
    for ch, rep in (("#", r"\#{}"), ("%", r"\%{}"), ("&", r"\&{}"), ("_", r"\_{}"),
                    ("{", r"\{}"), ("}", r"\}"), ("$", r"\$"),
                    ("~", r"\textasciitilde{}"), ("^", r"\textasciicircum{}")):
        s = s.replace(ch, rep)
    return s

# OCR损坏字符修复表
OCR_FIXES = {
    "A081": "槁", "A110": "玁", "A134": "香", "A148": "穆",
    "A191": "穵", "A212": "灅", "B111": "邺", "B120": "罗",
    "B133": "髯", "B134": "毚", "C061": "啖", "C090": "蟠",
    "C102": "圉", "C111": "虎", "C170": "拷", "C171": "汾",
    "B163": "朓",
}

def fix_ocr(text):
    """修复OCR损坏字符（A/B/C+3位数字 → 正确汉字）"""
    # A170 上下文相关
    text = re.sub(r'太子长子A170', '太子长子臧', text)
    text = re.sub(r'太子为\[A170\]', '太子为[臧]', text)
    text = re.sub(r'\[A170\]疾笃', '[臧]疾笃', text)
    text = re.sub(r'三子A170', '三子臧', text)
    text = re.sub(r'及A170母', '及臧母', text)
    text = re.sub(r'皇孙A170', '皇孙臧', text)
    text = re.sub(r'遹子A170', '遹子臧', text)
    text = re.sub(r'封\[A170\]弟', '封[臧]弟', text)
    text = re.sub(r'封A170弟', '封臧弟', text)
    text = re.sub(r'江A170', '江澄', text)
    text = re.sub(r'A170，统之子', '澄，统之子', text)
    text = re.sub(r'免吏部尚书江A170', '免吏部尚书江澄', text)
    text = re.sub(r'仆射江A170', '仆射江澄', text)
    text = re.sub(r'江A170启', '江澄启', text)
    text = re.sub(r'降服期，A170曰', '降服期，澄曰', text)
    # 直接替换
    for old, new in OCR_FIXES.items():
        text = text.replace(old, new)
    return text

BOOKS = [
    {"name": "周秦纪",     "lo": 1,   "hi": 8},
    {"name": "汉纪",       "lo": 9,   "hi": 68},
    {"name": "魏晋纪",     "lo": 69,  "hi": 118},
    {"name": "宋齐梁陈纪", "lo": 119, "hi": 176},
    {"name": "隋唐纪",     "lo": 177, "hi": 220},
    {"name": "唐纪下",     "lo": 221, "hi": 265},
    {"name": "五代纪",     "lo": 266, "hi": 294},
]

HEADER_TEMPLATE = r"""\documentclass{zhvt-classic}

\usepackage{xcolor}
\usepackage{tikz}
\usepackage{graphicx}
\definecolor{sealbrown}{HTML}{874434}
\ExplSyntaxOn
\color_set:nnn { sealbrown } { HTML } { 874434 }
\ExplSyntaxOff

\zhvtset{
  grid color       = sealbrown,
  main font        = GenRyuMin2TW-SB,
  main font path   = C:/Users/Administrator/texmf/fonts/opentype/public/GenRyuMin2TW/,
  jiazhu font      = GenRyuMin2TW-M,
  jiazhu font path = C:/Users/Administrator/texmf/fonts/opentype/public/GenRyuMin2TW/,
  shukou page number chars = 5,
  shukou title chars = 4,
}

\title{资治通鉴}[__DISPLAY__][2.2]\author{宋·司馬光　撰}
\maker{闲叟漫記·重製}

\ExplSyntaxOn
\AtBeginDocument{
  \dim_set:Nn \l__zhvt_shukou_chapter_title_start_dim
    { \l__zhvt_shukou_title_height_dim + \l__zhvt_font_size_dim * 2 }
  \dim_set:Nn \l__zhvt_shukou_page_number_start_dim
    { \l__zhvt_shukou_chapter_title_start_dim + \l__zhvt_shukou_chapter_title_height_dim }
}
\ExplSyntaxOff

\begin{document}
\xeCJKDeclareCharClass{CJK}{"25A1}
\xeCJKDeclareCharClass{CJK}{"25A0}
\xeCJKDeclareCharClass{CJK}{"25CB}
\xeCJKDeclareCharClass{CJK}{"25CE}
\xeCJKDeclareCharClass{CJK}{"2500}
\xeCJKDeclareCharClass{CJK}{"2506}
\xeCJKDeclareCharClass{CJK}{"3013}
\xeCJKDeclareCharClass{CJK}{"3016,"3017}
\xeCJKDeclareCharClass{CJK}{"3005}
\xeCJKDeclareCharClass{CJK}{"2237}

\ExplSyntaxOn
\cs_set_protected:Npn \__zhvt_set_shukou_content: {
  \setstaticcontents * { title } {
    \vbox_to_ht:nn { \l__zhvt_baseline_skip_dim } {
      \vskip 14.2pt
      \hbox_to_wd:nn { \l__zhvt_shukou_title_height_dim } {
        \hfil
        \rotatebox [ origin = c ] { 90 } { \includegraphics [ width = 7mm , height = 33.8mm ] { yshs.png } }
        \hfil
      }
    }
  }
  \setdynamiccontents * { chapter }
  { \color{sealbrown} \vbox { \vskip 8.2pt \hbox to \l__zhvt_shukou_chapter_title_height_dim
    { \hfil \fontsize{18pt}{18pt}\selectfont \l__zhvt_title_str \quad \l__zhvt_chapter_title_tl \hfil } } }
  \setdynamiccontents * { page~number } { \color{sealbrown}\vbox{\vskip 9.2pt\hbox to \l__zhvt_shukou_chapter_title_height_dim{\hfil\fontsize{16pt}{16pt}\selectfont \zhnum { page }\hfil}} }
}
\__zhvt_set_shukou_content:
\ExplSyntaxOff

% ===== 目录 =====
\gridall
__TOC__

% ===== 封面 =====
\clearpage
\ExplSyntaxOn
\tl_set:Nn \l__zhvt_chapter_title_tl { __FIRST_VOL__ }
\tl_set:Nn \l__zhvt_title_display_tl { __FIRST_VOL__ }
\ExplSyntaxOff
\maketitle
"""

def main():
    text = open(SRC, encoding="utf-8").read()
    text = fix_ocr(text)
    all_vols = parse_volumes(text, range(1, 295))
    print("解析到卷: %d / 294" % len(all_vols))
    missing = [n for n in range(1, 295) if n not in all_vols]
    if missing:
        print("缺失卷:", missing[:20])
        sys.exit(1)

    for book in BOOKS:
        lo, hi = book["lo"], book["hi"]
        name = book["name"]
        vols = {n: all_vols[n] for n in range(lo, hi + 1)}
        n_vols = hi - lo + 1
        total_chars = sum(len(re.findall(r"[\u4e00-\u9fff]", p)) for paras in vols.values() for p in paras)
        print("\n=== 册[%s] 卷%d-%d (%d卷, %d汉字) ===" % (name, lo, hi, n_vols, total_chars))

        display = "资治通鉴·%s　卷%s至卷%s" % (name, cn_num(lo), cn_num(hi))

        # 生成目录条目
        toc_lines = []
        toc_lines.append("\\par\\hspace{3.5em}%s　凡%s卷" % (name, cn_num(n_vols)))
        for n in range(lo, hi + 1):
            era = extract_era_name(vols[n])
            toc_lines.append("\\par\\hspace{3.5em}卷第%s　%s" % (cn_num(n), era))
        toc_lines.append("\\par\\hspace{3.5em}凡%s卷　卷%s至卷%s" % (cn_num(n_vols), cn_num(lo), cn_num(hi)))
        toc_str = "\n".join(toc_lines)

        first_vol = "卷第%s" % cn_num(lo)

        header = (HEADER_TEMPLATE
                  .replace("__DISPLAY__", display)
                  .replace("__TOC__", toc_str)
                  .replace("__FIRST_VOL__", first_vol))

        parts = [header]
        for n in range(lo, hi + 1):
            paras = vols[n]
            title_str = "卷第%s" % cn_num(n)
            parts.append("\\chapter{%s}" % title_str)
            for p in paras:
                p = to_judu(p)
                p = tex_escape(p)
                parts.append("\\hspace*{2em}%s\\\\" % p)
            parts.append("\\par")
        parts.append("\\end{document}")

        tex_name = "资治通鉴_%s.tex" % name
        tex_path = os.path.join(OUTDIR, tex_name)
        with open(tex_path, "w", encoding="utf-8") as f:
            f.write("\n".join(parts))
        print("  tex: %s (%d字节)" % (tex_name, os.path.getsize(tex_path)))

        ok = True
        for i in range(2):
            subprocess.run(["xelatex", "-interaction=nonstopmode", "-halt-on-error",
                            "-jobname=" + name + "_v2", tex_path], capture_output=True)
            log_path = os.path.join(OUTDIR, "%s_v2.log" % name)
            log = open(log_path, encoding="utf-8", errors="ignore").read()
            errs = len(re.findall(r"^! ", log, re.M))
            print("  第%d遍: 错误=%d" % (i+1, errs))
            if errs:
                m = re.search(r"^! .*$", log, re.M)
                print("  首错:", m.group(0) if m else "?")
                ok = False
                break
        if ok:
            pdf_path = os.path.join(OUTDIR, "%s_v2.pdf" % name)
            size = os.path.getsize(pdf_path)
            print("  ✓ 编译成功: %s (%d字节)" % (name + ".pdf", size))

    print("\n=== 全量编译完成 ===")

if __name__ == "__main__":
    main()
