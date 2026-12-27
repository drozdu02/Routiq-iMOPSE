# -*- coding: utf-8 -*-
"""Generator notatek: NSGA-II dla grafu tras rowerowych (iMOPSE, MOSP). Wersja 2."""
import sys
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm, mm
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_CENTER
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer, Table,
                                TableStyle, PageBreak, Flowable, KeepTogether, Preformatted, CondPageBreak)

OUT = sys.argv[1]

SUP = "/System/Library/Fonts/Supplemental/"
pdfmetrics.registerFont(TTFont("Body", SUP + "Arial.ttf"))
pdfmetrics.registerFont(TTFont("Body-Bold", SUP + "Arial Bold.ttf"))
pdfmetrics.registerFont(TTFont("Body-Italic", SUP + "Arial Italic.ttf"))
pdfmetrics.registerFont(TTFont("Body-BoldItalic", SUP + "Arial Bold Italic.ttf"))
pdfmetrics.registerFont(TTFont("Mono", "/System/Library/Fonts/Menlo.ttc", subfontIndex=0))
pdfmetrics.registerFont(TTFont("Mono-Bold", "/System/Library/Fonts/Menlo.ttc", subfontIndex=1))
from reportlab.pdfbase.pdfmetrics import registerFontFamily
pdfmetrics.registerFont(TTFont("Uni", SUP + "Arial Unicode.ttf"))
registerFontFamily("Body", normal="Body", bold="Body-Bold", italic="Body-Italic", boldItalic="Body-BoldItalic")
registerFontFamily("Mono", normal="Mono", bold="Mono-Bold", italic="Mono", boldItalic="Mono-Bold")

# ---------- paleta ----------
INK = colors.HexColor("#1d2433")
MUTED = colors.HexColor("#5b6475")
ACCENT = colors.HexColor("#1f5fa8")
ACCENT_LT = colors.HexColor("#e8f0fa")
WARN = colors.HexColor("#b4541a")
WARN_LT = colors.HexColor("#fbefe6")
OK = colors.HexColor("#2c7a4b")
OK_LT = colors.HexColor("#e7f4ec")
GRID = colors.HexColor("#c9d1dc")
CODE_BG = colors.HexColor("#f4f6f9")
C_LEN = colors.HexColor("#1f5fa8")
C_PM = colors.HexColor("#7a4fb5")
C_DNG = colors.HexColor("#c0392b")
C_VIA = colors.HexColor("#2c7a4b")

# ---------- style ----------
base = ParagraphStyle("base", fontName="Body", fontSize=9.8, leading=14, textColor=INK, spaceAfter=5)
small = ParagraphStyle("small", parent=base, fontSize=8.6, leading=11.5, textColor=MUTED)
cell = ParagraphStyle("cell", parent=base, fontSize=8.6, leading=11.4, spaceAfter=0)
cellb = ParagraphStyle("cellb", parent=cell, fontName="Body-Bold")
cellh = ParagraphStyle("cellh", parent=cell, fontName="Body-Bold", textColor=colors.white)
h_part = ParagraphStyle("hpart", parent=base, fontName="Body-Bold", fontSize=9, leading=12,
                        textColor=ACCENT, spaceBefore=4, spaceAfter=2)
h1 = ParagraphStyle("h1", parent=base, fontName="Body-Bold", fontSize=16, leading=20, spaceBefore=6, spaceAfter=8)
h2 = ParagraphStyle("h2", parent=base, fontName="Body-Bold", fontSize=12, leading=16, spaceBefore=10,
                    spaceAfter=5, textColor=ACCENT)
h3 = ParagraphStyle("h3", parent=base, fontName="Body-Bold", fontSize=10.2, leading=14, spaceBefore=6, spaceAfter=3)
title = ParagraphStyle("title", parent=base, fontName="Body-Bold", fontSize=22, leading=27, spaceAfter=6)
subtitle = ParagraphStyle("subtitle", parent=base, fontSize=11.5, leading=16, textColor=MUTED, spaceAfter=10)
bullet = ParagraphStyle("bullet", parent=base, leftIndent=14, bulletIndent=3, spaceAfter=3)
numbered = ParagraphStyle("num", parent=base, leftIndent=18, bulletIndent=0, spaceAfter=3)
code = ParagraphStyle("code", fontName="Mono", fontSize=7.6, leading=10.2, textColor=INK)
caption = ParagraphStyle("cap", parent=small, alignment=TA_LEFT, spaceBefore=3, spaceAfter=8, fontName="Body-Italic")

W = A4[0] - 4 * cm  # szerokość ramki


import re as _re
def fx(t):
    t = _re.sub(r"(\d) (\d{3})", "\\1\u00a0\\2", t)
    return t.replace("∪", '<font face="Uni">∪</font>')


def P(t, s=base):
    return Paragraph(fx(t), s)


def B(t):
    return Paragraph(fx(t), bullet, bulletText="•")


def N(i, t):
    return Paragraph(fx(t), numbered, bulletText=f"{i}.")


def tt(t, size=8.6):
    return f'<font face="Mono" size="{size}">{t}</font>'


def codeblock(text, width=W):
    pre = Preformatted(text, code)
    t = Table([[pre]], colWidths=[width])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), CODE_BG),
        ("BOX", (0, 0), (-1, -1), 0.5, GRID),
        ("LEFTPADDING", (0, 0), (-1, -1), 8), ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))
    return t


def callout(head, body_flow, kind="info"):
    bg, fg = {"info": (ACCENT_LT, ACCENT), "warn": (WARN_LT, WARN), "ok": (OK_LT, OK)}[kind]
    hs = ParagraphStyle("ch", parent=base, fontName="Body-Bold", textColor=fg, spaceAfter=3)
    content = [Paragraph(fx(head), hs)] + (body_flow if isinstance(body_flow, list) else [P(body_flow)])
    t = Table([[content]], colWidths=[W])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), bg),
        ("LINEBEFORE", (0, 0), (0, -1), 3, fg),
        ("LEFTPADDING", (0, 0), (-1, -1), 10), ("RIGHTPADDING", (0, 0), (-1, -1), 10),
        ("TOPPADDING", (0, 0), (-1, -1), 7), ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    return KeepTogether([Spacer(1, 3), t, Spacer(1, 6)])


def table(rows, widths, header=True, first_bold=False):
    data = []
    for r_i, r in enumerate(rows):
        row = []
        for c_i, c in enumerate(r):
            if isinstance(c, str):
                st = cellh if (header and r_i == 0) else (cellb if (first_bold and c_i == 0) else cell)
                row.append(Paragraph(fx(c), st))
            else:
                row.append(c)
        data.append(row)
    t = Table(data, colWidths=widths, repeatRows=1 if header else 0)
    st = [
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LINEBELOW", (0, 0), (-1, -1), 0.4, GRID),
        ("LEFTPADDING", (0, 0), (-1, -1), 5), ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]
    if header:
        st += [("BACKGROUND", (0, 0), (-1, 0), ACCENT)]
        for i in range(1, len(rows)):
            if i % 2 == 0:
                st.append(("BACKGROUND", (0, i), (-1, i), colors.HexColor("#f7f9fc")))
    t.setStyle(TableStyle(st))
    return t


# ---------- rysunki ----------
def _wrap(text, font, size, maxw):
    words, lines, cur = text.split(" "), [], ""
    for w in words:
        cand = (cur + " " + w).strip()
        if stringWidth(cand, font, size) <= maxw or not cur:
            cur = cand
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def _arrow(c, x1, y1, x2, y2, col=MUTED, w=1.1):
    import math
    c.setStrokeColor(col)
    c.setFillColor(col)
    c.setLineWidth(w)
    c.line(x1, y1, x2, y2)
    a = math.atan2(y2 - y1, x2 - x1)
    L = 5
    p = c.beginPath()
    p.moveTo(x2, y2)
    p.lineTo(x2 - L * math.cos(a - 0.4), y2 - L * math.sin(a - 0.4))
    p.lineTo(x2 - L * math.cos(a + 0.4), y2 - L * math.sin(a + 0.4))
    p.close()
    c.drawPath(p, fill=1, stroke=0)


