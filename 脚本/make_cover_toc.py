# -*- coding: utf-8 -*-
"""资治通鉴：封面 + 全书总目录（294卷）。"""
import re, os, sys, subprocess

SRC = r"C:\git\daizhigev20\史藏\编年\资治通鉴.txt"
OUTDIR = r"C:\Users\Administrator\Desktop\LaTex\资治通鉴\资治通鉴"
TEX = os.path.join(OUTDIR, "资治通鉴_封面总目录.tex")
PDF = os.path.join(OUTDIR, "资治通鉴_封面总目录.pdf")

CN_NUM = {"一":1,"二":2,"三":3,"四":4,"五":5,"六":6,"七":7,"八":8,"九":9,"十":10}

def cn2int(s):
    units = {"十": 10, "百": 100, "千": 1000}
    s = s.replace("零", "").replace("〇", "")
    result, pending = 0, 0
    for ch in s:
        if ch in units:
            base = units[ch]
            if pending: result += pending * base; pending = 0
            else: result += base
        elif ch in CN_NUM: pending = CN_NUM[ch]
        else: return None
    return result + pending

def cn_num(n):
    digits = "零一二三四五六七八九"
    if n == 0: return "零"
    if n < 10: return digits[n]
    if n < 20: return "十" + (digits[n % 10] if n % 10 else "")
    if n < 100:
        t, o = n // 10, n % 10
        return digits[t] + "十" + (digits[o] if o else "")
    h, r = n // 100, n % 100
    result = digits[h] + "百"
    if r == 0: return result
    if r < 10: return result + "零" + digits[r]
    if r < 20: return result + "一十" + (digits[r % 10] if r % 10 else "")
    t, o = r // 10, r % 10
    return result + digits[t] + "十" + (digits[o] if o else "")

def parse_volumes(text):
    lines = text.split("\n")
    vols = {}
    cur_no, cur = None, []
    for ln in lines:
        m = re.match(r"^●卷第([一二三四五六七八九十百千零〇]+)", ln.strip())
        if m:
            n = cn2int(m.group(1))
            if cur_no is not None: vols[cur_no] = cur
            cur_no, cur = n, []
            continue
        if cur_no is None: continue
        body = ln.strip()
        if body: cur.append(body)
    if cur_no is not None: vols[cur_no] = cur
    return vols

def extract_era(paras):
    if not paras: return ""
    m = re.match(r"^【(.+?)】", paras[0])
    return m.group(1) if m else ""

def main():
    text = open(SRC, encoding="utf-8").read()
    # OCR修复
    text = text.replace("A081","槁").replace("A110","玁").replace("A134","香").replace("A148","穆")
    text = text.replace("A191","穵").replace("A212","灅").replace("B111","邺").replace("B120","罗")
    text = text.replace("B133","髯").replace("B134","毚").replace("C061","啖").replace("C090","蟠")
    text = text.replace("C102","圉").replace("C111","虎").replace("C170","拷").replace("C171","汾")
    import re as _re
    text = _re.sub(r'太子长子A170','太子长子臧',text)
    text = _re.sub(r'江A170','江澄',text)
    all_vols = parse_volumes(text)
    print("解析到卷: %d / 294" % len(all_vols))

    BOOKS = [
        ("周秦纪",     1,   8),
        ("汉纪",       9,   68),
        ("魏晋纪",     69,  118),
        ("宋齐梁陈纪", 119, 176),
        ("隋唐纪",     177, 220),
        ("唐纪下",     221, 265),
        ("五代纪",     266, 294),
    ]

    # 生成总目录条目
    toc_lines = []
    for name, lo, hi in BOOKS:
        toc_lines.append("\\par\\hspace{3.5em}%s　凡%s卷" % (name, cn_num(hi - lo + 1)))
        for n in range(lo, hi + 1):
            era = extract_era(all_vols.get(n, []))
            toc_lines.append("\\par\\hspace{3.5em}卷第%s　%s" % (cn_num(n), era))
    toc_lines.append("\\par\\hspace{3.5em}凡294卷　卷一至卷二百九十四")
    toc_str = "\n".join(toc_lines)

    header = r"""\documentclass{zhvt-classic}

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

\title{资治通鉴}[资治通鉴　总目录][2.2]\author{宋·司馬光　撰}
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

% ===== 封面 =====
\ExplSyntaxOn
\tl_set:Nn \l__zhvt_chapter_title_tl { 资治通鉴 }
\tl_set:Nn \l__zhvt_title_display_tl { 资治通鉴 }
\ExplSyntaxOff
\maketitle

% ===== 总目录 =====
\clearpage
\gridall
""" + toc_str + r"""

\end{document}
"""

    with open(TEX, "w", encoding="utf-8") as f:
        f.write(header)
    print("tex 已生成:", TEX, os.path.getsize(TEX), "字节")

    for i in range(2):
        subprocess.run(["xelatex", "-interaction=nonstopmode", "-halt-on-error",
                        "-jobname=资治通鉴_封面总目录", TEX], capture_output=True)
        log = open(os.path.join(OUTDIR, "资治通鉴_封面总目录.log"),
                   encoding="utf-8", errors="ignore").read()
        errs = len(re.findall(r"^! ", log, re.M))
        print("第%d遍: 错误=%d" % (i+1, errs))
        if errs:
            m = re.search(r"^! .*$", log, re.M)
            print("  首错:", m.group(0) if m else "?")
            sys.exit(1)

    print("编译成功:", PDF, os.path.getsize(PDF), "字节")

if __name__ == "__main__":
    main()