def _box(c, x, y, w, h, head, lines, col):
    c.setFillColor(colors.white)
    c.setStrokeColor(col)
    c.setLineWidth(1)
    c.roundRect(x, y, w, h, 4, fill=1, stroke=1)
    c.setFillColor(col)
    c.roundRect(x, y + h - 15, w, 15, 4, fill=1, stroke=0)
    c.rect(x, y + h - 15, w, 6, fill=1, stroke=0)
    c.setFillColor(colors.white)
    fs = 8
    while stringWidth(head, "Body-Bold", fs) > w - 6 and fs > 6:
        fs -= 0.5
    c.setFont("Body-Bold", fs)
    c.drawCentredString(x + w / 2, y + h - 11, head)
    c.setFillColor(INK)
    yy = y + h - 26
    for ln in lines:
        for sub in _wrap(ln, "Body", 7.3, w - 8):
            c.setFont("Body", 7.3)
            c.drawCentredString(x + w / 2, yy, sub)
            yy -= 9


class Chain(Flowable):
    """Bloki połączone strzałkami, układ 'wężyk' (wiersz 2 od prawej do lewej)."""

    def __init__(self, boxes, cols, box_h=62, gap=18, row_gap=22, loop_label=None):
        super().__init__()
        self.boxes, self.cols, self.box_h, self.gap, self.row_gap = boxes, cols, box_h, gap, row_gap
        self.loop_label = loop_label
        self.rows = (len(boxes) + cols - 1) // cols
        self.width = W
        self.height = self.rows * box_h + (self.rows - 1) * row_gap + (18 if loop_label else 4)

    def wrap(self, aw, ah):
        return self.width, self.height

    def _pos(self, i):
        r, k = divmod(i, self.cols)
        bw = (self.width - (self.cols - 1) * self.gap) / self.cols
        if r % 2 == 1:
            k = self.cols - 1 - k
        x = k * (bw + self.gap)
        y = self.height - (r + 1) * self.box_h - r * self.row_gap - (0 if not self.loop_label else 0)
        return x, y, bw

    def draw(self):
        c = self.canv
        n = len(self.boxes)
        for i, (head, lines, col) in enumerate(self.boxes):
            x, y, bw = self._pos(i)
            _box(c, x, y, bw, self.box_h, head, lines, col)
            if i + 1 < n:
                x2, y2, _ = self._pos(i + 1)
                if abs(y2 - y) < 1:
                    if x2 > x:
                        _arrow(c, x + bw, y + self.box_h / 2, x2, y2 + self.box_h / 2)
                    else:
                        _arrow(c, x, y + self.box_h / 2, x2 + bw, y2 + self.box_h / 2)
                else:
                    _arrow(c, x + bw / 2, y, x2 + bw / 2, y2 + self.box_h)
        if self.loop_label:
            # strzałka powrotna od ostatniego do pierwszego bloku (pod spodem / z boku)
            x0, y0, bw = self._pos(0)
            xl, yl, _ = self._pos(n - 1)
            c.setStrokeColor(ACCENT)
            c.setDash(3, 2)
            c.setLineWidth(1)
            if self.rows == 2 and xl < 1:
                # ostatni w lewym dolnym rogu, pierwszy w lewym górnym → strzałka po lewej
                c.line(xl + 10, yl, xl + 10, yl - 10)
                c.line(xl + 10, yl - 10, -8, yl - 10)
                c.line(-8, yl - 10, -8, y0 + self.box_h / 2)
                c.setDash()
                _arrow(c, -8, y0 + self.box_h / 2, x0, y0 + self.box_h / 2, col=ACCENT)
                c.setFillColor(ACCENT)
                c.setFont("Body-Bold", 7.5)
                c.drawString(xl + 16, yl - 13, self.loop_label)
            else:
                c.line(xl + bw / 2, yl, xl + bw / 2, yl - 10)
                c.line(xl + bw / 2, yl - 10, x0 + bw / 2, yl - 10)
                c.setDash()
                _arrow(c, x0 + bw / 2, yl - 10, x0 + bw / 2, y0, col=ACCENT)
                c.setFillColor(ACCENT)
                c.setFont("Body-Bold", 7.5)
                c.drawCentredString((x0 + xl + bw) / 2, yl - 19, self.loop_label)
            c.setDash()


class ParetoSketch(Flowable):
    """Poglądowy wykres: dominacja i front Pareto w 2 wymiarach."""

    def __init__(self, h=150):
        super().__init__()
        self.width, self.height = W, h

    def wrap(self, aw, ah):
        return self.width, self.height

    def draw(self):
        c = self.canv
        ox, oy = 46, 26
        pw, ph = W * 0.55, self.height - 40
        c.setStrokeColor(INK)
        c.setLineWidth(0.8)
        _arrow(c, ox, oy, ox + pw, oy, col=INK, w=0.8)
        _arrow(c, ox, oy, ox, oy + ph, col=INK, w=0.8)
        c.setFont("Body", 7.8)
        c.setFillColor(INK)
        c.drawCentredString(ox + pw / 2, oy - 16, "długość trasy [m]  →  mniej = lepiej")
        c.saveState()
        c.translate(ox - 30, oy + ph / 2)
        c.rotate(90)
        c.drawCentredString(0, 0, "dawka PM2.5 [µg]  →  mniej = lepiej")
        c.restoreState()

        def pt(u, v):
            return ox + 10 + u * (pw - 20), oy + 8 + v * (ph - 16)

        front = [(0.04, 0.92), (0.12, 0.62), (0.22, 0.45), (0.38, 0.30), (0.58, 0.18), (0.86, 0.08)]
        dom = [(0.30, 0.80), (0.50, 0.55), (0.70, 0.62), (0.62, 0.38), (0.85, 0.45), (0.45, 0.88), (0.92, 0.80)]
        # obszar zdominowany przez punkt C
        cx, cy = pt(*front[2])
        c.setFillColor(colors.HexColor("#eef2f7"))
        c.rect(cx, cy, ox + pw - 4 - cx, oy + ph - 4 - cy, fill=1, stroke=0)
        c.setFillColor(MUTED)
        c.setFont("Body-Italic", 7)
        c.drawString(cx + 40, oy + ph - 16, "obszar zdominowany przez trasę C")
        # linia frontu
        c.setStrokeColor(ACCENT)
        c.setLineWidth(1.2)
        c.setDash(3, 2)
        p = c.beginPath()
        x, y = pt(*front[0])
        p.moveTo(x, y)
        for f in front[1:]:
            p.lineTo(*pt(*f))
        c.drawPath(p, stroke=1, fill=0)
        c.setDash()
        for u, v in dom:
            x, y = pt(u, v)
            c.setFillColor(colors.HexColor("#b8c0cc"))
            c.circle(x, y, 3.2, fill=1, stroke=0)
        for i, (u, v) in enumerate(front):
            x, y = pt(u, v)
            c.setFillColor(ACCENT)
            c.circle(x, y, 3.8, fill=1, stroke=0)
        lab = {0: "A: najkrótsza", 2: "C", 5: "F: najczystsza"}
        c.setFont("Body-Bold", 7.4)
        c.setFillColor(ACCENT)
        for i, s in lab.items():
            x, y = pt(*front[i])
            c.drawString(x + 6, y + 3, s)
        # legenda
        lx = ox + pw + 26
        ly = oy + ph - 10
        c.setFillColor(ACCENT)
        c.circle(lx, ly, 3.8, fill=1, stroke=0)
        c.setFillColor(INK)
        c.setFont("Body", 8)
        c.drawString(lx + 9, ly - 3, "trasa niezdominowana (front Pareto)")
        c.setFillColor(colors.HexColor("#b8c0cc"))
        c.circle(lx, ly - 18, 3.2, fill=1, stroke=0)
        c.setFillColor(INK)
        c.drawString(lx + 9, ly - 21, "trasa zdominowana")
        txt = ("Żadna niebieska trasa nie jest lepsza od innej niebieskiej we wszystkich kryteriach naraz. "
               "Szara trasa ma zawsze jakąś niebieską, która jest nie gorsza w obu kryteriach i lepsza w co "
               "najmniej jednym. U nas wymiary są trzy (dochodzi danger_cost), więc front jest powierzchnią, "
               "a nie krzywą.")
        yy = ly - 44
        for ln in _wrap(txt, "Body", 7.8, W - lx - 4):
            c.drawString(lx - 4, yy, ln)
            yy -= 10.5


class GenotypeStrip(Flowable):
    def __init__(self):
        super().__init__()
        self.width, self.height = W, 128

    def wrap(self, aw, ah):
        return self.width, self.height

    def draw(self):
        c = self.canv
        names = ["g0 = w_len", "g1 = w_pm25", "g2 = w_danger", "g3 = via_x", "g4 = via_y", "g5 = use_via"]
        cols = [C_LEN, C_PM, C_DNG, C_VIA, C_VIA, C_VIA]
        vals = ["0.91", "0.12", "0.55", "0.33", "0.70", "0.18"]
        cw = W / 6
        y = self.height - 44
        for i in range(6):
            x = i * cw
            c.setFillColor(cols[i])
            c.rect(x + 1, y, cw - 2, 34, fill=1, stroke=0)
            c.setFillColor(colors.white)
            c.setFont("Body-Bold", 8)
            c.drawCentredString(x + cw / 2, y + 21, names[i])
            c.setFont("Mono", 9)
            c.drawCentredString(x + cw / 2, y + 7, vals[i])
        c.setFillColor(MUTED)
        c.setFont("Body", 7.6)
        c.drawString(0, self.height - 7, "Przykładowy osobnik (genotyp = 6 liczb rzeczywistych z przedziału [0, 1])")

        # klamry
        def brace(x1, x2, yb, label_lines, col):
            c.setStrokeColor(col)
            c.setLineWidth(1)
            c.line(x1 + 4, yb, x2 - 4, yb)
            c.line(x1 + 4, yb, x1 + 4, yb + 5)
            c.line(x2 - 4, yb, x2 - 4, yb + 5)
            c.line((x1 + x2) / 2, yb, (x1 + x2) / 2, yb - 5)
            c.setFillColor(INK)
            yy = yb - 16
            for k, ln in enumerate(label_lines):
                c.setFont("Body-Bold" if k == 0 else "Body", 7.8)
                c.drawCentredString((x1 + x2) / 2, yy, ln)
                yy -= 10

        brace(0, 3 * cw, y - 6, ["Wagi kryteriów → jak „ważyć” krawędzie w Dijkstrze",
                                 "w_k = g_k² + 0.000001;  koszt krawędzi = Σ w_k · c_k(e) / s_k",
                                 "tu: długość ważna, PM2.5 prawie ignorowane, danger średnio"], C_LEN)
        brace(3 * cw, 6 * cw, y - 6, ["Punkt pośredni (via) → którędy „przepchnąć” trasę",
                                      "jeśli g5 ≥ 0.5: najbliższy węzeł do (g3, g4) w prostokącie",
                                      "tu g5 = 0.18 < 0.5 → via wyłączone, geny g3–g4 nieaktywne"], C_VIA)


# ---------- strona ----------
def on_page(c, doc):
    c.saveState()
    c.setFont("Body", 7.8)
    c.setFillColor(MUTED)
    c.drawString(2 * cm, A4[1] - 1.25 * cm, "NSGA-II dla grafu tras rowerowych Wrocławia · iMOPSE · notatki v2")
    c.drawRightString(A4[0] - 2 * cm, A4[1] - 1.25 * cm, str(doc.page))
    c.setStrokeColor(GRID)
    c.setLineWidth(0.5)
    c.line(2 * cm, A4[1] - 1.4 * cm, A4[0] - 2 * cm, A4[1] - 1.4 * cm)
    c.restoreState()


doc = BaseDocTemplate(OUT, pagesize=A4, leftMargin=2 * cm, rightMargin=2 * cm, topMargin=1.9 * cm,
                      bottomMargin=1.7 * cm, title="NSGA-II dla grafu tras rowerowych — notatki v2",
                      author="routiq")
frame = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id="f")
doc.addPageTemplates([PageTemplate(id="p", frames=[frame], onPage=on_page)])

S = []
add = S.append

# =================== STRONA TYTUŁOWA ===================
add(P("PROJEKT ROUTIQ · GAŁĄŹ mosp · iMOPSE", h_part))
add(P("Wielokryterialne trasy rowerowe we Wrocławiu z NSGA-II", title))
add(P("Notatki ułożone od ogółu do szczegółu: najpierw teoria, potem budowa projektu, potem NSGA-II w kodzie, "
      "szczegóły (graf, kodowanie, Dijkstra, populacja początkowa) i na końcu uruchomienie krok po kroku.", subtitle))
add(P("Stan repozytorium na 15.12.2026, commit 0a53d7d (kod MOSP opisany przez autorów jako PLACEHOLDER).", small))
add(Spacer(1, 8))

toc = [
    ["Część", "Rozdziały", "Na jakie pytanie odpowiada"],
    ["I. Teoria", "1. Problem MOSP na naszym grafie<br/>2. NSGA-II a zwykły algorytm genetyczny",
     "Co optymalizujemy i dlaczego potrzebny jest algorytm wielokryterialny?"],
    ["II. Projekt", "3. Architektura iMOPSE<br/>4. Struktura repozytorium<br/>5. Dane: GraphML → .mosp",
     "Z czego składa się repo i jak przepływają dane?"],
    ["III. NSGA-II w kodzie", "6. Pliki związane z NSGA-II<br/>7. Pętla algorytmu i konfiguracja",
     "Gdzie w kodzie jest NSGA-II i co robi w każdej generacji?"],
    ["IV. Szczegóły", "8. Reprezentacja grafu<br/>9. Kodowanie osobnika<br/>10. Dijkstra i populacja początkowa"
                      "<br/>11. Ewaluacja, normalizacja i znaleziony błąd",
     "Jak trasa staje się osobnikiem i jak osobnik wraca do trasy?"],
    ["V. Praktyka", "12. Uruchomienie krok po kroku<br/>13. Wyniki testu i otwarte pytania",
     "Jak to odpalić dla naszego grafu i co z tego wychodzi?"],
]
add(table(toc, [3.0 * cm, 6.2 * cm, W - 9.2 * cm], first_bold=True))
add(Spacer(1, 10))
add(callout("W skrócie", [
    B("<b>Problem:</b> najlepsza trasa rowerowa z A do B przy trzech kryteriach naraz: <b>długość</b>, "
      "<b>dawka PM2.5</b> i <b>niebezpieczeństwo</b> (danger_cost). Wszystkie trzy minimalizujemy."),
    B("<b>Dane:</b> graf OSM Wrocławia: 66 637 węzłów, 161 785 skierowanych krawędzi, 31 punktów OD, 18 par tras."),
    B("<b>Metoda:</b> NSGA-II z biblioteki iMOPSE (C++17). Osobnik to 6 liczb, które dekoder zamienia "
      "na trasę ważoną Dijkstrą."),
    B("<b>Wynik:</b> nie jedna trasa, tylko zbiór tras kompromisowych (front Pareto) w pliku results.csv."),
    B("<b>Uwaga:</b> obecny kod ma błąd (brak normalizacji oceny), przez który front zapada się do 1 trasy. "
      "Poprawka: rozdział 11. Populacja startowa jest w pełni losowa, bez seedingu Dijkstrą: rozdział 10."),
]))

# =================== CZĘŚĆ I ===================
add(PageBreak())
add(P("CZĘŚĆ I · TEORIA", h_part))
add(P("1. Problem: najkrótsza ścieżka wielokryterialna (MOSP)", h1))
add(P("<b>MOSP</b> (Multi-Objective Shortest Path) to uogólnienie zwykłego problemu najkrótszej ścieżki. "
      "Mamy skierowany graf G = (V, E): wierzchołki to węzły OSM (skrzyżowania, punkty załamania drogi), krawędzie "
      "to odcinki, po których rowerzysta może przejechać w danym kierunku. W zwykłym problemie każda krawędź ma "
      "jedną wagę (np. długość) i szukamy jednej ścieżki o najmniejszej sumie wag. W MOSP każda krawędź ma "
      "<b>wektor</b> kosztów, a koszt trasy to suma tych wektorów po wszystkich jej krawędziach."))
add(P("1.1 Nasze trzy kryteria", h3))
add(table([
    ["Kryterium", "Kolumna w .mosp", "Jedn.", "Co znaczy", "Skąd się bierze"],
    ["Długość", tt("length_m"), "m", "Fizyczna długość odcinka. Proxy czasu i wysiłku.", "Atrybut OSM length."],
    ["Zanieczyszczenie", tt("pm25_dose_ug"), "µg",
     "Dawka pyłu PM2.5 wdychana przez rowerzystę na odcinku. Rośnie ze stężeniem i czasem przebywania na odcinku.",
     "Atrybut mosp_pm25_dose_ug w GraphML (dane o jakości powietrza)."],
    ["Niebezpieczeństwo", tt("danger_cost"), "bez&shy;wymiarowy",
     "Koszt dyskomfortu/ryzyka: im wyższy, tym gorszy odcinek (duży ruch aut, typ drogi, nawierzchnia, brak "
     "infrastruktury rowerowej).",
     "Atrybut mosp_discomfort_cost; wliczone są w nim m.in. safety_score, highway, surface, flow_q_veh_h."],
], [3.2 * cm, 2.75 * cm, 1.75 * cm, 4.7 * cm, W - 12.4 * cm]))
add(Spacer(1, 6))
add(callout("Bezpieczeństwo czy niebezpieczeństwo?", [
    P("iMOPSE zakłada, że <b>każdy cel jest minimalizowany</b>. Dlatego kryterium jest zapisane jako koszt "
      "(niebezpieczeństwo), a nie zysk (bezpieczeństwo): „najbezpieczniejsza trasa” = trasa o najmniejszej sumie "
      "danger_cost. Gdybyśmy chcieli użyć wprost wskaźnika bezpieczeństwa (więcej = lepiej), trzeba by go "
      "odwrócić przy konwersji danych (np. danger = max − safety). Ważne też, by koszt był <b>addytywny</b> "
      "(sumowalny po krawędziach) i nieujemny, bo tego wymaga Dijkstra."),
]))
add(P("1.2 Dominacja i front Pareto", h3))
add(P("Te trzy cele są ze sobą sprzeczne: najkrótsza trasa zwykle prowadzi głównymi ulicami (dużo spalin, "
      "duży ruch), a trasa najczystsza i najbezpieczniejsza nadkłada drogi. Nie istnieje więc jedna „najlepsza” "
      "trasa. Zamiast tego posługujemy się pojęciem dominacji:"))
add(callout("Definicja", [
    P("Trasa <b>A dominuje</b> trasę B, jeśli A jest nie gorsza od B w każdym kryterium i ściśle lepsza w co najmniej "
      "jednym. Trasa jest <b>niezdominowana</b> (Pareto-optymalna), jeśli żadna inna jej nie dominuje. Zbiór wszystkich "
      "tras niezdominowanych to <b>front Pareto</b>; to on jest wynikiem optymalizacji wielokryterialnej."),
]))
add(ParetoSketch())
add(P("Rysunek 1. Schemat poglądowy (dwa z trzech kryteriów, wartości nie są prawdziwe).", caption))
add(P("Na naszych danych (trasa Jagodno → pl. Grunwaldzki) widać to bardzo konkretnie: trasa najkrótsza ma "
      "7 291 m i 4,75 µg PM2.5, a trasa o najmniejszej dawce PM2.5 ma 7 577 m i 3,88 µg. Nadłożenie 286 m (+3,9%) "
      "obniża dawkę o 18% i danger_cost o 43%. Front Pareto pokazuje użytkownikowi wszystkie takie kompromisy, "
      "a wybór jednego z nich zostawia jemu."))
add(P("1.3 Dlaczego metaheurystyka, a nie algorytm dokładny?", h3))
add(B("<b>Suma ważona + Dijkstra</b> (np. 0,5·długość + 0,3·PM + 0,2·danger) wymaga z góry znanych wag i daje jedną "
      "trasę. Nawet gdy przejrzymy wiele zestawów wag, znajdziemy tylko trasy leżące na wypukłej otoczce frontu "
      "(tzw. supported solutions). Trasy w „wklęsłych” miejscach frontu są dla sumy ważonej niewidoczne."))
add(B("<b>Algorytmy dokładne</b> (etykietowanie Martinsa, NAMOA*) znajdują cały front, ale liczba tras "
      "niezdominowanych może rosnąć wykładniczo z rozmiarem grafu. Przy 66 tys. węzłów i 3 kryteriach to bywa "
      "bardzo kosztowne czasowo i pamięciowo."))
add(B("<b>NSGA-II</b> daje przybliżenie frontu w kontrolowanym czasie. Jakość przybliżenia mierzymy wskaźnikami "
      "(HV, IGD) i porównujemy z kotwicami lub z wynikiem dokładnym na mniejszym grafie."))

add(CondPageBreak(9 * cm))
add(P("2. NSGA-II a zwykły algorytm genetyczny", h1))
add(P("Zwykły algorytm genetyczny (GA) i NSGA-II mają ten sam szkielet: populacja osobników, selekcja rodziców, "
      "krzyżowanie, mutacja, ocena potomków, nowa populacja. Różnią się tym, <b>jak porównują osobniki</b>. "
      "W GA każdy osobnik ma jedną liczbę (fitness) i „lepszy” znaczy po prostu „ma mniejszy koszt”. Przy trzech "
      "celach nie da się tak porównać tras bez sztucznego sklejenia celów w jedną liczbę. NSGA-II "
      "(Deb i in., 2002) rozwiązuje to trzema mechanizmami:"))
add(N(1, "<b>Sortowanie niezdominowane (non-dominated sorting).</b> Populacja jest dzielona na fronty: F1 to "
         "osobniki, których nikt nie dominuje; F2 to te, które są niezdominowane po usunięciu F1, itd. Numer frontu "
         "(ranga) zastępuje fitness: ranga 0 jest najlepsza."))
add(N(2, "<b>Odległość zatłoczenia (crowding distance).</b> W obrębie jednego frontu preferowane są osobniki "
         "leżące w rzadko obsadzonych miejscach frontu. Dzięki temu populacja rozkłada się wzdłuż całego frontu, "
         "a nie skupia w jednym punkcie (np. przy samych krótkich trasach)."))
add(N(3, "<b>Elityzm.</b> Rodzice P i potomkowie Q (razem 2N osobników) konkurują wspólnie, a do następnej "
         "generacji przechodzi N najlepszych. Dobre rozwiązanie nie może zostać przypadkiem utracone."))
add(Spacer(1, 4))
add(table([
    ["Aspekt", "Klasyczny GA", "NSGA-II"],
    ["Liczba celów", "Jeden (albo kilka sklejonych w sumę ważoną).", "Wiele, traktowanych osobno."],
    ["Ocena osobnika", "Liczba: fitness.", "Wektor celów → ranga (numer frontu) + crowding distance."],
    ["Porównanie dwóch osobników", "Mniejszy fitness wygrywa.",
     "Niższa ranga wygrywa; przy równej randze większe crowding distance."],
    ["Selekcja", "Turniej/ruletka po fitness.", "Turniej po randze (w iMOPSE: CRankedTournament)."],
    ["Różnorodność", "Brak wbudowanego mechanizmu.", "Crowding distance rozpycha osobniki po froncie."],
    ["Elityzm", "Opcjonalny (np. przenoszenie najlepszego).", "Wbudowany: selekcja z P ∪ Q."],
    ["Wynik", "Jedno najlepsze rozwiązanie.", "Zbiór rozwiązań niezdominowanych (front Pareto)."],
    ["Operatory krzyżowania/mutacji", "Zależne od kodowania.",
     "Te same co w GA. NSGA-II nie zmienia operatorów, tylko sposób wyboru."],
    ["U nas", "Jedna trasa dla ustalonych wag.",
     "Kilkadziesiąt tras od najkrótszej po najczystszą/najbezpieczniejszą."],
], [3.6 * cm, 5.6 * cm, W - 9.2 * cm], first_bold=True))
add(Spacer(1, 6))
add(callout("Najważniejsze do zapamiętania", [
    P("NSGA-II to „GA z innym sędzią”. Kodowanie osobnika, krzyżowanie i mutacja to rzeczy problemowe (rozdział 9). "
      "Sortowanie niezdominowane, crowding distance i elityzm to rzeczy metodowe, wspólne dla wszystkich problemów "
      "w iMOPSE. Dzięki temu do NSGA-II nie trzeba było nic dopisywać, żeby obsłużył nasz graf."),
], kind="ok"))

# =================== CZĘŚĆ II ===================
add(PageBreak())
add(P("CZĘŚĆ II · BUDOWA PROJEKTU", h_part))
add(P("3. Architektura iMOPSE", h1))
add(P("iMOPSE to biblioteka metaheurystyk w C++17 z Politechniki Wrocławskiej. Jej główna idea to rozdzielenie "
      "<b>problemu</b> (co optymalizujemy, jak oceniamy rozwiązanie) od <b>metody</b> (jak przeszukujemy przestrzeń "
      "rozwiązań). Łączy je wąski interfejs " + tt("AProblem") + ": metoda zna tylko opis kodowania "
      "(" + tt("GetProblemEncoding()") + ") i funkcję oceny (" + tt("Evaluate()") + "). Dlatego ten sam NSGA-II "
      "działa dla TSP, harmonogramowania i naszego MOSP."))
add(Chain([
    ("main.cpp", ["parsuje argumenty CLI:", "cfg, problem, instancja,", "katalog wyjściowy, liczba", "uruchomień, seed"], INK),
    ("CProgram::Run", ["dla każdego uruchomienia:", "ustawia seed, tworzy", "problem i metodę"], INK),
    ("CProblemFactory", ["„MOSP” → CMOSPFactory", "czyta plik .mosp", "→ new CMOSP(template)"], C_PM),
    ("CMethodFactory", ["„NSGAII” → new CNSGAII", "+ inicjalizacja, selekcja,", "krzyżowanie, mutacja", "z pliku .cfg"], C_LEN),
    ("RunOptimization()", ["pętla NSGA-II", "woła Evaluate() problemu", "dla każdego osobnika"], C_LEN),
    ("results.csv", ["archiwum rozwiązań", "niezdominowanych", "= front Pareto", "w out/run_i/"], OK),
], cols=3, box_h=66))
add(P("Rysunek 2. Przepływ sterowania od uruchomienia programu do zapisu frontu.", caption))
add(P("W praktyce: fabryka problemu wczytuje graf i tworzy obiekt " + tt("CMOSP") + ", fabryka metody czyta "
      "konfigurację i składa NSGA-II z wymiennych operatorów, a " + tt("CProgram") + " odpala "
      + tt("RunOptimization()") + " tyle razy, ile podano w argumencie ExecutionsCount (każde uruchomienie z seedem "
      "o 1 większym)."))

add(P("4. Struktura repozytorium", h1))
add(P("Repozytorium " + tt("iMOPSE-mosp/") + " ma trzy główne części: optymalizator, analizator frontów i skrypty "
      "Pythona. Dla naszego zadania liczy się prawie wyłącznie " + tt("optimizer/") + " i " + tt("configurations/")
      + ". Gwiazdką oznaczono pliki dopisane dla MOSP."))
add(codeblock(
"""iMOPSE-mosp/
├── optimizer/                       ← główny program (C++17, CMake → plik wykonywalny "imopse")
│   ├── CMakeLists.txt               zbiera wszystkie src/*.cpp (GLOB_RECURSE)
│   └── src/
│       ├── main.cpp                 argumenty CLI → SProgramParams
│       ├── CProgram.cpp             tworzy problem + metodę, pętla uruchomień
│       ├── problem/
│       │   ├── AProblem.h           interfejs problemu: GetProblemEncoding, Evaluate, Log*
│       │   ├── SProblemEncoding.h   opis genotypu (FLOAT / PERMUTATION / BINARY …)
│       │   └── problems/MOSP/       * CMOSP (kodowanie, dekoder, Dijkstra, ocena)
│       │                            * CMOSPTemplate (graf w pamięci)
│       ├── method/
│       │   ├── methods/MO/NSGAII/   CNSGAII.cpp (algorytm)
│       │   ├── methods/MO/utils/    sortowanie niezdominowane, archiwum
│       │   ├── individual/MO/       SMOIndividual: genotyp, ocena, dominacja
│       │   └── operators/           inicjalizacja, selekcja, krzyżowanie,
│       │                            mutacja (* MOSP/CFloatMutation)
│       ├── factories/
│       │   ├── problem/MOSP/        * CMOSPFactory (parser pliku .mosp)
│       │   └── method/              CMethodFactory + fabryki operatorów
│       └── utils/                   CRandom, logger (zapis results.csv), CReadUtils
├── configurations/
│   ├── methods/NSGAII/NSGAII_MOSP.cfg        * parametry NSGA-II
│   └── problems/MOSP/wroclaw_…_15_30.mosp    * instancja: nasz graf (12 MB)
├── paretoAnalyzer/                  HV, IGD, PFS, Purity dla wielu przebiegów/metod
└── scripts/                         wizualizacje (pareto_visualizer.py, …)"""))
add(Spacer(1, 6))
add(table([
    ["Plik", "Odpowiedzialność"],
    [tt("CMOSPFactory.cpp"), "Parser .mosp: nagłówek (NODES, EDGES, CONNECTIONS, CRITERIA), sekcje węzłów, krawędzi, "
                            "punktów OD i par OD. Zamienia CONNECTIONS (np. P01, P21) na indeksy węzłów."],
    [tt("CMOSPTemplate.cpp"), "Trzyma graf w pamięci. Initialize() buduje listę sąsiedztwa i wybiera 3 z 5 kolumn "
                             "kosztów (length_m, pm25_dose_ug, danger_cost)."],
    [tt("CMOSP.cpp"), "Serce problemu: kodowanie (6 floatów), dekoder genotyp → trasa (ważona Dijkstra), ocena trasy, "
                     "kotwice do normalizacji, logowanie trasy jako listy OSM id."],
    [tt("CFloatMutation.cpp"), "Mutacja gaussowska genów rzeczywistych z obcięciem do [0, 1]."],
    [tt("CNSGAII.cpp"), "Pętla generacji, łączenie P ∪ Q, fronty, crowding distance, archiwum."],
    [tt("CProblemFactory.cpp"), "Rejestracja nazwy: „MOSP” → CMOSPFactory::CreateMOSP."],
    [tt("NSGAII_MOSP.cfg"), "Parametry metody: rozmiar populacji, liczba generacji, operatory."],
], [4.4 * cm, W - 4.4 * cm]))

add(CondPageBreak(8 * cm))
add(P("5. Dane: od GraphML do pliku .mosp", h1))
add(P("Plik " + tt("wroclaw_mosp_network_weekly_2026-11-27_15_30.graphml") + " (256 MB) to graf z OSMnx wzbogacony o "
      "dane o ruchu i jakości powietrza; każda krawędź ma ok. 55 atrybutów. Optymalizator go nie czyta. Czyta lekki "
      "tekstowy plik .mosp (12 MB), w którym zostaje tylko to, co potrzebne do liczenia kosztów:"))
add(table([
    ["Atrybut krawędzi w GraphML", "Kolumna w .mosp", "Używany jako cel?"],
    [tt("length"), tt("length_m"), "<b>tak</b>: cel 1"],
    [tt("travel_time_min"), tt("travel_time_min"), "nie (wczytywany, nieużywany)"],
    [tt("mosp_pm25_dose_ug"), tt("pm25_dose_ug"), "<b>tak</b>: cel 2"],
    [tt("mosp_pm10_dose_ug"), tt("pm10_dose_ug"), "nie (wczytywany, nieużywany)"],
    [tt("mosp_discomfort_cost"), tt("danger_cost"), "<b>tak</b>: cel 3"],
    ["highway, surface, safety_score, flow_q_veh_h, …", "(pomijane)", "pośrednio: wliczone w danger_cost"],
], [6.2 * cm, 4.2 * cm, W - 10.4 * cm]))
add(Spacer(1, 4))
add(P("Węzły z " + tt("is_od_point = True") + " stają się punktami P01–P31 (np. P01 Jagodno, P21 PWr pl. Grunwaldzki). "
      "Wszystkie węzły dostają kolejne indeksy 0…N−1 oraz współrzędne UTM (strefa 33N) w metrach, potrzebne do "
      "wyszukiwania punktu pośredniego."))
add(callout("Czego brakuje w repo", [
    P("Skryptu konwertującego GraphML → .mosp nie ma w repozytorium. Wartości PM2.5 w .mosp minimalnie różnią się "
      "od GraphML (0.01453 vs 0.01457 na pierwszej krawędzi), więc .mosp pochodzi z nieco innej wersji danych. "
      "Przy nowym GraphML trzeba dopisać konwerter (networkx + pyproj, ok. 50 linii)."),
], kind="warn"))

# =================== CZĘŚĆ III ===================
add(PageBreak())
add(P("CZĘŚĆ III · NSGA-II W KODZIE", h_part))
add(P("6. Pliki związane z NSGA-II", h1))
add(P("Poniżej wszystko, czego dotyka NSGA-II w trakcie działania. Część „metodowa” jest generyczna (ta sama dla "
      "każdego problemu), część „problemowa” jest specyficzna dla naszego grafu."))
add(table([
    ["Element", "Plik (w optimizer/src/)", "Rola", "Rodzaj"],
    ["Algorytm", tt("method/methods/MO/NSGAII/<br/>CNSGAII.cpp", 7.6), "Pętla generacji, P ∪ Q, wybór N najlepszych.", "metoda"],
    ["Fronty", tt("method/methods/MO/utils/clustering/<br/>CNonDominatedSorting.cpp", 7.6),
     "Dzieli populację na fronty F1, F2, … i ustawia m_Rank.", "metoda"],
    ["Dominacja", tt("method/individual/MO/<br/>SMOIndividual.h", 7.6),
     "IsDominatedBy() porównuje <b>m_NormalizedEvaluation</b>.", "metoda"],
    ["Archiwum", tt("ArchiveUtils::<br/>CopyToArchiveWithFiltering", 7.6), "Zbiera niezdominowane z każdej generacji.", "metoda"],
    ["Inicjalizacja", tt("method/operators/initialization/<br/>initializations/CInitialization.cpp", 7.6),
     "Losowy genotyp: każdy gen U[0, 1].", "metoda"],
    ["Selekcja", tt("method/operators/selection/<br/>selections/CRankedTournament.cpp", 7.6), "Turniej: wygrywa najniższa ranga.", "metoda"],
    ["Krzyżowanie", tt("method/operators/crossover/<br/>crossovers/CUniformCX.cpp", 7.6), "Każdy gen od losowego rodzica.", "metoda"],
    ["Mutacja", tt("method/operators/mutation/<br/>mutations/MOSP/CFloatMutation.cpp", 7.6), "Szum gaussowski, obcięcie do [0, 1].", "MOSP"],
    ["Kodowanie + ocena", tt("problem/problems/MOSP/<br/>CMOSP.cpp", 7.6), "Genotyp → trasa → 3 cele.", "MOSP"],
    ["Konfiguracja", tt("configurations/methods/NSGAII/<br/>NSGAII_MOSP.cfg", 7.6), "Parametry przebiegu.", "MOSP"],
], [2.5 * cm, 6.9 * cm, W - 10.9 * cm, 1.5 * cm], first_bold=True))

add(P("7. Pętla algorytmu i konfiguracja", h1))
add(Chain([
    ("1. Populacja P", ["N = 50 osobników", "(na starcie losowych)"], C_LEN),
    ("2. Selekcja", ["turniej rangowy", "rozmiar 6"], C_LEN),
    ("3. Krzyżowanie", ["UniformCX", "p = 0.8"], C_LEN),
    ("4. Mutacja", ["FloatMutation", "p_genu = 0.25, σ = 0.15"], C_LEN),
    ("8. Nowa P", ["N osobników", "+ aktualizacja archiwum"], OK),
    ("7. Crowding distance", ["dobór z frontu, który", "nie mieści się w całości"], C_PM),
    ("6. Sortowanie", ["P + Q (2N osobników)", "→ fronty F1, F2, …"], C_PM),
    ("5. Ewaluacja Q", ["dekoder + Dijkstra", "→ 3 cele (CMOSP)"], C_DNG),
], cols=4, box_h=56, loop_label="kolejna generacja (× GenerationLimit)"))
add(P("Rysunek 3. Jedna generacja NSGA-II w iMOPSE (kroki 2–5 powtarzane, aż Q ma N osobników).", caption))
add(P("To samo w pseudokodzie, z odniesieniem do " + tt("CNSGAII::RunOptimization()") + ":"))
add(codeblock(
"""P = [ Initialization.CreateMOIndividual() for i in 1..N ]   # losowe genotypy
for ind in P: Problem.Evaluate(ind)                          # dekoder + Dijkstra → 3 cele
Archive = niezdominowane(P)

repeat GenerationLimit times:
    Q = []
    while |Q| < N:                                            # EvolveToNextGeneration()
        a, b   = RankedTournament(P), RankedTournament(P)
        c1, c2 = UniformCX(a, b)
        FloatMutation(c1); FloatMutation(c2)
        Evaluate(c1); Evaluate(c2); Q += [c1, c2]
    Archive = niezdominowane(Archive ∪ Q)
    F1, F2, ... = NonDominatedSorting(P ∪ Q)                  # ustawia m_Rank
    P_nowa = F1 ∪ F2 ∪ ... dopóki się mieści
    z pierwszego frontu, który się nie mieści: wybór wg crowding distance
    P = P_nowa

zapisz Archive → results.csv"""))
add(Spacer(1, 6))
add(P("Konfiguracja " + tt("NSGAII_MOSP.cfg"), h3))
add(table([
    ["Linia", "Znaczenie"],
    [tt("MethodName NSGAII"), "Którą metodę zbuduje CMethodFactory."],
    [tt("PopulationSize 50"), "N osobników. Każda ocena to 1–2 przebiegi Dijkstry po 66 tys. węzłów."],
    [tt("GenerationLimit 2000"), "Liczba generacji. 200 generacji ≈ 30 s na Macu z M-series, więc 2000 ≈ 5 min na przebieg."],
    [tt("RankedTournament 6"), "Turniej: losuje 6 osobników, wygrywa ten z najniższą rangą (najlepszym frontem)."],
    [tt("Crossover UniformCX 0.8"), "Z prawd. 0.8 krzyżujemy; wtedy każdy gen dziecka losowo od jednego z rodziców."],
    [tt("Mutation FloatMutation 0.25 0.15"), "Prawd. mutacji pojedynczego genu 0.25, odchylenie szumu σ = 0.15."],
    [tt("GapSelection 40"), "Ignorowane przez NSGA-II (używane w NTGA2/BNTGP)."],
    [tt("InitializationName …"), "Brak w pliku → domyślna, losowa inicjalizacja. Tu można podpiąć seeding (rozdz. 10)."],
], [5.4 * cm, W - 5.4 * cm]))

# =================== CZĘŚĆ IV ===================
add(PageBreak())
add(P("CZĘŚĆ IV · SZCZEGÓŁY", h_part))
add(P("8. Reprezentacja grafu", h1))
add(P("8.1 Na dysku: plik .mosp", h3))
add(P("Prosty format tekstowy w stylu TSPLIB: nagłówek z liczbami i wyborem trasy, potem sekcje z danymi."))
add(codeblock(
"""NAME: Wroclaw_Bike_MOSP
TYPE: DIRECTED_MULTI_CRITERIA_GRAPH
NODES: 66637
EDGES: 161785
OD_POINTS: 31
OD_PAIRS: 18
CONNECTIONS: P01, P21                 ← którą trasę optymalizujemy
CRITERIA: length_m travel_time_min pm25_dose_ug pm10_dose_ug danger_cost
NODE_COORD_SECTION                    (idx osmid lon lat utm_x utm_y)
0 95584841 17.0643293 51.0846864 644582.74 5661269.38
...
EDGE_SECTION                          (u v + 5 kosztów w kolejności z CRITERIA)
0 230 15.21 0.0537 0.01453 0.02015 0.1074
...
OD_POINT_SECTION                      (id node_idx osmid strefa lon lat nazwa)
P01 59188 12758400014 Strefa_4 17.0571661 51.0534758 Jagodno_(Pętla)
...
OD_PAIR_SECTION                       (id start cel idx_start idx_cel osm_start osm_cel opis)
OD_01_TAM P01 P21 59188 59629 12758400014 12921820225 Jagodno_(Pętla)_->_PWr_(Pl._Grunwaldzki)"""))
add(P("8.2 W pamięci: CMOSPTemplate", h3))
add(table([
    ["Struktura", "Pola", "Po co"],
    [tt("SMOSPNode"), "idx, osmId, lon, lat, utmX, utmY", "Węzeł. UTM do szukania najbliższego węzła dla punktu via; "
                                                          "osmId do wypisania trasy."],
    [tt("SMOSPEdge"), "u, v, costs[5], objectives[3]", "Krawędź skierowana u → v. costs to wszystkie 5 kolumn z pliku, "
                                                       "objectives to wybrane 3 cele."],
    [tt("m_AdjacencyList"), "vector&lt;vector&lt;size_t&gt;&gt;", "Dla każdego węzła u: lista indeksów krawędzi "
                                                                  "wychodzących. Tego używa Dijkstra."],
    [tt("m_WaypointNodeIndices"), "[start, (pośrednie…), cel]", "Trasa z linii CONNECTIONS, już jako indeksy węzłów."],
], [4.3 * cm, 4.3 * cm, W - 8.6 * cm]))
add(Spacer(1, 4))
add(B("Graf jest <b>skierowany</b> (ulica jednokierunkowa to jedna krawędź) i może być <b>multigrafem</b> "
      "(dwie różne krawędzie u → v, np. jezdnia i droga rowerowa)."))
add(B("Lista sąsiedztwa jest budowana raz, w " + tt("CMOSPTemplate::Initialize()") + ". Krawędzie z kosztem ≥ 10<super>8</super> "
      "są traktowane jako nieprzejezdne i pomijane przez Dijkstrę."))
add(B("Kolumny celów są wyszukiwane po nazwach z linii CRITERIA, więc kolejność kolumn w pliku może się zmieniać, "
      "byle nazwy length_m, pm25_dose_ug i danger_cost były obecne."))

add(CondPageBreak(10 * cm))
add(P("9. Kodowanie osobnika", h1))
add(P("Najbardziej naturalny pomysł, „osobnik = lista krawędzi trasy”, działa źle: trasy mają różną długość, a "
      "skrzyżowanie dwóch tras (pół z jednej, pół z drugiej) prawie nigdy nie daje spójnej ścieżki. Trzeba by pisać "
      "specjalne operatory i naprawianie tras. Dlatego zastosowano <b>kodowanie pośrednie</b>: osobnik nie jest "
      "trasą, tylko <b>przepisem na trasę</b>. Dekoder " + tt("CMOSP::DecodeGenotypeToEdgePath") + " zawsze zwraca "
      "spójną trasę, a NSGA-II może korzystać ze standardowych operatorów dla liczb rzeczywistych."))
add(GenotypeStrip())
add(Spacer(1, 4))
add(P("Dekodowanie krok po kroku:", h3))
add(N(1, "Geny są obcinane do [0, 1]. Wagi: w<sub>k</sub> = g<sub>k</sub><super>2</super> + 10<super>−6</super> "
         "(kwadrat daje więcej rozdzielczości przy małych wagach; dodatek 10<super>−6</super> gwarantuje dodatnią wagę)."))
add(N(2, "Lista punktów trasy = punkty z CONNECTIONS. Jeśli g5 ≥ 0.5 i trasa ma tylko start i cel, g3 i g4 wyznaczają "
         "punkt w prostokącie obejmującym start i cel (+35% marginesu, w UTM), a najbliższy mu węzeł grafu staje się "
         "punktem pośrednim: start → via → cel."))
add(N(3, "Dla każdego odcinka (start → via, via → cel) uruchamiana jest ważona Dijkstra (rozdział 10). Odcinki są sklejane."))
add(N(4, "Brak ścieżki na którymkolwiek odcinku → pusta trasa → ocena karna 10<super>9</super> na każdym celu."))
add(Spacer(1, 3))
add(table([
    ["Genotyp (g0 … g5)", "Co wychodzi"],
    [tt("1, 0, 0, ·, ·, 0"), "Wagi ≈ (1, 0, 0): trasa najkrótsza (kotwica długości)."],
    [tt("0, 1, 0, ·, ·, 0"), "Trasa o najmniejszej dawce PM2.5 (kotwica PM2.5)."],
    [tt("0, 0, 1, ·, ·, 0"), "Trasa najbezpieczniejsza (kotwica danger)."],
    [tt("0.7, 0.7, 0.3, ·, ·, 0"), "Kompromis: długość i PM2.5 po równo, danger słabiej (0.09 vs 0.49)."],
    [tt("0.7, 0.7, 0.3, 0.2, 0.8, 0.9"), "Ten sam kompromis, ale wymuszony przejazd przez węzeł w lewej górnej części prostokąta."],
], [6.4 * cm, W - 6.4 * cm]))
add(callout("Dlaczego gen via jest ważny", [
    P("Sama ważona suma w Dijkstrze znajduje tylko trasy z wypukłej otoczki frontu (rozdział 1.3), niezależnie od tego, "
      "jak sprytnie NSGA-II dobiera wagi. Wymuszenie przejazdu przez punkt pośredni daje dostęp do tras z „wklęsłych” "
      "fragmentów frontu. Ograniczenie: działa tylko dla tras z 2 punktami. Przy CONNECTIONS: P01, P07, P21 geny g3–g5 "
      "są martwe."),
]))

add(CondPageBreak(10 * cm))
add(P("10. Dijkstra i populacja początkowa", h1))
add(P("10.1 Ważona Dijkstra", h3))
add(P(tt("CMOSP::RunWeightedDijkstraSegment(start, cel, wagi)") + " to klasyczna Dijkstra z kolejką priorytetową, "
      "w której koszt krawędzi to skalaryzacja trzech celów:"))
add(P("<para alignment='center'><font face='Body-Italic'>koszt(e) = w<sub>len</sub>·len(e)/s<sub>len</sub> + "
      "w<sub>pm</sub>·pm25(e)/s<sub>pm</sub> + w<sub>dng</sub>·danger(e)/s<sub>dng</sub></font></para>"))
add(P("Dzielenie przez skale s<sub>k</sub> (rozdział 11) sprawia, że metry, mikrogramy i bezwymiarowy danger są "
      "porównywalne. Dijkstra kończy się, gdy zdejmie z kolejki węzeł docelowy, i odtwarza trasę po krawędziach-"
      "rodzicach. Złożoność O((V + E) log V), co przy 66 tys. węzłów daje milisekundy, ale jest wykonywane przy "
      "każdej ocenie osobnika."))
add(P("10.2 Czy jest Dijkstra jednokryterialna? Tak: kotwice", h3))
add(P("W konstruktorze " + tt("CMOSP") + " (" + tt("ComputeNormalizationScalesAndBounds()") + ") Dijkstra jest "
      "uruchamiana trzy razy, za każdym razem dla jednego kryterium (waga 1 dla niego, 10<super>−9</super> dla "
      "pozostałych). Powstają trzy <b>trasy-kotwice</b>:"))
add(table([
    ["Kotwica", "Wagi (len, pm, danger)", "Długość [m]", "PM2.5 [µg]", "danger_cost"],
    ["min długość", "(1, 10<super>−9</super>, 10<super>−9</super>)", "<b>7 291</b>", "4.746", "48.08"],
    ["min PM2.5", "(10<super>−9</super>, 1, 10<super>−9</super>)", "7 577", "<b>3.878</b>", "27.39"],
    ["min danger", "(10<super>−9</super>, 10<super>−9</super>, 1)", "7 574", "3.889", "<b>27.38</b>"],
], [3.0 * cm, 4.4 * cm, 2.8 * cm, 2.8 * cm, W - 13.0 * cm], first_bold=True))
add(P("Wartości dla trasy P01 → P21. Pogrubione = optimum danego kryterium (dolna granica frontu).", caption))
add(P("Kotwice są dziś używane <b>tylko do dwóch rzeczy</b>: (1) ich wartości stają się skalami normalizacji "
      "s<sub>k</sub>, (2) są wypisywane w logu jako " + tt("EXTREME_ANCHOR[…]") + "."))
add(P("10.3 Populacja początkowa: obecnie losowa", h3))
add(P("NSGA-II tworzy populację przez " + tt("CInitialization::CreateMOIndividual()") + ", która każdemu genowi FLOAT "
      "przypisuje losową wartość z U[0, 1]. <b>Kotwice nie trafiają do populacji.</b> Skutek widać w wynikach: po 200 "
      "generacjach najkrótsza trasa na froncie ma 7 320 m, a kotwica długości 7 291 m. Algorytm musi sam „trafić” "
      "w skrajne wagi typu (1, 0, 0), co przy losowym starcie i kwadracie w wagach jest mało prawdopodobne."))
add(callout("Propozycja: seeding populacji kotwicami", [
    P("Ponieważ dekoder jest deterministyczny, genotyp (1, 0, 0, 0.5, 0.5, 0) daje dokładnie trasę-kotwicę długości "
      "(wagi 1, 10<super>−6</super>, 10<super>−6</super>). Wystarczy więc wstawić do populacji startowej 3 takie "
      "osobniki (plus np. (1, 1, 1, ·, ·, 0) jako równe wagi), a resztę wylosować. Najczystsze miejsce w iMOPSE to "
      "własna inicjalizacja, analogiczna do istniejącej " + tt("CECVRPTWInitialization") + ":"),
], kind="ok"))
add(codeblock(
"""// method/operators/initialization/initializations/CMOSPInitialization.h
class CMOSPInitialization : public CInitialization {
    std::size_t m_Created = 0;
    const std::vector<std::vector<float>> m_Seeds = {
        {1, 0, 0, 0.5f, 0.5f, 0},   // min długość
        {0, 1, 0, 0.5f, 0.5f, 0},   // min PM2.5
        {0, 0, 1, 0.5f, 0.5f, 0},   // min danger
        {1, 1, 1, 0.5f, 0.5f, 0},   // równe wagi
    };
public:
    SMOIndividual* CreateMOIndividual(SProblemEncoding& enc) override {
        if (m_Created >= m_Seeds.size())          // reszta populacji: losowo
            return CInitialization::CreateMOIndividual(enc);
        SGenotype g; g.m_FloatGenotype = m_Seeds[m_Created++];
        std::vector<float> e(enc.m_objectivesNumber, 0);
        return new SMOIndividual(g, e, e);
    }
};
// CInitializationFactory.cpp:  if (name == "MOSP") return new CMOSPInitialization();
// NSGAII_MOSP.cfg:             InitializationName MOSP"""))
add(Spacer(1, 3))
add(P("To szkic, nie kod z repozytorium. Licznik m_Created trzeba zerować, jeśli ten sam obiekt inicjalizacji "
      "obsługuje kilka uruchomień (ExecutionsCount > 1).", small))


add(CondPageBreak(9 * cm))
add(P("11. Ewaluacja, normalizacja i znaleziony błąd", h1))
add(P(tt("CMOSP::Evaluate(osobnik)") + " dekoduje genotyp na listę krawędzi i woła " + tt("EvaluateEdgePath") + ", "
      "która: sprawdza spójność (koniec krawędzi i = początek krawędzi i+1), sumuje 3 koszty po krawędziach i "
      "sprawdza, czy trasa przechodzi przez wszystkie punkty z CONNECTIONS we właściwej kolejności. Trasa "
      "niepoprawna dostaje 10<super>9</super> na każdym celu."))
add(callout("Błąd: CMOSP::Evaluate nie ustawia m_NormalizedEvaluation", [
    P("Dominacja (" + tt("SMOIndividual::IsDominatedBy") + "), sortowanie niezdominowane i crowding distance "
      "porównują <b>znormalizowane</b> oceny. CMOSP wypełnia tylko " + tt("m_Evaluation") + ", więc wszystkie "
      "osobniki mają znormalizowany wektor [0, 0, 0], są dla algorytmu identyczne i archiwum zostawia jeden. "
      "Inne problemy w repo (TTP, MSRCPSP) normalizują ocenę samodzielnie. Poprawka na końcu CMOSP::Evaluate:"),
    codeblock(
"""individual.m_NormalizedEvaluation.resize(NUM_OBJECTIVES);
for (std::size_t k = 0; k < NUM_OBJECTIVES; ++k)
    individual.m_NormalizedEvaluation[k] =
        static_cast<float>(evalRes.objectives[k] / m_ObjectiveScales[k]);""", width=W - 20),
    P("Po normalizacji kotwica danego celu ma na nim wartość 1.0, a pozostałe trasy wartości nieco większe od 1.", small),
], kind="warn"))

# =================== CZĘŚĆ V ===================
add(PageBreak())
add(P("CZĘŚĆ V · PRAKTYKA", h_part))
add(P("12. Uruchomienie krok po kroku (macOS)", h1))
steps = [
    ("Narzędzia.", "Potrzebny jest kompilator C++17 (Apple clang jest w systemie) i CMake (obecnie brak).",
     "brew install cmake"),
    ("Poprawka normalizacji.", "Bez niej front zapada się do jednej trasy. Wklej kod z rozdziału 11 na koniec "
     "CMOSP::Evaluate w optimizer/src/problem/problems/MOSP/CMOSP.cpp.", None),
    ("Kompilacja.", "CMake zbiera wszystkie pliki z src/ w jeden program imopse.",
     "cd iMOPSE-mosp/optimizer\ncmake -S . -B build -DCMAKE_BUILD_TYPE=Release\ncmake --build build -j"),
    ("Wybór trasy.", "W pliku .mosp ustaw linię CONNECTIONS. Dozwolone formy: dwa punkty (P01, P21), kilka punktów "
     "po przecinku jako obowiązkowe przystanki (P01, P07, P21) albo id pary z OD_PAIR_SECTION (OD_01_TAM). "
     "Kilku tras naraz (separator ;) nie obsługuje. Dostępne pary: OD_01…OD_09, każda w wersji _TAM (do PWr) "
     "i _POWROT.", "CONNECTIONS: OD_01_TAM"),
    ("Szybki test (opcjonalnie).", "Na pierwsze uruchomienie skopiuj NSGAII_MOSP.cfg i zmniejsz GenerationLimit "
     "do 200 (ok. 30 s zamiast ok. 5 min).", None),
    ("Start.", "Argumenty: konfiguracja metody, nazwa problemu, instancja, katalog wyjściowy, [liczba uruchomień], "
     "[seed]. Kolejne uruchomienia dostają seed+1, seed+2, …",
     "cd iMOPSE-mosp\n./optimizer/build/imopse \\\n    configurations/methods/NSGAII/NSGAII_MOSP.cfg \\\n    MOSP \\\n"
     "    configurations/problems/MOSP/wroclaw_mosp_network_weekly_2026-11-27_15_30.mosp \\\n    out/nsga2_P01_P21/ 10 42"),
    ("Wynik.", "W out/nsga2_P01_P21/run_0/ … run_9/ powstaje results.csv: każdy wiersz to "
     "długość;pm25;danger jednej trasy z frontu. Na standardowe wyjście trafiają kotwice (EXTREME_ANCHOR) i trasy "
     "jako listy OSM id. Program odmawia nadpisania istniejącego results.csv, więc każdy eksperyment kieruj do "
     "nowego katalogu.", None),
    ("Analiza.", "Porównanie przebiegów i metod (HV, IGD, PFS, Purity) robi paretoAnalyzer, wykresy "
     "scripts/pareto_visualizer.py. Trasy z OSM id można narysować na mapie z GraphML.", None),
]
for i, (head, txt, cmd) in enumerate(steps, 1):
    items = [N(i, f"<b>{head}</b> {txt}")]
    if cmd:
        inner = codeblock(cmd, width=W - 18)
        t = Table([[inner]], colWidths=[W])
        t.setStyle(TableStyle([("LEFTPADDING", (0, 0), (-1, -1), 18), ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                               ("TOPPADDING", (0, 0), (-1, -1), 1), ("BOTTOMPADDING", (0, 0), (-1, -1), 6)]))
        items.append(t)
    add(KeepTogether(items))

add(CondPageBreak(9 * cm))
add(P("13. Wyniki testu i otwarte pytania", h1))
add(P("Test: trasa P01 Jagodno (Pętla) → P21 PWr (pl. Grunwaldzki), NSGA-II, 200 generacji, seed 42. Ten sam przebieg "
      "na oryginalnym kodzie i na kodzie z poprawką normalizacji:"))
add(table([
    ["", "Długość [m]", "PM2.5 [µg]", "danger_cost"],
    ["Kotwica: min długość", "7 291", "4.746", "48.08"],
    ["Kotwica: min PM2.5", "7 577", "3.878", "27.39"],
    ["Kotwica: min danger", "7 574", "3.889", "27.38"],
    ["Front po poprawce (zakres)", "7 320 – 7 577", "3.878 – 4.162", "27.38 – 34.53"],
    ["Front przed poprawką", "7 472", "3.902", "28.96"],
], [5.4 * cm, 3.8 * cm, 3.8 * cm, W - 13.0 * cm], first_bold=True))
add(P("Interpretacja: trasa o 3,9% dłuższa (+286 m) obniża dawkę PM2.5 o 18% i danger_cost o 43%. To właśnie ten "
      "kompromis ma pokazać front. Przed poprawką algorytm zwracał tylko jedną trasę.", caption))
add(P("Do przemyślenia / pytania na spotkanie", h3))
add(B("<b>Seeding kotwicami</b> (rozdział 10.3): front nie sięga kotwicy długości (7 320 vs 7 291 m). Wstawienie "
      "kotwic do populacji startowej to kilkanaście linii kodu."))
add(B("<b>Crowding distance w CNSGAII.cpp</b>: przy dobieraniu osobników z ostatniego frontu indeksy są sortowane "
      "rosnąco po crowding distance i brane od początku, czyli preferowane są osobniki z najgęstszych miejsc. "
      "W oryginalnym NSGA-II jest odwrotnie (większy dystans = lepiej). Dodatkowo m_CrowdingDistance nie jest "
      "zerowany przed liczeniem. To kod bazowy iMOPSE, więc warto to potwierdzić z autorami, zanim się zmieni."))
add(B("<b>Konwerter GraphML → .mosp</b> jest poza repo: kto go ma i czy dane mają być odświeżane co tydzień "
      "(nazwa pliku sugeruje snapshot z 27.11, 15:30)?"))
add(B("<b>Gen via</b> działa tylko dla tras z 2 punktami. Przy P01, P07, P21 geny g3–g5 są martwe. Alternatywy: "
      "kilka punktów via albo kodowanie ścieżką z operatorami naprawczymi."))
add(B("<b>Weryfikacja jakości</b>: porównanie z dokładnym algorytmem (np. etykietowanie Martinsa na wyciętym "
      "fragmencie grafu) pokazałoby, jak blisko prawdziwego frontu jest NSGA-II."))
add(B("<b>Czas</b>: każda ocena to pełna Dijkstra. Przy 50 × 2000 ocenach warto rozważyć cache wyników dla "
      "identycznych genotypów albo A* z heurystyką odległości."))

doc.build(S)
print("OK", OUT)
