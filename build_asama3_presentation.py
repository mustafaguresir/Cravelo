# -*- coding: utf-8 -*-
"""
Cravelo — Aşama 3: İlişkisel Veritabanına Geçiş (Final Savunma Sunumu)
Profesyonel Siyah / Antrasit / Gri / Beyaz Minimalist Monokrom Tasarım (27 Slayt, 16:9)
Bireysel Proje: Mustafa Güreşir

Kullanım:
    python build_asama3_presentation.py
"""

from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE

OUTPUT_PATH = Path("Cravelo_Asama3_Final_Sunum.pptx")
FALLBACK_OUTPUT_PATH = Path("Cravelo_Asama3_Final.pptx")
ER_DIAGRAM_PATH = Path("docs/cravelo_er_diagram_asama3.png")
DB_PROOF_PATH = Path("docs/cravelo_db_proof_terminal.png")
SPEAKER_NOTES_MD = Path("docs/SUNUM_KONUSMA_NOTLARI.md")
SCREENSHOT_DIR = Path("tests/screenshots")
SCREENSHOTS = {
    "customer_dark": SCREENSHOT_DIR / "ui_03_customer_dark.png",
    "restaurant_kds": SCREENSHOT_DIR / "ui_05_restaurant_kds.png",
    "courier_cockpit": SCREENSHOT_DIR / "ui_06_courier_cockpit.png",
    "admin_center": SCREENSHOT_DIR / "ui_07_admin_center.png",
}

# =============================================================================
# PROFESYONEL MONOKROM PALET (Siyah / Antrasit / Gri / Beyaz)
# =============================================================================
C_BLACK = RGBColor(0x11, 0x13, 0x18)       # Derin Siyah / Koyu Antrasit (Kapak & Koyu Kart)
C_CHARCOAL = RGBColor(0x1F, 0x24, 0x2D)    # Koyu Antrasit (Vurgu Kutuları / Tablo Başlığı)
C_DARK_GRAY = RGBColor(0x37, 0x41, 0x51)   # Koyu Gri (İkincil Başlıklar / Rozet)
C_MID_GRAY = RGBColor(0x52, 0x5B, 0x6B)    # Orta Gri (Gövde Metin)
C_MUTED = RGBColor(0x71, 0x7A, 0x8A)       # Yumuşak Gri (Alt Bilgi / Etiket)
C_BORDER = RGBColor(0xD8, 0xDD, 0xE6)      # İnce Gri Çizgi
C_LIGHT_BORDER = RGBColor(0xE6, 0xE9, 0xEF)
C_SURFACE = RGBColor(0xF4, 0xF5, 0xF7)     # Ferah Açık Gri Kart Zemini
C_SURFACE_ALT = RGBColor(0xEB, 0xEE, 0xF2) # Vurgulu Açık Gri Kart / Zebra
C_WHITE = RGBColor(0xFF, 0xFF, 0xFF)       # Saf Beyaz Zemin
C_OFF_WHITE = RGBColor(0xE5, 0xE7, 0xEB)   # Koyu Zemin Üstü Açık Metin

FONT_TITLE = "Georgia"
FONT_BODY = "Segoe UI"
FONT_MONO = "Consolas"

SLIDE_W = 13.333
SLIDE_H = 7.500
MARGIN_X = 0.65
CONTENT_W = SLIDE_W - (2 * MARGIN_X)  # 12.033"
TOTAL_SLIDES = 27


def set_bg(slide, color=C_WHITE):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_rect(slide, x, y, w, h, fill_color, border_color=None, border_pt=1.0, rounded=False, radius=0.06, dashed=False):
    stype = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    shp = slide.shapes.add_shape(stype, Inches(x), Inches(y), Inches(w), Inches(h))
    if rounded:
        try:
            shp.adjustments[0] = radius
        except Exception:
            pass
    if fill_color is None:
        shp.fill.background()
    else:
        shp.fill.solid()
        shp.fill.fore_color.rgb = fill_color
    if border_color is not None:
        shp.line.color.rgb = border_color
        shp.line.width = Pt(border_pt)
        if dashed:
            from pptx.enum.dml import MSO_LINE
            shp.line.dash_style = MSO_LINE.DASH
    else:
        shp.line.fill.background()
    return shp


def add_circle_badge(slide, x, y, d, text, bg=C_BLACK, fg=C_WHITE, font_size=12.5, border=None):
    shp = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x), Inches(y), Inches(d), Inches(d))
    shp.fill.solid()
    shp.fill.fore_color.rgb = bg
    if border is not None:
        shp.line.color.rgb = border
        shp.line.width = Pt(1.2)
    else:
        shp.line.fill.background()
    tf = shp.text_frame
    tf.word_wrap = False
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = Inches(0)
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    p.text = text
    p.font.name = FONT_BODY
    p.font.size = Pt(font_size)
    p.font.bold = True
    p.font.color.rgb = fg
    return shp


def add_pill(slide, x, y, w, h, text, bg=C_BLACK, fg=C_WHITE, border=None, size=9.5, bold=True):
    shp = add_rect(slide, x, y, w, h, bg, border_color=border, border_pt=1.0, rounded=True, radius=0.45)
    tf = shp.text_frame
    tf.word_wrap = False
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = Inches(0.08)
    tf.margin_right = Inches(0.08)
    tf.margin_top = Inches(0.01)
    tf.margin_bottom = Inches(0.01)
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    p.text = text
    p.font.name = FONT_BODY
    p.font.size = Pt(size)
    p.font.bold = bold
    p.font.color.rgb = fg
    return shp


def add_textbox(slide, x, y, w, h, text="", size=11.0, color=C_MID_GRAY, bold=False,
                font=FONT_BODY, align=PP_ALIGN.LEFT, v_anchor=MSO_ANCHOR.TOP, italic=False):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = v_anchor
    tf.margin_left = Inches(0.02)
    tf.margin_right = Inches(0.02)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    if text:
        p = tf.paragraphs[0]
        p.alignment = align
        p.text = text
        p.font.name = font
        p.font.size = Pt(size)
        p.font.bold = bold
        p.font.italic = italic
        p.font.color.rgb = color
    return tb


def add_bullet(tf, lead, body, lead_color=C_BLACK, body_color=C_MID_GRAY, size=10.5,
               space_after=6.5, first=False, marker="• "):
    p = tf.paragraphs[0] if first else tf.add_paragraph()
    p.space_before = Pt(0)
    p.space_after = Pt(space_after)

    r0 = p.add_run()
    r0.text = marker
    r0.font.name = FONT_BODY
    r0.font.size = Pt(size)
    r0.font.bold = True
    r0.font.color.rgb = lead_color

    if lead:
        r1 = p.add_run()
        r1.text = lead + " "
        r1.font.name = FONT_BODY
        r1.font.size = Pt(size)
        r1.font.bold = True
        r1.font.color.rgb = lead_color

    r2 = p.add_run()
    r2.text = body
    r2.font.name = FONT_BODY
    r2.font.size = Pt(size)
    r2.font.bold = False
    r2.font.color.rgb = body_color
    return p


def add_header_footer(slide, slide_num, title, subtitle=None):
    set_bg(slide, C_WHITE)
    # Centered editorial title (slightly tighter top to leave room for visible DB strip)
    add_textbox(slide, MARGIN_X, 0.24, CONTENT_W, 0.56, title,
                size=25.5, color=C_BLACK, bold=True, font=FONT_TITLE, align=PP_ALIGN.CENTER)
    if subtitle:
        add_textbox(slide, MARGIN_X, 0.84, CONTENT_W, 0.28, subtitle,
                    size=10.0, color=C_MUTED, align=PP_ALIGN.CENTER)

    # Clean minimal footer below the visible DB strip (sayfa numarası build() içinde otomatik basılır)
    add_rect(slide, MARGIN_X, 7.15, CONTENT_W, 0.01, C_LIGHT_BORDER)
    add_textbox(slide, MARGIN_X, 7.19, 9.0, 0.24,
                "Cravelo — Yemek Sipariş ve Akıllı Kurye Takip Sistemi  |  Aşama 3",
                size=8.5, color=C_MUTED)


def fit_content_for_db_strip(slide, target_top_in=1.20, target_bottom_in=6.42):
    """İçerik şekillerini başlık ve alt DB şeridi arasına çakışmasız sığdırır."""
    from pptx.enum.shapes import MSO_SHAPE_TYPE
    header_cut = Inches(1.12)
    footer_cut = Inches(7.10)
    body_shapes = [s for s in slide.shapes if s.top >= header_cut and s.top < footer_cut]
    if not body_shapes:
        return
    min_top = min(s.top for s in body_shapes)
    max_bot = max(s.top + s.height for s in body_shapes)
    t_top = Inches(target_top_in)
    t_bot = Inches(target_bottom_in)

    span = max_bot - min_top
    avail = t_bot - t_top
    if max_bot <= t_bot and min_top >= t_top:
        return

    scale = min(1.0, avail / span) if span > 0 else 1.0
    # Eğer ölçek 1.0 ise sadece yukarı kaydır
    for s in body_shapes:
        rel_y = s.top - min_top
        new_top = int(t_top + rel_y * scale)
        new_h = max(1, int(s.height * scale))
        if s.shape_type == MSO_SHAPE_TYPE.PICTURE and scale < 0.999:
            # Görsel en-boy oranını koru ve yatay ortala
            cx = s.left + s.width / 2
            new_w = max(1, int(s.width * scale))
            s.left = int(cx - new_w / 2)
            s.width = new_w
            s.height = new_h
            s.top = new_top
        elif s.has_table:
            s.top = new_top
            s.height = new_h
            for row in s.table.rows:
                row.height = max(Inches(0.22), int(row.height * scale))
        else:
            s.top = new_top
            s.height = new_h


def add_db_strip(slide, slide_num, db_text, dark_slide=False):
    """Her slaytta ekranda görünen, o sayfanın veritabanı ilişkisini anlatan şerit."""
    if dark_slide:
        y = 5.64 if slide_num == 1 else 5.62
        h = 0.72
        add_rect(slide, 0.85, y, SLIDE_W - 1.70, h, C_CHARCOAL, border_color=C_DARK_GRAY, border_pt=1.0, rounded=True, radius=0.14)
        add_pill(slide, 1.02, y + 0.19, 2.05, 0.34, "VERİTABANI BAĞLANTISI", bg=C_WHITE, fg=C_BLACK, size=8.0)
        add_textbox(slide, 3.22, y + 0.10, SLIDE_W - 4.24, h - 0.18, db_text,
                    size=9.2, color=C_OFF_WHITE, v_anchor=MSO_ANCHOR.MIDDLE)
        return

    y = 6.50
    h = 0.56
    add_rect(slide, MARGIN_X, y, CONTENT_W, h, C_SURFACE, border_color=C_BORDER, border_pt=1.0, rounded=True, radius=0.16)
    add_pill(slide, MARGIN_X + 0.12, y + 0.11, 1.98, 0.34, "VERİTABANI BAĞLANTISI", bg=C_BLACK, fg=C_WHITE, size=7.8)
    add_textbox(slide, MARGIN_X + 2.24, y + 0.05, CONTENT_W - 2.38, h - 0.10,
                db_text, size=8.7, color=C_CHARCOAL, v_anchor=MSO_ANCHOR.MIDDLE)


def add_code_panel(slide, x, y, w, h, heading, lines, dark=True):
    bg = C_BLACK if dark else C_SURFACE
    fg_head = C_WHITE if dark else C_BLACK
    fg_code = C_OFF_WHITE if dark else C_CHARCOAL
    fg_comment = RGBColor(0x9C, 0xA3, 0xAF) if dark else C_MUTED
    add_rect(slide, x, y, w, h, bg, border_color=C_BORDER if not dark else None, rounded=True, radius=0.04)
    add_textbox(slide, x + 0.20, y + 0.14, w - 0.40, 0.28, heading, size=9.5, color=fg_head, bold=True)
    add_rect(slide, x + 0.20, y + 0.44, w - 0.40, 0.01, C_DARK_GRAY if dark else C_BORDER)
    tb = add_textbox(slide, x + 0.20, y + 0.52, w - 0.40, h - 0.62)
    tf = tb.text_frame
    for idx, line in enumerate(lines):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.space_before = Pt(0)
        p.space_after = Pt(1.8)
        p.text = line
        p.font.name = FONT_MONO
        p.font.size = Pt(8.6)
        p.font.color.rgb = fg_comment if line.strip().startswith("--") or line.strip().startswith("#") else fg_code


def add_table(slide, x, y, w, h, headers, rows, col_widths, font_size=9.2):
    tbl_shape = slide.shapes.add_table(len(rows) + 1, len(headers), Inches(x), Inches(y), Inches(w), Inches(h))
    tbl = tbl_shape.table
    for ci, cw in enumerate(col_widths):
        tbl.columns[ci].width = Inches(cw)

    for ci, htext in enumerate(headers):
        cell = tbl.cell(0, ci)
        cell.fill.solid()
        cell.fill.fore_color.rgb = C_BLACK
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        cell.margin_left = Inches(0.10)
        cell.margin_right = Inches(0.10)
        cell.margin_top = Inches(0.05)
        cell.margin_bottom = Inches(0.05)
        p = cell.text_frame.paragraphs[0]
        p.text = htext
        p.font.name = FONT_BODY
        p.font.size = Pt(font_size)
        p.font.bold = True
        p.font.color.rgb = C_WHITE

    for ri, rdata in enumerate(rows):
        row_bg = C_WHITE if ri % 2 == 0 else C_SURFACE
        for ci, val in enumerate(rdata):
            cell = tbl.cell(ri + 1, ci)
            cell.fill.solid()
            cell.fill.fore_color.rgb = row_bg
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.margin_left = Inches(0.10)
            cell.margin_right = Inches(0.10)
            cell.margin_top = Inches(0.04)
            cell.margin_bottom = Inches(0.04)
            p = cell.text_frame.paragraphs[0]
            p.text = str(val)
            p.font.name = FONT_BODY
            p.font.size = Pt(font_size - 0.3)
            p.font.bold = (ci == 0)
            p.font.color.rgb = C_BLACK if ci == 0 else C_MID_GRAY
    return tbl_shape


def add_fitted_image(slide, img_path: Path, x, y, max_w, max_h):
    if not img_path.exists():
        add_rect(slide, x, y, max_w, max_h, C_SURFACE, border_color=C_BORDER, rounded=True)
        add_textbox(slide, x, y + max_h / 2 - 0.2, max_w, 0.4, img_path.name, size=10, color=C_MUTED, align=PP_ALIGN.CENTER)
        return
    with Image.open(img_path) as im:
        iw, ih = im.size
    ratio = min(max_w / iw, max_h / ih)
    w, h = iw * ratio, ih * ratio
    ox = x + (max_w - w) / 2.0
    oy = y + (max_h - h) / 2.0
    add_rect(slide, ox - 0.03, oy - 0.03, w + 0.06, h + 0.06, C_WHITE, border_color=C_BORDER, border_pt=1.0)
    slide.shapes.add_picture(str(img_path), Inches(ox), Inches(oy), width=Inches(w), height=Inches(h))


# =============================================================================
# 21 SLAYT — REFERANS SUNUM ESTETİĞİNDE, SAF SİYAH-GRİ-BEYAZ CRAVELO FİNAL
# =============================================================================

def s01_cover(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(slide, C_BLACK)
    # Subtle top & bottom thin hairline
    add_rect(slide, 0.85, 1.35, 1.10, 0.05, C_WHITE)

    add_textbox(slide, 0.85, 1.65, 11.4, 1.55,
                "Cravelo — Yemek Sipariş ve\nAkıllı Kurye Takip Sistemi",
                size=40.0, color=C_WHITE, bold=True, font=FONT_TITLE)
    add_textbox(slide, 0.85, 3.45, 11.0, 0.55,
                "Aşama 3: İlişkisel Veritabanına Geçiş, Mimari ve Kalite Savunması",
                size=18.0, color=RGBColor(0xB8, 0xBF, 0xCC), bold=False)

    # Developer badge row (clean monochrome circle like reference)
    add_circle_badge(slide, 0.85, 4.55, 0.72, "VT", bg=C_WHITE, fg=C_BLACK, font_size=15.0)
    add_textbox(slide, 1.78, 4.58, 9.5, 0.36, "Mustafa Güreşir  ·  Bireysel Proje",
                size=14.5, color=C_WHITE, bold=True)
    add_textbox(slide, 1.78, 4.94, 9.5, 0.32,
                "Aşama 3 Final  ·  PHP 8.2+ Saf MVC  ·  MySQL / MariaDB InnoDB (11 Tablo)  ·  384 Otomatik Test",
                size=10.5, color=RGBColor(0x9C, 0xA3, 0xAF))

    add_textbox(slide, 0.85, 6.72, 11.4, 0.30,
                "github.com/mustafaguresir/Cravelo  ·  mustafaguresir@gmail.com",
                size=9.5, color=RGBColor(0x71, 0x7A, 0x8A))


def s02_purpose_and_goals(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header_footer(slide, 2, "Aşama 3'ün amacı ve veritabanı hedeflerim")

    # Left dark transition card (mirroring reference Slide 2 structure in monochrome)
    add_rect(slide, MARGIN_X, 1.48, 3.85, 5.10, C_BLACK, rounded=True, radius=0.05)
    add_textbox(slide, MARGIN_X + 0.36, 1.82, 3.15, 0.30, "Aşama 2", size=11.0, color=RGBColor(0x9C, 0xA3, 0xAF))
    add_textbox(slide, MARGIN_X + 0.36, 2.16, 3.15, 0.44, "storage/*.json", size=17.5, color=C_WHITE, bold=True, font=FONT_MONO)
    add_textbox(slide, MARGIN_X + 0.36, 2.62, 3.15, 0.44, "flock(LOCK_EX) + .tmp\nDosya tabanlı prototip", size=10.0, color=RGBColor(0x9C, 0xA3, 0xAF))

    arrow = slide.shapes.add_shape(MSO_SHAPE.DOWN_ARROW, Inches(MARGIN_X + 1.78), Inches(3.26), Inches(0.24), Inches(1.02))
    arrow.fill.solid()
    arrow.fill.fore_color.rgb = C_WHITE
    arrow.line.fill.background()
    try:
        arrow.adjustments[0] = 0.28  # İnce gövde oranı
        arrow.adjustments[1] = 0.22  # Keskin ok ucu oranı
    except Exception:
        pass

    add_textbox(slide, MARGIN_X + 0.36, 4.65, 3.15, 0.30, "Aşama 3", size=11.0, color=RGBColor(0x9C, 0xA3, 0xAF))
    add_textbox(slide, MARGIN_X + 0.36, 4.98, 3.15, 0.85, "MySQL / MariaDB\n11 tablo, InnoDB", size=18.5, color=C_WHITE, bold=True)
    add_textbox(slide, MARGIN_X + 0.36, 5.88, 3.15, 0.45, "+ Sürüm takibi (3 geçiş dosyası)\n+ Çift sürücü (JSON yedeği)", size=9.5, color=RGBColor(0x9C, 0xA3, 0xAF))

    # Right 2x2 clean light-gray cards
    goals = [
        ("01", "Kalıcılık ve 3NF düzeni",
         "Veri düz JSON dosyaları yerine 11 tablolu InnoDB sunucusunda tutulur; geçişli bağımlılıklar ve tekrarlar ayıklanır."),
        ("02", "İlişkiler ve veritabanı kısıtları",
         "Yabancı anahtar (FK), tekillik (UNIQUE), durum kümesi (ENUM) ve DECIMAL(10,2) ile kurallar veritabanında garantiye alınır."),
        ("03", "Tutarlılık ve eşzamanlılık",
         "PDO işlemi (transaction), koşullu güncelleme (iyimser kilit) ve atomik kurye iş yükü sayaçları."),
        ("04", "Tekrar kurulabilirlik",
         "001..003 geçiş dosyaları, migrate.php ve seed_db.php ile her ortamda aynı örnek veri tek komutla kurulur."),
    ]
    gx_start = MARGIN_X + 4.18
    cw, ch = 3.78, 2.40
    positions = [
        (gx_start, 1.48), (gx_start + cw + 0.29, 1.48),
        (gx_start, 1.48 + ch + 0.30), (gx_start + cw + 0.29, 1.48 + ch + 0.30),
    ]
    for (num, heading, body), (x, y) in zip(goals, positions):
        add_rect(slide, x, y, cw, ch, C_SURFACE, rounded=True, radius=0.06)
        add_circle_badge(slide, x + 0.26, y + 0.26, 0.54, num, bg=C_BLACK, fg=C_WHITE, font_size=11.5)
        add_textbox(slide, x + 0.94, y + 0.34, cw - 1.15, 0.38, heading, size=13.5, color=C_BLACK, bold=True)
        add_textbox(slide, x + 0.26, y + 0.98, cw - 0.52, 1.25, body, size=10.5, color=C_MID_GRAY)


def s03_architecture_layer_swap(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header_footer(slide, 3, "Mimari: yalnızca depolama katmanı değişti",
                      "Kontrol sorusu: Veritabanı değiştiğinde Controller, Service ve Model katmanlarında tek satır iş kuralı bozulmadı")

    col_w = 5.55
    lx = MARGIN_X
    rx = MARGIN_X + col_w + 0.93

    add_textbox(slide, lx, 1.46, col_w, 0.34, "Aşama 2 (JSON)", size=14.0, color=C_BLACK, bold=True)
    add_textbox(slide, rx, 1.46, col_w, 0.34, "Aşama 3 (MySQL / MariaDB)", size=14.0, color=C_BLACK, bold=True)

    # Dashed frame around unchanged upper 3 layers
    add_rect(slide, lx - 0.14, 1.88, CONTENT_W + 0.28, 2.86, None, border_color=C_DARK_GRAY, border_pt=1.2, rounded=True, radius=0.04, dashed=True)

    shared_layers = [
        "Ekranlar ve Kontrolcüler (Ana Sayfa, Giriş, Sipariş, API)",
        "Servisler (Sipariş, Durum Makinesi, Haversine, Platform)",
        "5 Veri Deposu Arayüzü (Sipariş, Kullanıcı, Kurye, Restoran, Platform)",
    ]
    ly = 2.02
    for idx, label in enumerate(shared_layers):
        add_rect(slide, lx, ly, col_w, 0.64, C_SURFACE, rounded=True, radius=0.10)
        add_textbox(slide, lx + 0.12, ly + 0.14, col_w - 0.24, 0.38, label, size=10.5, color=C_BLACK, align=PP_ALIGN.CENTER, v_anchor=MSO_ANCHOR.MIDDLE)
        add_rect(slide, rx, ly, col_w, 0.64, C_SURFACE, rounded=True, radius=0.10)
        add_textbox(slide, rx + 0.12, ly + 0.14, col_w - 0.24, 0.38, label, size=10.5, color=C_BLACK, align=PP_ALIGN.CENTER, v_anchor=MSO_ANCHOR.MIDDLE)
        if idx < 2:
            add_textbox(slide, lx, ly + 0.63, col_w, 0.26, "↓", size=11, color=C_MUTED, align=PP_ALIGN.CENTER)
            add_textbox(slide, rx, ly + 0.63, col_w, 0.26, "↓", size=11, color=C_MUTED, align=PP_ALIGN.CENTER)
        ly += 0.90

    # Arrows crossing dashed boundary
    add_textbox(slide, lx, 4.74, col_w, 0.28, "↓", size=12, color=C_DARK_GRAY, bold=True, align=PP_ALIGN.CENTER)
    add_textbox(slide, rx, 4.74, col_w, 0.28, "↓", size=12, color=C_BLACK, bold=True, align=PP_ALIGN.CENTER)

    # Bottom changed storage layers
    add_rect(slide, lx, 5.02, col_w, 0.66, C_SURFACE_ALT, rounded=True, radius=0.10)
    add_textbox(slide, lx, 5.14, col_w, 0.42, "JSON Veri Depoları (5 somut sınıf)", size=11.0, color=C_CHARCOAL, bold=True, align=PP_ALIGN.CENTER, v_anchor=MSO_ANCHOR.MIDDLE)
    add_rect(slide, lx, 5.84, col_w, 0.66, C_SURFACE_ALT, rounded=True, radius=0.10)
    add_textbox(slide, lx, 5.96, col_w, 0.42, "Dosya Kilidi (flock + geçici .tmp)  →  storage/*.json", size=10.5, color=C_MID_GRAY, align=PP_ALIGN.CENTER, v_anchor=MSO_ANCHOR.MIDDLE)

    add_rect(slide, rx, 5.02, col_w, 0.66, C_BLACK, rounded=True, radius=0.10)
    add_textbox(slide, rx, 5.14, col_w, 0.42, "MySQL PDO Veri Depoları (5 somut sınıf)", size=11.0, color=C_WHITE, bold=True, align=PP_ALIGN.CENTER, v_anchor=MSO_ANCHOR.MIDDLE)
    add_rect(slide, rx, 5.84, col_w, 0.66, C_CHARCOAL, rounded=True, radius=0.10)
    add_textbox(slide, rx, 5.96, col_w, 0.42, "Depo Fabrikası (.env seçimi)  →  PDO Veritabanı Bağlantısı", size=10.5, color=C_OFF_WHITE, bold=True, align=PP_ALIGN.CENTER, v_anchor=MSO_ANCHOR.MIDDLE)

    add_textbox(slide, lx + col_w, 5.96, 0.93, 0.40, "→", size=18.0, color=C_BLACK, bold=True, align=PP_ALIGN.CENTER)
    add_textbox(slide, MARGIN_X, 6.60, CONTENT_W, 0.28,
                "Kesikli çerçeve: değişmeyen katmanlar  ·  .env yoksa sistem otomatik JSON yedeğiyle çalışmaya devam eder",
                size=9.5, color=C_MUTED, italic=True, align=PP_ALIGN.CENTER)


def s04_er_old_vs_new(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header_footer(slide, 4, "ER diyagramı: eski ve yeni hâli arasındaki farklar",
                      "Asgari 7 çekirdek tablodan platform özellikli ve performans indeksli 11 tablolu InnoDB yapısına evrim")

    # Left: Old (Aşama 1-2)
    add_rect(slide, MARGIN_X, 1.52, 5.60, 5.18, C_SURFACE, border_color=C_BORDER, rounded=True, radius=0.05)
    add_pill(slide, MARGIN_X + 0.24, 1.74, 2.35, 0.34, "ESKİ HALİ · AŞAMA 1–2", bg=C_DARK_GRAY, fg=C_WHITE, size=9.0)
    add_textbox(slide, MARGIN_X + 0.24, 2.22, 5.10, 0.38, "7 Temel Varlık / JSON Dosyası", size=15.0, color=C_BLACK, bold=True)
    tb1 = add_textbox(slide, MARGIN_X + 0.24, 2.72, 5.10, 3.80)
    tf1 = tb1.text_frame
    add_bullet(tf1, "7 çekirdek tablo:", "Kullanıcılar, Restoranlar, Menü Ürünleri, Kuryeler, Siparişler, Sipariş Kalemleri ve Durum Tarihçesi.", C_BLACK, C_MID_GRAY, 10.2, 8, first=True)
    add_bullet(tf1, "Konum modeli:", "Başlangıçta yalnız 2D ızgara (x, y); sabit Kadıköy enlem/boylam kolonları yoktu.", C_BLACK, C_MID_GRAY, 10.2, 8)
    add_bullet(tf1, "Tek teslimat modu:", "Yalnızca kurye teslimatı vardı; Gel-Al (takeaway) alanı ayrılmamıştı.", C_BLACK, C_MID_GRAY, 10.2, 8)
    add_bullet(tf1, "Platform verileri:", "Yorum, sohbet, çoklu adres ve cüzdan bakiyesi ilişkisel tablo değil; istemci/düz JSON'daydı.", C_BLACK, C_MID_GRAY, 10.2, 8)
    add_bullet(tf1, "Sürüm ve indeks:", "Artımlı geçiş kaydı (schema_migrations) ve raporlama bileşik indeksleri bulunmuyordu.", C_BLACK, C_MID_GRAY, 10.2, 0)

    # Center arrow
    add_textbox(slide, MARGIN_X + 5.62, 3.82, 0.78, 0.50, "→", size=28, color=C_BLACK, bold=True, align=PP_ALIGN.CENTER)

    # Right: New (Aşama 3 Final)
    rx = MARGIN_X + 6.42
    add_rect(slide, rx, 1.52, 5.61, 5.18, C_BLACK, rounded=True, radius=0.05)
    add_pill(slide, rx + 0.24, 1.74, 2.65, 0.34, "YENİ HALİ · AŞAMA 3 FİNAL", bg=C_WHITE, fg=C_BLACK, size=9.0)
    add_textbox(slide, rx + 0.24, 2.22, 5.12, 0.38, "11 Tablo + Sürüm Takip Tablosu", size=15.0, color=C_WHITE, bold=True)
    tb2 = add_textbox(slide, rx + 0.24, 2.72, 5.12, 3.80)
    tf2 = tb2.text_frame
    add_bullet(tf2, "+4 yeni platform tablosu:", "Değerlendirmeler, Sipariş Mesajları, Kayıtlı Adresler ve Cüzdan Bakiyesi (Geçiş 002).", C_WHITE, C_OFF_WHITE, 10.2, 8, first=True)
    add_bullet(tf2, "Haversine GPS + Izgara:", "Enlem / boylam DECIMAL(9,6) ve mahalle kolonlarıyla R=6371 km küresel mesafe hesabı.", C_WHITE, C_OFF_WHITE, 10.2, 8)
    add_bullet(tf2, "Yeni iş alanları:", "Teslimat modu (kurye/gel-al), şube açık/kapalı, ürün kategorisi/görseli ve aktör etiketi.", C_WHITE, C_OFF_WHITE, 10.2, 8)
    add_bullet(tf2, "Bileşik indeksler (Geçiş 003):", "Restoran+tarih, teslimat modu, restoran+yorum tarihi ve kurye durum+iş yükü indeksleri.", C_WHITE, C_OFF_WHITE, 10.2, 8)
    add_bullet(tf2, "Sıkı kısıtlar:", "Tekil değerlendirme (sipariş+müşteri), bağlı sil / boş bırak kuralları ve doğrulanmış Bcrypt hash123.", C_WHITE, C_OFF_WHITE, 10.2, 0)


def generate_er_diagram_png(out_path: Path) -> Path:
    """11 tablolu Cravelo ER diyagramını gerçek ilişki çizgileri ve kardinalite etiketleriyle çizer."""
    W, H = 2400, 1140
    img = Image.new("RGB", (W, H), (255, 255, 255))
    draw = ImageDraw.Draw(img)

    def load_font(names, size):
        for n in names:
            for base in [Path("C:/Windows/Fonts"), Path(".")]:
                p = base / n
                if p.exists():
                    try:
                        return ImageFont.truetype(str(p), size)
                    except Exception:
                        pass
        return ImageFont.load_default()

    f_hdr = load_font(["segoeuib.ttf", "arialbd.ttf", "consolab.ttf"], 22)
    f_col = load_font(["segoeui.ttf", "arial.ttf", "consola.ttf"], 18)
    f_col_b = load_font(["segoeuib.ttf", "arialbd.ttf", "consolab.ttf"], 18)
    f_lbl = load_font(["segoeuib.ttf", "arialbd.ttf"], 16)
    f_leg = load_font(["segoeui.ttf", "arial.ttf"], 17)

    BLACK = (17, 19, 24)
    CHARCOAL = (45, 52, 64)
    GRAY = (92, 102, 118)
    LINE_DARK = (31, 36, 45)
    LINE_MID = (107, 114, 128)
    SURFACE = (244, 245, 247)
    BORDER = (180, 188, 200)
    WHITE = (255, 255, 255)

    # Tablo kutuları: (x, y, w, h, header_color, title, columns)
    boxes = {
        "users": (110, 68, 450, 265, BLACK, "Kullanıcılar (users)", [
            ("PK", "Kimlik (id)"),
            ("UK", "Kullanıcı Adı (username)"),
            ("UK", "E-Posta (email)"),
            ("",   "Parola Özeti (Bcrypt)"),
            ("",   "Ad Soyad · Telefon"),
            ("",   "Rol (4 Rol) · Kayıt Tarihi"),
        ]),
        "restaurants": (690, 68, 455, 265, BLACK, "Restoranlar (restaurants)", [
            ("PK", "Kimlik (id)"),
            ("FK", "Sahip Kullanıcı (user_id)"),
            ("",   "Restoran Adı"),
            ("",   "Izgara Konumu (X, Y)"),
            ("",   "Enlem / Boylam (GPS)"),
            ("",   "Mahalle · Şube Açık mı"),
        ]),
        "menu_items": (1275, 68, 455, 265, BLACK, "Menü Ürünleri (menu_items)", [
            ("PK", "Kimlik (id)"),
            ("FK", "Restoran (restaurant_id)"),
            ("",   "Ürün Adı · Açıklama"),
            ("",   "Fiyat — DECIMAL(10,2)"),
            ("",   "Kategori · Görsel Yolu"),
            ("",   "Stok Mevcut mu"),
        ]),
        "couriers": (1860, 68, 465, 265, BLACK, "Kuryeler (couriers)", [
            ("PK", "Kimlik (id)"),
            ("FK", "Kullanıcı (UK · boş olabilir)"),
            ("",   "Kurye Adı · Araç Tipi"),
            ("",   "Anlık Konum (X, Y)"),
            ("",   "Enlem / Boylam (GPS)"),
            ("",   "Aktif Paket · Vardiya Durumu"),
        ]),
        "orders": (110, 465, 450, 285, BLACK, "Siparişler (orders)", [
            ("PK", "Kimlik (id)"),
            ("FK", "Müşteri (customer_id)"),
            ("FK", "Restoran (restaurant_id)"),
            ("FK", "Kurye (boş olabilir)"),
            ("",   "Durum (6) · Teslimat Modu"),
            ("",   "Toplam Tutar — DEC(10,2)"),
            ("",   "Teslimat Konumu · Tahmini Süre"),
        ]),
        "order_items": (690, 465, 455, 285, BLACK, "Sipariş Kalemleri (order_items · N:M)", [
            ("PK", "Kimlik (id)"),
            ("FK", "Sipariş (order_id)"),
            ("FK", "Menü Ürünü (menu_item_id)"),
            ("",   "Ürün Adı (Anlık Görüntü)"),
            ("",   "Adet (Pozitif Tam Sayı)"),
            ("",   "Birim Fiyat — DEC(10,2)"),
            ("",   "Ara Toplam — DEC(10,2)"),
        ]),
        "order_status_log": (1275, 465, 455, 285, BLACK, "Durum Tarihçesi (order_status_log)", [
            ("PK", "Kimlik (id)"),
            ("FK", "Sipariş (boş olabilir)"),
            ("",   "Önceki Durum"),
            ("",   "Yeni Durum / Sistem Eylemi"),
            ("FK", "Değiştiren (boş olabilir)"),
            ("",   "Aktör Etiketi"),
            ("",   "Açıklama · İşlem Zamanı"),
        ]),
        "reviews": (1860, 465, 465, 285, CHARCOAL, "Değerlendirmeler (reviews)", [
            ("PK", "Kimlik (id)"),
            ("FK", "Sipariş? · Restoran · Müşteri"),
            ("UK", "Tekil (Sipariş + Müşteri)"),
            ("",   "Lezzet / Hız / Servis (1–5)"),
            ("",   "Ortalama Puan — DEC(3,2)"),
            ("",   "Etiketler (JSON)"),
            ("",   "Müşteri Yorumu"),
        ]),
        "user_wallets": (110, 885, 450, 175, CHARCOAL, "Cüzdan Bakiyesi (user_wallets · 1:1)", [
            ("PK", "Kullanıcı Kimliği [FK]"),
            ("",   "Cravelo Puan Bakiyesi (145)"),
            ("",   "Son Güncelleme Tarihi"),
        ]),
        "user_addresses": (690, 885, 455, 175, CHARCOAL, "Kayıtlı Adresler (user_addresses)", [
            ("PK", "Kimlik (id)"),
            ("FK", "Kullanıcı (user_id)"),
            ("",   "Başlık · Adres · Varsayılan mı"),
        ]),
        "order_messages": (1275, 885, 455, 175, CHARCOAL, "Sipariş Mesajları (order_messages)", [
            ("PK", "Kimlik (id)"),
            ("FK", "Sipariş · Gönderen Kullanıcı"),
            ("",   "Gönderen Rol / Ad · Mesaj Metni"),
        ]),
    }

    def draw_poly_arrow(pts, color=LINE_DARK, width=3, dashed=False, label=None, lbl_pos=None):
        for i in range(len(pts) - 1):
            x1, y1 = pts[i]
            x2, y2 = pts[i + 1]
            if not dashed:
                draw.line([(x1, y1), (x2, y2)], fill=color, width=width)
            else:
                dist = ((x2 - x1) ** 2 + (y2 - y1) ** 2) ** 0.5
                steps = max(1, int(dist / 16))
                for s in range(0, steps, 2):
                    t0 = s / steps
                    t1 = min(1.0, (s + 1) / steps)
                    draw.line([(x1 + (x2 - x1) * t0, y1 + (y2 - y1) * t0),
                               (x1 + (x2 - x1) * t1, y1 + (y2 - y1) * t1)], fill=color, width=width)
        # Arrowhead at final segment
        x1, y1 = pts[-2]
        x2, y2 = pts[-1]
        dx, dy = x2 - x1, y2 - y1
        ln = max(1.0, (dx * dx + dy * dy) ** 0.5)
        ux, uy = dx / ln, dy / ln
        px, py = -uy, ux
        sz = 12
        tip = (x2, y2)
        p1 = (x2 - ux * sz + px * (sz * 0.55), y2 - uy * sz + py * (sz * 0.55))
        p2 = (x2 - ux * sz - px * (sz * 0.55), y2 - uy * sz - py * (sz * 0.55))
        draw.polygon([tip, p1, p2], fill=color)

        if label and lbl_pos:
            lx, ly = lbl_pos
            bb = draw.textbbox((0, 0), label, font=f_lbl)
            tw, th = bb[2] - bb[0], bb[3] - bb[1]
            pad_x, pad_y = 8, 4
            draw.rounded_rectangle([lx - tw / 2 - pad_x, ly - th / 2 - pad_y,
                                    lx + tw / 2 + pad_x, ly + th / 2 + pad_y],
                                   radius=6, fill=WHITE, outline=color, width=2)
            draw.text((lx - tw / 2, ly - th / 2 - 2), label, fill=color, font=f_lbl)

    # ------------------------------------------------------------------
    # İLİŞKİ ÇİZGİLERİ (Koridorlardan çakışmasız yönlendirme)
    # ------------------------------------------------------------------
    # 1. users (1) -> restaurants (0..N) [yatay]
    draw_poly_arrow([(560, 190), (690, 190)], color=LINE_DARK, label="1 : N", lbl_pos=(625, 190))

    # 2. restaurants (1) -> menu_items (0..N) [yatay]
    draw_poly_arrow([(1145, 190), (1275, 190)], color=LINE_DARK, label="1 : N", lbl_pos=(1210, 190))

    # 3. users (1) -> couriers (0..1) [üst koridor y=28]
    draw_poly_arrow([(335, 68), (335, 28), (2090, 28), (2090, 68)], color=LINE_MID, dashed=True,
                    label="1 : 0..1  (Silinirse Boş)", lbl_pos=(1210, 28))

    # 4. users (1) -> orders (0..N) [dikey]
    draw_poly_arrow([(265, 333), (265, 465)], color=LINE_DARK, label="1 : N", lbl_pos=(265, 398))

    # 5. restaurants (1) -> orders (0..N) [ara koridor y=375]
    draw_poly_arrow([(815, 333), (815, 375), (435, 375), (435, 465)], color=LINE_DARK,
                    label="1 : N (Restoran)", lbl_pos=(625, 375))

    # 6. couriers (1) -> orders (0..N) [ara koridor y=418]
    draw_poly_arrow([(2015, 333), (2015, 418), (505, 418), (505, 465)], color=LINE_MID, dashed=True,
                    label="1 : 0..N  (Kurye · Gel-Al Boş)", lbl_pos=(1525, 418))

    # 7. orders (1) -> order_items (1..N) [yatay]
    draw_poly_arrow([(560, 605), (690, 605)], color=LINE_DARK, label="1 : N", lbl_pos=(625, 605))

    # 8. menu_items (1) -> order_items (0..N) [koridor y=396]
    draw_poly_arrow([(1395, 333), (1395, 396), (960, 396), (960, 465)], color=LINE_DARK,
                    label="1 : N (Ara Tablo N:M)", lbl_pos=(1175, 396))

    # 9. orders (1) -> order_status_log (0..N) [alt koridor y=792]
    draw_poly_arrow([(375, 750), (375, 792), (1440, 792), (1440, 750)], color=LINE_DARK,
                    label="1 : N  (Durum Tarihçesi)", lbl_pos=(915, 792))

    # 10. orders (1) -> reviews (0..1) [alt koridor y=832]
    draw_poly_arrow([(455, 750), (455, 832), (2020, 832), (2020, 750)], color=LINE_MID, dashed=True,
                    label="1 : 0..1  (Tekil Değerlendirme)", lbl_pos=(1785, 832))

    # 11. restaurants (1) -> reviews (0..N) [sağ-ara y=362]
    draw_poly_arrow([(1025, 333), (1025, 362), (2185, 362), (2185, 465)], color=LINE_MID,
                    label="1 : N (Yorumlar)", lbl_pos=(1755, 362))

    # 12. orders (1) -> order_messages (0..N) [alt koridor y=858]
    draw_poly_arrow([(510, 750), (510, 858), (1500, 858), (1500, 885)], color=LINE_DARK,
                    label="1 : N (Sohbet)", lbl_pos=(1180, 858))

    # 13. users (1) -> user_wallets (1:1) [sol dış koridor x=48]
    draw_poly_arrow([(110, 225), (48, 225), (48, 972), (110, 972)], color=LINE_DARK,
                    label="1 : 1", lbl_pos=(48, 600))

    # 14. users (1) -> user_addresses (0..N) [sol iç koridor x=82 -> y=1092]
    draw_poly_arrow([(110, 275), (82, 275), (82, 1092), (915, 1092), (915, 1060)], color=LINE_MID,
                    label="Kullanıcılar 1 : N Adresler  (+ Yorumlar, Mesajlar, Tarihçe)", lbl_pos=(565, 1092))

    # ------------------------------------------------------------------
    # TABLO KUTULARI (Çizgilerin üstüne temiz yerleşir)
    # ------------------------------------------------------------------
    for name, (x, y, w, h, hcol, title, cols) in boxes.items():
        # Subtle shadow
        draw.rounded_rectangle([x + 4, y + 5, x + w + 4, y + h + 5], radius=12, fill=(230, 233, 238))
        # Card body
        draw.rounded_rectangle([x, y, x + w, y + h], radius=12, fill=WHITE, outline=CHARCOAL, width=2)
        # Header bar
        draw.rounded_rectangle([x, y, x + w, y + 44], radius=12, fill=hcol)
        draw.rectangle([x, y + 26, x + w, y + 44], fill=hcol)
        draw.text((x + 16, y + 10), title, fill=WHITE, font=f_hdr)

        cy = y + 56
        for tag, col_txt in cols:
            if tag:
                draw.text((x + 16, cy), tag, fill=BLACK, font=f_col_b)
                draw.text((x + 56, cy), col_txt, fill=BLACK, font=f_col_b)
            else:
                draw.text((x + 56, cy), col_txt, fill=GRAY, font=f_col)
            cy += 31

    # Sağ alt: Lejant & Silme Kuralları Kutusu
    lx, ly, lw, lh = 1860, 885, 465, 175
    draw.rounded_rectangle([lx, ly, lx + lw, ly + lh], radius=12, fill=SURFACE, outline=BORDER, width=2)
    draw.text((lx + 18, ly + 14), "İlişki & Silme Kuralları Özeti", fill=BLACK, font=f_lbl)
    draw.line([(lx + 18, ly + 59), (lx + 62, ly + 59)], fill=LINE_DARK, width=3)
    draw.text((lx + 72, ly + 48), "Zorunlu Bağ (Boş Olamaz / CASCADE)", fill=CHARCOAL, font=f_leg)
    for dx in range(0, 44, 12):
        draw.line([(lx + 18 + dx, ly + 88), (lx + 18 + min(dx + 7, 44), ly + 88)], fill=LINE_MID, width=3)
    draw.text((lx + 72, ly + 77), "Opsiyonel Bağ (Boş Olabilir / SET NULL)", fill=CHARCOAL, font=f_leg)
    draw.text((lx + 18, ly + 106), "1:1 Cüzdan · N:M Sipariş Kalemleri · 1:N Diğerleri", fill=CHARCOAL, font=f_leg)
    draw.text((lx + 18, ly + 135), "+ schema_migrations (001..003 sürüm takibi)", fill=CHARCOAL, font=f_leg)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(str(out_path), format="PNG", optimize=True)
    return out_path


def s05_er_visual_schema(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header_footer(slide, 5, "Güncel 11 tablolu ER diyagramı ve tablo ilişkileri",
                      "database/schema.sql ile birebir uyumlu 11 InnoDB tablosu, yabancı anahtar bağlantıları ve kardinaliteler")
    er_img = generate_er_diagram_png(ER_DIAGRAM_PATH)
    add_fitted_image(slide, er_img, MARGIN_X - 0.15, 1.34, CONTENT_W + 0.30, 5.54)


def s06_table_purposes(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header_footer(slide, 6, "Tablolar ne işe yarar? (11 tablo özeti)")

    headers = ["Tablo (Türkçe / SQL)", "İlişki / Kısıt", "Sistemdeki Görevi"]
    rows = [
        ["Kullanıcılar (users)", "Birincil Anahtar · Tekil kullanıcı adı/e-posta · 4 Rol", "4 rolün (müşteri, restoran, kurye, yönetici) kimlik ve Bcrypt parola kaydı."],
        ["Restoranlar (restaurants)", "Yabancı Anahtar: kullanıcı (Bağlı Sil) · açık mı", "7 Kadıköy şubesi, sabit enlem/boylam koordinatları ve şube açık/kapalı durumu."],
        ["Menü Ürünleri (menu_items)", "Yabancı Anahtar: restoran (Bağlı Sil) · DECIMAL", "27+ menü ürünü, kategori, görsel yolu ve mutfak anlık stok (tükendi/mevcut) bilgisi."],
        ["Kuryeler (couriers)", "Yabancı Anahtar: kullanıcı Tekil (Boş Bırak) · 3 Durum", "Kurye filosu, araç tipi, konum, vardiya ve Haversine için aktif iş yükü sayacı."],
        ["Siparişler (orders)", "Müşteri, Restoran, opsiyonel Kurye (Boş Bırak)", "Sipariş yaşam döngüsü (6 durum), teslimat modu (kurye/gel-al) ve nihai tutar."],
        ["Sipariş Kalemleri (order_items)", "Sipariş (Bağlı Sil), Menü Ürünü (Silmeyi Engelle)", "N-M sipariş-ürün kalemleri; sipariş anındaki ad ve birim fiyat anlık görüntüsü."],
        ["Durum Tarihçesi (order_status_log)", "Sipariş? (Bağlı Sil), Değiştiren? (Boş Bırak)", "Her durum değişikliği ve yönetici/sistem eylemi için zaman damgalı denetim günlüğü."],
        ["Değerlendirmeler (reviews)", "Tekil (Sipariş + Müşteri) · Etiketler (JSON)", "Teslim edilmiş siparişlere 3 kırılımlı puanlama; mükerrer puanı veritabanında önler."],
        ["Sipariş Mesajları (order_messages)", "Sipariş ve Gönderen (Bağlı Sil) · Tarih İndeksi", "Müşteri ↔ Kurye / Restoran çift yönlü, yetki korumalı teslimat sohbet kayıtları."],
        ["Kayıtlı Adresler (user_addresses)", "Kullanıcı (Bağlı Sil) · Varsayılan bayrağı", "Müşterinin birden fazla kayıtlı teslimat adresi (Ev, İş, Sahil) ve varsayılan seçimi."],
        ["Cüzdan Bakiyesi (user_wallets)", "Bire-bir (1:1) Kullanıcı Anahtarı · Pozitif Puan", "Cravelo Puan & Cüzdan bakiyesi (+25 yorum ödülü, yükleme, sipariş puan düşümü)."],
    ]
    add_table(slide, MARGIN_X, 1.32, CONTENT_W, 5.50, headers, rows, [2.75, 3.45, 5.83], font_size=8.4)


def s07_schema_decisions(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header_footer(slide, 7, "Şema kararları ve neden böyle ayırdık?",
                      "3NF uyumu, tablo ayrım gerekçeleri ve tarihsel mali tutarlılık için kontrollü alan tekrarı")

    decisions = [
        ("M", "Depolama motoru ve karakter",
         "InnoDB: İşlem (transaction) desteği, satır düzeyinde kilitleme ve yabancı anahtar zorunluluğu.\nutf8mb4: Türkçe karakterler ve emoji desteği."),
        ("A", "Neden bu tabloları ayırdık?",
         "Cüzdan sık güncellenir, Kullanıcılar seyrek değişir (kilit çekişmesi azalır). Kayıtlı Adresler 1:N (1NF), Kuryeler yalnız kurye öznitelikleri taşır (boş sütun yığını önlenir)."),
        ("S", "Belli alanlar neden tekrar tutulur?",
         "Sipariş Kalemleri birim fiyat & ürün adı: Yarın menüye zam gelirse eski sipariş fişi bozulmamalıdır (İşlem Anı Görüntüsü). Aktör/gönderen adı geçmiş kayıt okunabilirliğini korur."),
        ("B", "Boş (NULL) kalabilen alanlar",
         "Sipariş kuryesi: Gel-Al veya kurye beklerken boş.\nKurye kullanıcısı: Hesapsız filo kuryesi.\nDurum tarihçesi siparişi: Sistem geneli kayıtlar."),
        ("K", "Kısıtlar ve silme kuralları",
         "Bağlı Sil (CASCADE: restoran→menü, sipariş→kalem), Boş Bırak (SET NULL: kurye silinse de sipariş korunur), Silmeyi Engelle (RESTRICT: siparişli menü ürünü), Tekil Puanlama."),
        ("T", "Veri türleri",
         "Parasal tüm alanlar DECIMAL(10,2) (ondalık yuvarlama hatasını önler), sabit durumlar ENUM, etiket listesi JSON, adet ve puanlar negatif olamayan pozitif tam sayı."),
    ]
    cw, ch = 3.80, 2.42
    gap_x, gap_y = 0.315, 0.30
    for idx, (ico, title, desc) in enumerate(decisions):
        r, c = divmod(idx, 3)
        x = MARGIN_X + c * (cw + gap_x)
        y = 1.50 + r * (ch + gap_y)
        add_rect(slide, x, y, cw, ch, C_SURFACE, rounded=True, radius=0.06)
        add_circle_badge(slide, x + 0.22, y + 0.22, 0.46, ico, bg=C_BLACK if idx != 2 else C_DARK_GRAY, fg=C_WHITE, font_size=11.0)
        add_textbox(slide, x + 0.80, y + 0.27, cw - 0.96, 0.36, title, size=11.8, color=C_BLACK, bold=True)
        add_textbox(slide, x + 0.22, y + 0.82, cw - 0.44, 1.48, desc, size=9.6, color=C_MID_GRAY)


def s08_joins_grouping_constraints(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header_footer(slide, 8, "JOIN, toplama / gruplama ve indeksler: neden gerekli?",
                      "3NF ile ayrılan veriyi N+1 sorgusu üretmeden birleştirmek ve indeks dostu raporlama")

    add_code_panel(slide, MARGIN_X, 1.48, 6.25, 2.66, "Sipariş Detay Birleştirme (getOrderWithDetails) — 4 Tablo JOIN", [
        "SELECT o.id, o.status, o.total_amount, o.created_at,",
        "       u.full_name AS customer_name, r.name AS restaurant_name,",
        "       c.name AS courier_name",
        "FROM orders o",
        "INNER JOIN users u       ON u.id = o.customer_id",
        "INNER JOIN restaurants r ON r.id = o.restaurant_id",
        "LEFT  JOIN couriers c    ON c.id = o.courier_id",
        "WHERE o.id = :id LIMIT 1;",
    ], dark=True)

    add_code_panel(slide, MARGIN_X, 4.30, 6.25, 2.48, "Günlük Ciro Toplama (getDailyReport) ve Geçiş 003 İndeksleri", [
        "SELECT COUNT(*) AS total_orders,",
        "       COALESCE(SUM(total_amount), 0) AS total_revenue",
        "FROM orders",
        "WHERE restaurant_id = :rid AND status <> 'iptal'",
        "  AND created_at >= :day_start AND created_at < :day_end;",
        "-- İndeksler: idx_orders_rest_date(restaurant_id, created_at)",
        "-- idx_orders_mode, idx_reviews_rest_created, idx_couriers_status_load",
    ], dark=False)

    rx = MARGIN_X + 6.52
    add_rect(slide, rx, 1.48, 5.51, 5.30, C_SURFACE, border_color=C_BORDER, rounded=True, radius=0.05)
    add_textbox(slide, rx + 0.26, 1.70, 5.00, 0.36, "Neden bu SQL komutlarına ihtiyacımız var?", size=13.5, color=C_BLACK, bold=True)
    tb = add_textbox(slide, rx + 0.26, 2.18, 5.00, 4.44)
    tf = tb.text_frame
    add_bullet(tf, "N+1 tekrarlı sorguyu önlemek (JOIN):",
               "50 siparişi döngüde ayrı sorgularla çekmek 150+ sorgu üretir; JOIN + IN (...) bunu 2 sorguya indirir.",
               C_BLACK, C_MID_GRAY, 9.8, 8, first=True)
    add_bullet(tf, "İç Birleştirme (INNER) vs. Sol Birleştirme (LEFT):",
               "Müşteri ve restoran her siparişte zorunludur (INNER); Gel-Al veya kurye bekleyen siparişlerde kurye boş olabildiği için LEFT JOIN şarttır.",
               C_BLACK, C_MID_GRAY, 9.8, 8)
    add_bullet(tf, "DATE() yerine yarı-açık tarih aralığı:",
               "DATE(created_at) sütunu sardığı için indeksi bozar (Tam Tablo Taraması). >= ve < aralığı bileşik indeksi doğrudan kullanır.",
               C_BLACK, C_MID_GRAY, 9.8, 8)
    add_bullet(tf, "COALESCE(SUM, 0) & Çok Boyutlu Gruplama:",
               "Sipariş yoksa SUM() boş (NULL) döner; COALESCE 0 garantisi verir. Yönetici analitiğinde restoran, durum ve teslimat modu kırılımları gruplanır.",
               C_BLACK, C_MID_GRAY, 9.8, 0)


def s09_setup_and_seed(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header_footer(slide, 9, "Kurulum ve örnek veri")

    # Left: 4 numbered steps (reference Slide 7 layout)
    steps = [
        ("1", "database/migrations/001..003", "11 tabloyu, kısıtları ve performans indekslerini sıralı oluşturur"),
        ("2", "php bin/migrate.php", "Veritabanını açar, sürüm tablosuyla yeni geçiş dosyalarını uygular"),
        ("3", "php bin/seed_db.php --fresh", "Tekrar çalıştırılabilir (idempotent) biçimde örnek veriyi yükler"),
        ("4", ".env ve otomatik yedek sürücü", "DB_DRIVER=mysql ile PDO bağlanır; .env yoksa storage/*.json devreye girer"),
    ]
    sy = 1.56
    for num, heading, desc in steps:
        add_circle_badge(slide, MARGIN_X, sy + 0.04, 0.56, num, bg=C_BLACK, fg=C_WHITE, font_size=13.0)
        add_textbox(slide, MARGIN_X + 0.76, sy, 4.95, 0.34, heading, size=13.0, color=C_BLACK, bold=True, font=FONT_MONO if "php " in heading or "/" in heading else FONT_BODY)
        add_textbox(slide, MARGIN_X + 0.76, sy + 0.36, 4.95, 0.54, desc, size=10.0, color=C_MID_GRAY)
        sy += 1.24

    # Right: 6 metric tiles (3x2) + dark connection box
    rx = MARGIN_X + 6.02
    metrics = [
        ("10", "kullanıcı\n(4 rol)", False),
        ("7", "restoran\n(Kadıköy)", False),
        ("27", "menü ürünü", False),
        ("4", "kurye\n(filo)", False),
        ("4", "örnek sipariş\n(+5 kalem)", False),
        ("11", "InnoDB tablo", True),
    ]
    mw, mh = 1.88, 1.46
    for idx, (val, lbl, is_dark) in enumerate(metrics):
        r, c = divmod(idx, 3)
        x = rx + c * (mw + 0.18)
        y = 1.52 + r * (mh + 0.18)
        add_rect(slide, x, y, mw, mh, C_BLACK if is_dark else C_SURFACE, rounded=True, radius=0.08)
        add_textbox(slide, x + 0.10, y + 0.20, mw - 0.20, 0.56, val, size=28.0, color=C_WHITE if is_dark else C_BLACK, bold=True, font=FONT_TITLE, align=PP_ALIGN.CENTER)
        add_textbox(slide, x + 0.10, y + 0.82, mw - 0.20, 0.50, lbl, size=9.8, color=C_OFF_WHITE if is_dark else C_MID_GRAY, align=PP_ALIGN.CENTER)

    # Dark connection note box
    add_rect(slide, rx, 4.84, 6.00, 1.82, C_BLACK, rounded=True, radius=0.06)
    tb = add_textbox(slide, rx + 0.28, 5.02, 5.44, 1.48)
    tf = tb.text_frame
    add_bullet(tf, "Yapılandırma:", ".env.example kopyalanır (DB_HOST, DB_PORT, DB_NAME, DB_USER, DB_PASS); gerçek şifre depoya girmez.", C_WHITE, C_OFF_WHITE, 10.0, 7, first=True, marker="")
    add_bullet(tf, "Örnek giriş (tüm 10 rol):", "admin_mustafa · ahmet_musteri · restoran_lezzet · kurye_ali  /  hash123", C_WHITE, C_OFF_WHITE, 10.0, 7, marker="")
    add_bullet(tf, "Komut satırı koruması:", "bin/migrate.php ve bin/seed_db.php tarayıcı erişimini PHP_SAPI kontrolüyle 403 reddeder.", RGBColor(0xB8, 0xBF, 0xCC), RGBColor(0x9C, 0xA3, 0xAF), 9.2, 0, marker="")


def s10_json_to_db_migration(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header_footer(slide, 10, "JSON'dan MySQL'e veri ve yapı dönüşümü",
                      "Aşama 2 dosya yapılarının 3NF ilişkisel şemaya ve MySQL veri tiplerine birebir eşlenmesi")

    # Top 3-box pipeline (purely structural data flow)
    boxes = [
        ("JSON", "storage/*.json", "Aşama 2 dosya tabanlı yapı\n(gömülü diziler ve dosya kilidi)"),
        ("3NF", "Normalizasyon & Tip Eşleme", "İç içe alanlar ayrıldı, kısıtlar\n(FK, UNIQUE, DECIMAL) tanımlandı"),
        ("VT", "11 InnoDB Tablo", "MySQL / MariaDB tek veri kaynağı\n(ACID işlem + satır kilidi)"),
    ]
    bw = 3.68
    bx = MARGIN_X
    for idx, (ico, title, desc) in enumerate(boxes):
        add_rect(slide, bx, 1.52, bw, 1.98, C_SURFACE, rounded=True, radius=0.06)
        add_circle_badge(slide, bx + bw / 2 - 0.30, 1.72, 0.60, ico, bg=C_BLACK if idx != 1 else C_DARK_GRAY, fg=C_WHITE, font_size=10.5)
        add_textbox(slide, bx + 0.14, 2.42, bw - 0.28, 0.32, title, size=11.5, color=C_BLACK, bold=True, align=PP_ALIGN.CENTER, font=FONT_MONO if idx == 0 else FONT_BODY)
        add_textbox(slide, bx + 0.14, 2.78, bw - 0.28, 0.58, desc, size=9.6, color=C_MID_GRAY, align=PP_ALIGN.CENTER)
        if idx < 2:
            add_textbox(slide, bx + bw + 0.02, 2.28, 0.45, 0.40, "→", size=18, color=C_BLACK, bold=True, align=PP_ALIGN.CENTER)
        bx += bw + 0.495

    # Bottom left: Conversion table
    add_textbox(slide, MARGIN_X, 3.82, 7.60, 0.32, "Veri ve yapı dönüşümleri (Aşama 2 JSON → Aşama 3 InnoDB)", size=12.0, color=C_BLACK, bold=True)
    headers = ["JSON Yapısı", "MySQL / MariaDB Karşılığı"]
    rows = [
        ["Doğru / Yanlış (şube açık, stok mevcut)", "Mantıksal 0/1 — TINYINT(1)"],
        ["orders.json içi ürün dizisi (items[])", "1:N Sipariş Kalemleri tablosu (order_items)"],
        ["Yorum etiket dizisi (tags[])", "Yerel JSON sütunu (tags_json)"],
        ["user_profiles.json (adres + puan birlikte)", "Kayıtlı Adresler (1:N) + Cüzdan Bakiyesi (1:1)"],
        ["Dosya içi sayaç ve dosya kilidi (flock)", "AUTO_INCREMENT + PDO İşlem / İyimser Kilit"],
    ]
    add_table(slide, MARGIN_X, 4.20, 7.80, 2.48, headers, rows, [3.95, 3.85], font_size=9.2)

    # Bottom right: Big highlight card (1:1 Data Parity)
    add_rect(slide, MARGIN_X + 8.08, 4.20, 3.95, 2.48, C_BLACK, rounded=True, radius=0.06)
    add_textbox(slide, MARGIN_X + 8.34, 4.44, 3.45, 0.72, "1 : 1", size=34.0, color=C_WHITE, bold=True, font=FONT_TITLE)
    add_textbox(slide, MARGIN_X + 8.34, 5.20, 3.45, 0.68,
                "Aşama 2 ve Aşama 3 başlangıç verisi birebir eşittir (10 kullanıcı, 7 restoran, 27 ürün, 4 kurye, 4 sipariş).",
                size=10.0, color=C_OFF_WHITE)
    add_textbox(slide, MARGIN_X + 8.34, 5.98, 3.45, 0.50,
                "Diğer 7 JSON dosyası (users, restaurants, menu_items, couriers, audit_logs, reviews, messages) birebir tablo oldu.",
                size=8.6, color=RGBColor(0x9C, 0xA3, 0xAF), italic=True)


def s10b_json_migration_details(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header_footer(slide, 11, "Geçişi nasıl uyguladık? (kod katmanı ve kurulum akışı)",
                      "İş kurallarına dokunmadan PDO deposuna geçiş, çift sürücü seçimi ve tekrarlanabilir veri yükleme")

    cols = [
        ("1", "5 arayüz & 5 PDO deposu", [
            ("5. arayüz çıkarıldı:", "4 çekirdek Repository arayüzünün yanına PlatformDataRepositoryInterface eklendi."),
            ("5 yeni PDO sınıfı:", "src/Repository/MySql/ altında Order, User, Courier, Restaurant ve PlatformData PDO sınıfları yazıldı."),
            ("Sıfır iş kuralı kırılması:", "Controller, OrderService, durum makinesi, Haversine ve Model katmanları tek satır bozulmadı."),
        ]),
        ("2", "Çift sürücü (RepositoryFactory)", [
            ("Ortam tabanlı seçim:", "DatabaseConfig ve DatabaseConnection (.env → DB_DRIVER=mysql) eklendi; gerçek şifre depoya girmez."),
            ("Otomatik JSON yedeği:", ".env yoksa veya DB_DRIVER=json ise sistem çökmeden storage/*.json + flock ile çalışmaya devam eder."),
            ("Canlı MySQL 8.0 CI:", "GitHub Actions her push'ta mysql:8.0 servisiyle PDO depolarını ve geçiş betiklerini doğrular."),
        ]),
        ("3", "Şema ve 1:1 veri yükleme", [
            ("Artımlı şema (migrate.php):", "Veritabanını açar, 001..003 SQL geçiş dosyalarını sırayla uygulayıp schema_migrations'a işler."),
            ("Neden ayrı json-tasi.php yok?:", "Tek seferlik aktarım yerine Aşama 2 bin/seed.php verisinin birebir 1:1 aynısını yükleyen bin/seed_db.php ve database/seed.sql yazıldı."),
            ("Tekrar çalıştırılabilir:", "ON DUPLICATE KEY UPDATE ve --fresh seçeneğiyle her değerlendirici ortamında aynı veri anında kurulur."),
        ]),
    ]

    cw = 3.84
    cx = MARGIN_X
    for num, heading, bullets in cols:
        add_rect(slide, cx, 1.40, cw, 3.84, C_SURFACE, border_color=C_BORDER, rounded=True, radius=0.05)
        add_circle_badge(slide, cx + 0.18, 1.56, 0.44, num, bg=C_BLACK, fg=C_WHITE, font_size=11.0)
        add_textbox(slide, cx + 0.72, 1.62, cw - 0.86, 0.34, heading, size=10.8, color=C_BLACK, bold=True)
        tb = add_textbox(slide, cx + 0.18, 2.12, cw - 0.36, 3.04)
        tf = tb.text_frame
        for idx, (lead, body) in enumerate(bullets):
            add_bullet(tf, lead, body, C_BLACK, C_MID_GRAY, size=8.8, space_after=6.0, first=(idx == 0))
        cx += cw + 0.255

    # Bottom dark "Tek Nefeste Özet" card
    add_rect(slide, MARGIN_X, 5.40, CONTENT_W, 1.06, C_BLACK, rounded=True, radius=0.06)
    add_pill(slide, MARGIN_X + 0.20, 5.56, 2.05, 0.30, "TEK NEFESTE ÖZET", bg=C_WHITE, fg=C_BLACK, size=8.2)
    add_textbox(slide, MARGIN_X + 2.40, 5.50, CONTENT_W - 2.60, 0.86,
                "Önce mevcut Repository arayüzlerini koruyarak 5 MySql*Repository PDO sınıfı ve RepositoryFactory yazdım; böylece Controller ve Service'lerdeki iş kuralları değişmedi. "
                "Ardından JSON'daki iç içe alanları 3NF'ye böldüm (Slayt 10), php bin/migrate.php ile 11 tabloyu kurup php bin/seed_db.php ile Aşama 2 verisinin birebir aynısını MySQL'e aktardım.",
                size=9.1, color=C_OFF_WHITE, v_anchor=MSO_ANCHOR.MIDDLE)


def s11_concurrency(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header_footer(slide, 11, "Eşzamanlılık ve tutarlılık",
                      "Aynı siparişe veya kuryeye eşzamanlı istek geldiğinde çakışma nasıl engelleniyor?")

    # Left vertical flow (mirroring reference Slide 9 in monochrome)
    flow = [
        ("İŞLEM BAŞLAT", "PDO işlemi (BEGIN) başlatılır — çoklu tablo adımları tek blokta yürür", C_BLACK, C_WHITE),
        ("KOŞULLU GÜNCELLE", "İyimser Kilitleme (WHERE status = :eski): yalnız beklenen durumdaysa günceller", C_CHARCOAL, C_WHITE),
        ("ATOMİK SAYAÇ (+1)", "Kurye iş yükü tek SQL cümlesinde artar; azaltımda 0'ın altına düşmez", C_DARK_GRAY, C_WHITE),
        ("TEKİLLİK & BAĞ", "Mükerrer değerlendirme (UNIQUE) ve yetim satırlar (FK) veritabanında kesilir", C_SURFACE_ALT, C_BLACK),
        ("ONAYLA / GERİ AL", "Hata olursa tüm adımlar geri alınır (ROLLBACK); JSON'da flock + .tmp + rename", C_BLACK, C_WHITE),
    ]
    fy = 1.54
    for idx, (pill_txt, desc, pbg, pfg) in enumerate(flow):
        add_rect(slide, MARGIN_X, fy, 2.85, 0.68, pbg, rounded=True, radius=0.14)
        add_textbox(slide, MARGIN_X + 0.08, fy + 0.14, 2.69, 0.40, pill_txt, size=10.5, color=pfg, bold=True, font=FONT_MONO, align=PP_ALIGN.CENTER, v_anchor=MSO_ANCHOR.MIDDLE)
        add_textbox(slide, MARGIN_X + 3.08, fy + 0.08, 3.65, 0.56, desc, size=9.8, color=C_MID_GRAY, v_anchor=MSO_ANCHOR.MIDDLE)
        if idx < len(flow) - 1:
            add_textbox(slide, MARGIN_X, fy + 0.67, 2.85, 0.30, "↓", size=11.0, color=C_MUTED, align=PP_ALIGN.CENTER)
        fy += 1.02

    # Right: Two big numerical proof cards (like reference Slide 9)
    rx = MARGIN_X + 7.05
    add_textbox(slide, rx, 1.54, 4.98, 0.34, "Ölçülmüş eşzamanlılık kanıtları", size=12.5, color=C_BLACK, bold=True)

    add_rect(slide, rx, 2.02, 4.98, 2.08, C_SURFACE, rounded=True, radius=0.06)
    add_textbox(slide, rx + 0.30, 2.22, 4.38, 0.68, "2 → 1", size=34.0, color=C_BLACK, bold=True, font=FONT_TITLE)
    add_textbox(slide, rx + 0.30, 2.98, 4.38, 0.96,
                "Aynı 'alindi' siparişine iki eşzamanlı geçiş (hazirlaniyor vs. iptal) geldiğinde yalnız ilki rowCount=1 alır; ikincisi 0 satırla reddedilir.",
                size=10.2, color=C_MID_GRAY)

    add_rect(slide, rx, 4.34, 4.98, 2.22, C_SURFACE, rounded=True, radius=0.06)
    add_textbox(slide, rx + 0.30, 4.54, 4.38, 0.68, "45–53 → 0", size=32.0, color=C_BLACK, bold=True, font=FONT_TITLE)
    add_textbox(slide, rx + 0.30, 5.30, 4.38, 1.10,
                "Okuyucu-yazıcı yarış testinde (TEST 4.5) korumasız okuyucu farklı koşumlarda 45–53 kez boş dosya okurken kilit korumalı okuma 0 hata verdi; 5 eşzamanlı iş parçacığı 50/50 artışı kayıpsız tamamladı.",
                size=10.0, color=C_MID_GRAY)


def s12_db_test_examples(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header_footer(slide, 12, "Veritabanı test senaryolarından 3 örnek",
                      "tests/Unit/PdoMySqlRepositoriesTest.php — Yerelde PDO SQLite :memory:, GitHub Actions'da canlı MySQL 8.0")

    cards = [
        ("01", "İşlem & Yabancı Anahtar Geri Alma",
         "testOrderRepositorySaveWithTransaction\nCommitsAndRollsBackOnError()",
         "1) Geçerli 2× Adana Dürüm siparişi onaylanır (commit).\n"
         "2) Var olmayan 999999 ürün kimliğiyle yabancı anahtar ihlali tetiklenir.\n\n"
         "Beklenen & Gerçekleşen:\nPDOException fırlatılır, geri alma (rollBack) çalışır, sipariş tablosunda yetim kayıt kalmaz (toplam = 1).",
         "assertCount(1, $orderRepo->findAll());\nassertFalse($pdo->inTransaction());"),
        ("02", "4 Tablo Birleştirme & Günlük Ciro",
         "testOrderRepositoryJoinQueriesAndDailyReport",
         "1) Aynı gün 1 geçerli (380 ₺) ve 1 iptal (190 ₺) sipariş kaydedilir.\n"
         "2) Sipariş detay birleştirme ve günlük ciro raporu çağrılır.\n\n"
         "Beklenen & Gerçekleşen:\nTek JOIN müşteri+restoran+kurye+kalem döner; rapor iptali dışlayarak 1 sipariş / 380.00 ₺ verir.",
         "assertSame(1, $rep['total_orders']);\nassertEqualsWithDelta(380.0, $rep['total_revenue'], 0.01);"),
        ("03", "Eşzamanlı Çift Geçiş Kilidi",
         "testUpdateStatusConditionalPrevents\nConcurrentDoubleTransition()",
         "1) 'alindi' durumundaki siparişe mutfak (hazirlaniyor) ve müşteri (iptal) aynı anda istek atar.\n\n"
         "Beklenen & Gerçekleşen:\nİlk geçiş başarılı (1 satır), ikinci geçiş başarısız (0 satır) döner; veritabanında son durum tutarlı biçimde 'hazirlaniyor' kalır.",
         "assertTrue($first); assertFalse($second);\nassertSame(OrderStatus::HAZIRLANIYOR, $o->status);"),
    ]
    cw = 3.82
    cx = MARGIN_X
    for num, heading, mname, desc, code in cards:
        add_rect(slide, cx, 1.48, cw, 5.18, C_SURFACE, border_color=C_BORDER, rounded=True, radius=0.05)
        add_circle_badge(slide, cx + 0.22, 1.68, 0.48, num, bg=C_BLACK, fg=C_WHITE, font_size=11.5)
        add_textbox(slide, cx + 0.82, 1.74, cw - 0.98, 0.36, heading, size=12.6, color=C_BLACK, bold=True)
        add_textbox(slide, cx + 0.22, 2.28, cw - 0.44, 0.46, mname, size=8.2, color=C_DARK_GRAY, bold=True, font=FONT_MONO)
        add_rect(slide, cx + 0.22, 2.78, cw - 0.44, 0.015, C_BORDER)
        add_textbox(slide, cx + 0.22, 2.92, cw - 0.44, 2.38, desc, size=10.2, color=C_MID_GRAY)
        add_rect(slide, cx + 0.20, 5.42, cw - 0.40, 1.04, C_BLACK, rounded=True, radius=0.08)
        add_textbox(slide, cx + 0.32, 5.56, cw - 0.64, 0.78, code, size=8.0, color=C_OFF_WHITE, font=FONT_MONO, v_anchor=MSO_ANCHOR.MIDDLE)
        cx += cw + 0.285


def s13_security_backup_flood(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header_footer(slide, 13, "Güvenlik, yedekleme, felaket kurtarma ve istek bombardımanı",
                      "Repoda gerçekten uygulanan önlemler ve üretim için açıkça tanımlanan sınırlar")

    # Left: 4 icon rows (reference Slide 10 style)
    items = [
        ("SQL", "Parametreli sorgular ve kimlik güvenliği",
         "PDO hazırlıklı sorgular (EMULATE_PREPARES = false); Bcrypt parola özeti, CSRF belirteci, yalnız POST çıkış, sahiplik kontrolü (IDOR) ve XSS kaçışlama."),
        ("YDK", "Yedekleme: yazılım her istekte mi alır, biz mi?",
         "Her istekte yedek ALINMAZ (diski kilitleyip kesinti yaratır). Repodaki backup_storage.sh betiği storage/'ı kilit dosyaları hariç .tar.gz arşivler (7 gün saklama) — yönetici/cron çalıştırır."),
        ("FLK", "Felaket kurtarma ve kesinti güvenliği",
         "Ani kesintide InnoDB işlem günlüğü + PDO geri alma (rollBack) ve JSON .tmp + atomik ad değiştirme bozulmayı önler; şema ve veri migrate.php + seed_db.php ile saniyede yeniden kurulur."),
        ("BOT", "Sürekli istek / yapay zekâ bombardımanı savunması",
         "Oturumsuz /api/* istekleri anında 401 kesilir; yazma uçları CSRF ister; adet (1–99), mesaj (≤500), cüzdan (1–1000 ₺), kayıt (≤200) sınırlı; sekme gizliyken AJAX sorgusu durur."),
    ]
    iy = 1.54
    for badge, heading, desc in items:
        add_circle_badge(slide, MARGIN_X, iy + 0.06, 0.56, badge, bg=C_BLACK, fg=C_WHITE, font_size=9.5)
        add_textbox(slide, MARGIN_X + 0.74, iy, 6.15, 0.32, heading, size=12.0, color=C_BLACK, bold=True)
        add_textbox(slide, MARGIN_X + 0.74, iy + 0.34, 6.15, 0.84, desc, size=9.6, color=C_MID_GRAY)
        iy += 1.30

    # Right: Summary stat + Honest Limits box
    rx = MARGIN_X + 7.22
    add_rect(slide, rx, 1.52, 4.81, 1.65, C_SURFACE, rounded=True, radius=0.06)
    add_textbox(slide, rx + 0.30, 1.70, 4.20, 0.68, "11 / 11", size=34.0, color=C_BLACK, bold=True, font=FONT_TITLE)
    add_textbox(slide, rx + 0.30, 2.46, 4.20, 0.56,
                "docs/guvenlik.md kontrol maddesi sağlandı (SQLi, Bcrypt, CSRF, XSS, IDOR, RBAC, .env, CLI).",
                size=9.8, color=C_MID_GRAY)

    add_rect(slide, rx, 3.38, 4.81, 3.30, C_BLACK, rounded=True, radius=0.06)
    add_textbox(slide, rx + 0.28, 3.60, 4.25, 0.36, "Repoda olmayanlar (açık sınır / yol haritası)", size=12.0, color=C_WHITE, bold=True)
    tb = add_textbox(slide, rx + 0.28, 4.06, 4.25, 2.46)
    tf = tb.text_frame
    add_bullet(tf, "MySQL otomatik yedek:", "Uygulama içi mysqldump zamanlayıcısı yoktur; canlı sunucuda günlük zamanlanmış (cron) mysqldump + ikili günlük (binlog) ile anlık dönüş önerilir.", C_WHITE, C_OFF_WHITE, 9.5, 8, first=True)
    add_bullet(tf, "İstek Hız Sınırı & Güvenlik Duvarı:", "IP/kullanıcı bazlı hız sınırı (Nginx / Redis) ve bot doğrulama (CAPTCHA) ders kapsamı dışında bırakılmıştır; canlı üretimde ilk eklenecek katmandır.", C_WHITE, C_OFF_WHITE, 9.5, 0)


def s13b_db_security_tests(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header_footer(slide, 15, "Veritabanı bütünlük ve sorgu testleri (6 kanıt)",
                      "PdoMySqlRepositoriesTest.php (11/11 test, 72 doğrulama) — doğrudan PDO / SQL seviyesinde çalışan 6 kanıt")

    tests = [
        ("01", "Yabancı Anahtar (FK) & Geri Alma", "PdoMySqlRepositoriesTest.php",
         "Var olmayan menu_item_id = 999999 gönderildiğinde veritabanının PDOException fırlatıp rollBack() yaptığı ve orders tablosunda 0 yetim satır kaldığı doğrulandı.", False),
        ("02", "SQL Injection Payload Testi (Yeni)", "PdoMySqlRepositoriesTest.php",
         "' OR '1'='1, ahmet_musteri' --, '; DROP TABLE users; --, UNION SELECT, zararlı rapor tarihi ve yorum payload'ları denendi: 0 sızıntı, tüm tablolar sağlam kaldı.", True),
        ("03", "Eşzamanlı Çift Durum Geçişi Kilidi", "PdoMySqlRepositoriesTest.php",
         "Aynı 'alindi' siparişine eşzamanlı iki güncelleme geldiğinde yalnız ilkinin true (rowCount = 1), ikincisinin false (rowCount = 0) aldığı doğrulandı.", False),
        ("04", "Mükerrer Kayıt & Tekil E-Posta Kısıtı", "PdoMySql & PlatformFeaturesTest.php",
         "Aynı kullanıcı adıyla ikinci kayıt ve profil güncellemesinde başka kullanıcının e-postasını (mustafaguresir@gmail.com / lezzet@ornek.com) alma denemesi engellendi.", False),
        ("05", "Bcrypt Parola & seed.sql Doğrulaması", "SecurityAndAuth & PdoMySqlTest.php",
         "Düz metin parola saklanmadığı, database/seed.sql içindeki hash'in password_verify('hash123') ile doğrulandığı ve min 3/6 karakter sınırları test edildi.", False),
        ("06", "Atomik Cüzdan & Geçersiz Takvim", "PdoMySqlRepositoriesTest.php",
         "Cravelo Puan düşümünün 0'ın altına inmediği, 2026-02-31 gibi geçersiz takvim tarihinin sessizce Mart'a kaymayıp 0 sipariş/0 ₺ döndüğü doğrulandı.", False),
    ]

    cw, ch = 3.82, 2.40
    gap_x, gap_y = 0.285, 0.24
    for idx, (num, heading, file_lbl, desc, is_dark) in enumerate(tests):
        r, c = divmod(idx, 3)
        x = MARGIN_X + c * (cw + gap_x)
        y = 1.40 + r * (ch + gap_y)
        bg = C_BLACK if is_dark else C_SURFACE
        fg_t = C_WHITE if is_dark else C_BLACK
        fg_b = C_OFF_WHITE if is_dark else C_MID_GRAY
        fg_f = RGBColor(0x9C, 0xA3, 0xAF) if is_dark else C_DARK_GRAY

        add_rect(slide, x, y, cw, ch, bg, border_color=None if is_dark else C_BORDER, rounded=True, radius=0.05)
        add_circle_badge(slide, x + 0.18, y + 0.18, 0.44, num,
                         bg=C_WHITE if is_dark else C_BLACK, fg=C_BLACK if is_dark else C_WHITE, font_size=10.5)
        add_textbox(slide, x + 0.72, y + 0.16, cw - 0.86, 0.30, heading, size=10.6, color=fg_t, bold=True)
        add_textbox(slide, x + 0.72, y + 0.46, cw - 0.86, 0.22, file_lbl, size=7.8, color=fg_f, font=FONT_MONO)
        add_textbox(slide, x + 0.18, y + 0.78, cw - 0.36, 1.50, desc, size=9.0, color=fg_b)


def s13c_security_vulns_found_and_fixed(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header_footer(slide, 16, "Bulduğumuz güvenlik açıkları: nasıl bulduk, nasıl kapattık?",
                      "Kod incelemesi, API stres testi ve canlı tarayıcı denetiminde yakalanıp kalıcı kapatılan 6 somut güvenlik açığı")

    vulns = [
        ("01", "IDOR — Başkasının Siparişine Erişim",
         "Nasıl bulduk: Sipariş sorgusunda yalnızca oturum kontrolü vardı; order_id değiştirilerek başka müşterinin siparişi okunabiliyordu.",
         "Nasıl kapattık: assertSessionUserCanAccessOrder() ile müşteri/restoran/kurye sahipliği zorunlu kılındı; yetkisiz istek HTTP 403 döner.", False),
        ("02", "Prototip Zinciri & DOM XSS (login.html)",
         "Nasıl bulduk: Round 4 denetiminde USER_REGISTRY[uLower] aramasının 'constructor' ile geçebildiği ve kaçışsız innerHTML olduğu yakalandı.",
         "Nasıl kapattık: Object.prototype.hasOwnProperty.call() + escapeHtml() eklendi; canlı Chrome'da constructor/hash123 reddi doğrulandı.", False),
        ("03", "E-Posta Ele Geçirme & Admin Rol Yükseltme",
         "Nasıl bulduk: API stres testi (S11) ve kayıt analizinde başka kullanıcının e-postasını alma ve role=admin gönderme riski tespit edildi.",
         "Nasıl kapattık: updateUserProfile() & MySqlUserRepository'de tekil e-posta denetimi, AuthService::register()'da yalnız 'customer' kilidi.", False),
        ("04", "CSRF Korumasız GET /logout & Formlar",
         "Nasıl bulduk: Derin denetimde (CRV-01) GET /logout rotasının açık olduğu ve zararlı linkle oturumun kapatılabileceği görüldü.",
         "Nasıl kapattık: GET /logout kapatılıp yalnız CSRF doğrulamalı POST /logout bırakıldı; giriş sonrası Session::regenerate() zorunlu oldu.", False),
        ("05", "Görselde javascript: XSS & Çapraz Şube",
         "Nasıl bulduk: API stres testinde (S12–S13) menü görseline javascript: URL gönderme ve başka şubenin menüsünü düzenleme denendi.",
         "Nasıl kapattık: Görsel URL'sine sıkı ^(https?://|/img/|img/) şema filtresi ve şube sahiplik denetimi (403) eklendi.", False),
        ("06", "Fiyat/Cüzdan Manipülasyonu & Path Traversal",
         "Nasıl bulduk: 0.01/999 ₺ fiyat, cüzdan puanının F5'te geri gelmesi, /../composer.json ve web'den CLI betik çalıştırma riski sınandı.",
         "Nasıl kapattık: OrderService fiyat/cüzdanı sunucu kataloğu ve DB'den zorunlu hesaplar; public/index.php realpath(), bin/*.php PHP_SAPI 403.", True),
    ]

    cw, ch = 3.82, 2.40
    gap_x, gap_y = 0.285, 0.24
    for idx, (num, heading, found_txt, fix_txt, is_dark) in enumerate(vulns):
        r, c = divmod(idx, 3)
        x = MARGIN_X + c * (cw + gap_x)
        y = 1.40 + r * (ch + gap_y)
        bg = C_BLACK if is_dark else C_SURFACE
        fg_t = C_WHITE if is_dark else C_BLACK
        fg_b = C_OFF_WHITE if is_dark else C_MID_GRAY

        add_rect(slide, x, y, cw, ch, bg, border_color=None if is_dark else C_BORDER, rounded=True, radius=0.05)
        add_circle_badge(slide, x + 0.16, y + 0.16, 0.42, num,
                         bg=C_WHITE if is_dark else C_BLACK, fg=C_BLACK if is_dark else C_WHITE, font_size=10.0)
        add_textbox(slide, x + 0.68, y + 0.18, cw - 0.80, 0.36, heading, size=10.2, color=fg_t, bold=True)

        tb = add_textbox(slide, x + 0.16, y + 0.64, cw - 0.32, 1.66)
        tf = tb.text_frame
        add_bullet(tf, "Bulgu:", found_txt.replace("Nasıl bulduk: ", ""), fg_t, fg_b, size=8.4, space_after=5.5, first=True, marker="▸ ")
        add_bullet(tf, "Çözüm:", fix_txt.replace("Nasıl kapattık: ", ""), fg_t, fg_b, size=8.4, space_after=0, marker="✓ ")


def s14_test_results(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header_footer(slide, 14, "Test sonuçları")

    # 4 iconic big metric cards (reference Slide 11 layout in monochrome!)
    kpis = [
        ("384", "otomatik test\n(PHP, Python, JS)", False),
        ("350", "PHPUnit doğrulama\n(78 test · 11 PDO/SQLi)", False),
        ("0", "hata / başarısız\n(PHPStan L5 dahil)", True),
        ("36", "canlı doğrulama\n(19 HTTP + 17 Stres)", False),
    ]
    kw = 2.82
    kx = MARGIN_X
    for big, sub, is_dark in kpis:
        add_rect(slide, kx, 1.56, kw, 2.55, C_BLACK if is_dark else C_SURFACE, rounded=True, radius=0.06)
        add_textbox(slide, kx + 0.14, 1.98, kw - 0.28, 0.90, big, size=44.0, color=C_WHITE if is_dark else C_BLACK, bold=True, font=FONT_TITLE, align=PP_ALIGN.CENTER)
        add_textbox(slide, kx + 0.14, 3.04, kw - 0.28, 0.80, sub, size=11.0, color=C_OFF_WHITE if is_dark else C_MID_GRAY, align=PP_ALIGN.CENTER)
        kx += kw + 0.25

    # Bottom 3 badges (reference Slide 11 style)
    badges = [
        ("L5", "PHPStan Seviye 5", "59 kaynak dosyada 0 hata\n(statik tip & null denetimi)"),
        ("OT", "Canlı MySQL 8.0 Otomasyonu", "GitHub Actions mysql:8.0 servisiyle\ngeçiş + veri yükleme + PDO testleri"),
        ("TY", "Canlı Tarayıcı Denetimi", "5 tur Chrome denetimi, 390×844 mobil\nve 0 konsol / 0 görsel engeli"),
    ]
    bx = MARGIN_X
    for ico, title, desc in badges:
        add_circle_badge(slide, bx, 4.65, 0.62, ico, bg=C_BLACK, fg=C_WHITE, font_size=11.0)
        add_textbox(slide, bx + 0.78, 4.60, 3.05, 0.34, title, size=12.5, color=C_BLACK, bold=True)
        add_textbox(slide, bx + 0.78, 4.96, 3.05, 0.72, desc, size=9.8, color=C_MID_GRAY)
        bx += 4.10

    add_textbox(slide, MARGIN_X, 6.26, CONTENT_W, 0.36,
                "Ortam: PHP 8.2.35, PHPUnit 11.5.58, PHPStan L5, Python 3.12, Node.js 24  ·  Tek tık koşum: TESTLERI_CALISTIR.bat",
                size=10.0, color=C_MUTED, align=PP_ALIGN.CENTER)


def s15_bugs_and_limits(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header_footer(slide, 15, "Bulunan gerçek hatalar ve bilinen eksikler",
                      "Kural gereği reddedilen istek (400/403) hata değildir; gerçek hata geçerli işlemde yanlış sonuç alınmasıdır")

    # Left: Real bugs found & fixed (reference Slide 12 layout)
    add_rect(slide, MARGIN_X, 1.52, 6.08, 5.18, C_SURFACE, rounded=True, radius=0.06)
    add_circle_badge(slide, MARGIN_X + 0.28, 1.76, 0.52, "!", bg=C_BLACK, fg=C_WHITE, font_size=14.0)
    add_textbox(slide, MARGIN_X + 0.94, 1.84, 4.90, 0.36, "Geçiş ve çapraz testte bulunan gerçek hatalar", size=13.0, color=C_BLACK, bold=True)
    tb1 = add_textbox(slide, MARGIN_X + 0.28, 2.46, 5.52, 4.08)
    tf1 = tb1.text_frame
    add_bullet(tf1, "HY093 hazırlıklı sorgu hatası:", "EMULATE_PREPARES=false açıkken ':q' iki kez kullanılınca MySQL hata verdi → :uname / :uemail ayrıldı.", C_BLACK, C_MID_GRAY, 9.5, 6.5, first=True)
    add_bullet(tf1, "seed.sql parola uyuşmazlığı:", "Tohum Bcrypt özeti 'hash123' yerine 'password'a aitti → yeniden üretilip testle doğrulandı.", C_BLACK, C_MID_GRAY, 9.5, 6.5)
    add_bullet(tf1, "Cüzdan puanı F5 geri gelmesi:", "Cüzdanla ödenen siparişte puan yalnız tarayıcıda düşüyordu → sunucu atomik düşümü eklendi.", C_BLACK, C_MID_GRAY, 9.5, 6.5)
    add_bullet(tf1, "Ücretsiz teslimat & görsel engeli:", "Lezzet Kebap sepette 15 ₺ kesiyor, boş KDS görseli tarayıcıda (ORB) kırılıyordu → 0 ₺ ve yerel SVG ile çözüldü.", C_BLACK, C_MID_GRAY, 9.5, 6.5)
    add_bullet(tf1, "Takvim / 500 & prototip açığı:", "'2026-02-31' kayması, bozuk ürün verisinde 500 tip hatası ve login.html 'constructor' girişi kapatıldı.", C_BLACK, C_MID_GRAY, 9.5, 0)

    # Right: Known gaps & Expected Rejection note
    rx = MARGIN_X + 6.36
    add_rect(slide, rx, 1.52, 5.67, 3.22, C_SURFACE, rounded=True, radius=0.06)
    add_circle_badge(slide, rx + 0.28, 1.76, 0.52, "Δ", bg=C_DARK_GRAY, fg=C_WHITE, font_size=13.0)
    add_textbox(slide, rx + 0.94, 1.84, 4.50, 0.36, "Bilinen eksikler ve kapsam sınırları", size=13.0, color=C_BLACK, bold=True)
    tb2 = add_textbox(slide, rx + 0.28, 2.46, 5.10, 2.15)
    tf2 = tb2.text_frame
    add_bullet(tf2, "Yüksek eşzamanlı yük & tarama:", "17 API stres ve 5 iş parçacıklı eşzamanlılık testi yapıldı; ancak k6/JMeter binlerce kullanıcılık yük testi ve OWASP ZAP çalıştırılmadı.", C_BLACK, C_MID_GRAY, 9.5, 7, first=True)
    add_bullet(tf2, "Giriş noktası ayrımı:", "Doğrudan açılan statik public/index.html istemci demosudur; gerçek MySQL PDO ve oturum güvenliği public/index.php üzerinden çalışır.", C_BLACK, C_MID_GRAY, 9.5, 7)
    add_bullet(tf2, "Şartname kapsam sınırı:", "Gerçek ödeme POS ve ücretli canlı harita API yok; sabit Kadıköy koordinatları kullanılır (üretim güvenliği Slayt 14'tedir).", C_BLACK, C_MID_GRAY, 9.5, 0)

    # Bottom right dark clarification box (Professor's key principle)
    add_rect(slide, rx, 4.94, 5.67, 1.76, C_BLACK, rounded=True, radius=0.06)
    add_textbox(slide, rx + 0.26, 5.10, 5.15, 0.30, "Beklenen red ≠ Uygulama hatası", size=11.5, color=C_WHITE, bold=True)
    add_textbox(slide, rx + 0.26, 5.44, 5.15, 1.15,
                "Yoldaki siparişi 'hazirlaniyor'a döndürmede 400, başkasının siparişinde 403 IDOR veya boş sepette 400 dönmesi hata değil; iş kurallarının doğru çalıştığının kanıtıdır.",
                size=9.6, color=C_OFF_WHITE)


def s16_user_roles(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header_footer(slide, 16, "Kullanıcı rolleri ve yaptıkları işlemler",
                      "4 ayrık RBAC rolü (users.role ENUM) — her rolün yetki sınırı ve veritabanında etkilediği tablolar")

    roles = [
        ("M", "Müşteri (customer)", "ahmet_musteri · ayse_musteri · mehmet_musteri (+ yeni kayıt)",
         [
             ("Sipariş & Sepet:", "7 restorandan ürün seçer, kupon (CRAVELO30/PIZZA50/BURGERFEST), Gel-Al (%20) veya Cravelo Cüzdan ile sipariş verir."),
             ("Canlı Takip & İptal:", "AJAX ile 5 aşamalı durumu izler; yalnız 'alindi' aşamasında iptal edebilir, kurye ile sohbet eder, teslim sonrası +25 Puan değerlendirme yazar."),
             ("Veritabanı Etkisi:", "orders, order_items, user_addresses, user_wallets, order_messages, reviews tablolarına yazar; IDOR ile yalnız kendi siparişlerini görür."),
         ], False),
        ("R", "Restoran / Mutfak (restaurant)", "restoran_lezzet · restoran_burger · restoran_pizza",
         [
             ("KDS Sipariş Akışı:", "Gelen siparişleri mutfak ekranında görür; alindi → hazirlaniyor → hazir (Gel-Al'da teslim_edildi) geçişlerini yapar."),
             ("Menü Yönetimi & Şube:", "Yeni yemek ekler/düzenler, stok tükendi/mevcut açıp kapatır, şubeyi açıp kapatır ve günlük ciro raporunu izler."),
             ("Veritabanı Etkisi:", "orders (status), menu_items, restaurants (is_active) ve order_status_log günceller; başka şubenin menüsüne erişimi 403 engellidir."),
         ], False),
        ("K", "Kurye (courier)", "kurye_ali · kurye_veli · kurye_can",
         [
             ("Görev & Teslimat:", "Haversine + 2×AktifSipariş algoritmasıyla atanan paketleri görür; hazir → yolda → teslim_edildi geçişlerini yapar."),
             ("Vardiya & İletişim:", "Müsait / Mola / Çevrimdışı durumunu değiştirir (aktif paket varken offline olamaz), konum günceller, müşteriyle mesajlaşır."),
             ("Veritabanı Etkisi:", "orders (status), couriers (status, konum, active_orders_count - 1), order_messages ve order_status_log günceller."),
         ], False),
        ("Y", "Sistem Yöneticisi (admin)", "admin_mustafa (Mustafa Güreşir — korumalı tek yönetici)",
         [
             ("Tam Denetim & Müdahale:", "Tüm siparişleri, kurye filosunu, restoran şubelerini, günlük/genel ciroyu ve gerçek zamanlı audit logları izler."),
             ("Operasyonel Yetki:", "Siparişi başka kuryeye yeniden atar, durum ilerletir/iptal eder, şube aç/kapa ve canlı önizlemeyle diğer rolleri denetler."),
             ("Veritabanı Etkisi:", "Tüm 11 tabloya tam denetim erişimi vardır; dışarıdan /register ile admin rolü oluşturulamaz (AuthService reddeder)."),
         ], True),
    ]

    cw, ch = 5.86, 2.52
    positions = [
        (MARGIN_X, 1.50), (MARGIN_X + cw + 0.31, 1.50),
        (MARGIN_X, 1.50 + ch + 0.24), (MARGIN_X + cw + 0.31, 1.50 + ch + 0.24),
    ]
    for (ico, title, accounts, bullets, is_dark), (x, y) in zip(roles, positions):
        bg = C_BLACK if is_dark else C_SURFACE
        fg_t = C_WHITE if is_dark else C_BLACK
        fg_b = C_OFF_WHITE if is_dark else C_MID_GRAY
        fg_sub = RGBColor(0x9C, 0xA3, 0xAF) if is_dark else C_MUTED

        add_rect(slide, x, y, cw, ch, bg, border_color=None if is_dark else C_BORDER, rounded=True, radius=0.05)
        add_circle_badge(slide, x + 0.20, y + 0.18, 0.44, ico,
                         bg=C_WHITE if is_dark else C_BLACK, fg=C_BLACK if is_dark else C_WHITE, font_size=11.0)
        add_textbox(slide, x + 0.74, y + 0.16, cw - 0.90, 0.28, title, size=12.0, color=fg_t, bold=True)
        add_textbox(slide, x + 0.74, y + 0.44, cw - 0.90, 0.22, accounts, size=8.0, color=fg_sub, font=FONT_MONO)

        tb = add_textbox(slide, x + 0.20, y + 0.76, cw - 0.40, ch - 0.86)
        tf = tb.text_frame
        for idx, (lead, body) in enumerate(bullets):
            add_bullet(tf, lead, body, fg_t, fg_b, size=8.7, space_after=4.0, first=(idx == 0))


def s17_admin_panel(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header_footer(slide, 17, "Yönetici komuta ve denetim paneli",
                      "Tek yetkili korumalı yönetici (admin_mustafa) — canlı operasyon yönetimi ve veritabanı karşılıkları")

    # Left: Real screenshot of Admin Center + caption
    add_rect(slide, MARGIN_X, 1.48, 6.22, 5.26, C_SURFACE, border_color=C_BORDER, rounded=True, radius=0.05)
    add_textbox(slide, MARGIN_X + 0.18, 1.62, 5.86, 0.28, "Cravelo Yönetici Komuta Merkezi (Canlı Ekran)", size=10.5, color=C_BLACK, bold=True)
    add_fitted_image(slide, SCREENSHOTS["admin_center"], MARGIN_X + 0.16, 1.96, 5.90, 3.62)
    add_rect(slide, MARGIN_X + 0.18, 5.72, 5.86, 0.86, C_BLACK, rounded=True, radius=0.08)
    add_textbox(slide, MARGIN_X + 0.32, 5.82, 5.58, 0.66,
                "Güvenlik Kilidi: Dış kayıt (/register) yalnız 'customer' açar. admin_mustafa yalnızca seed ile tanımlanır; tüm admin uçları role === 'admin' + CSRF kontrolünden geçer.",
                size=8.6, color=C_OFF_WHITE)

    # Right: 5 admin capabilities & exact DB operations
    rx = MARGIN_X + 6.48
    add_textbox(slide, rx, 1.48, 5.55, 0.34, "Yönetici panelinde neler yapılır? (Veritabanı karşılığı)", size=12.5, color=C_BLACK, bold=True)

    caps = [
        ("1", "Çok boyutlu ciro & sipariş analitiği",
         "PlatformFeatureService::getAdminAnalytics() — orders ve restaurants tablolarından restoran bazlı ciro, 6 durum dağılımı ve kurye/gel-al kırılımını hesaplar."),
        ("2", "Canlı kurye filosu & yeniden atama",
         "couriers ve orders üzerinde tek PDO transaction ile eski kuryenin active_orders_count değerini 1 azaltıp yeni kuryeninkini 1 artırır (Gel-Al siparişe kurye atamasını 400 engeller)."),
        ("3", "Şube aç/kapa ve tüm siparişlere müdahale",
         "restaurants.is_active güncellenir (kapalı şube müşteride siparişten kilitlenir); aktif siparişlerde durum ilerletme veya iptal yapılabilir."),
        ("4", "Gerçek zamanlı denetim günlüğü",
         "order_status_log tablosundan son 50–200 işlem zaman, aktör, önceki/yeni durum ve açıklama ile okunur; tüm sistem izlenebilir kalır."),
        ("5", "Canlı rol önizleme & yetki koruması",
         "Yönetici tek tıkla Müşteri/KDS/Kurye ekranlarını inceleyip Yönetici Merkezine döner; yetkisiz kullanıcının admin_analytics çağrısı HTTP 403 döner."),
    ]
    cy = 1.92
    for num, heading, desc in caps:
        add_rect(slide, rx, cy, 5.55, 0.88, C_SURFACE, border_color=C_LIGHT_BORDER, rounded=True, radius=0.08)
        add_circle_badge(slide, rx + 0.14, cy + 0.22, 0.42, num, bg=C_BLACK, fg=C_WHITE, font_size=10.5)
        add_textbox(slide, rx + 0.68, cy + 0.06, 4.74, 0.26, heading, size=10.2, color=C_BLACK, bold=True)
        add_textbox(slide, rx + 0.68, cy + 0.32, 4.74, 0.52, desc, size=8.4, color=C_MID_GRAY)
        cy += 0.96


def s18_demo_flow(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header_footer(slide, 18, "Demo akışı")

    cols = [
        ("1", "GİR", "Giriş", "ahmet_musteri\nveya yeni kayıt\n(/login · CSRF)", False),
        ("2", "SİP", "Sipariş & Kupon", "Lezzet Kebap seç;\nCRAVELO30 veya\nCravelo Cüzdan", False),
        ("3", "KDS", "Mutfak (KDS)", "restoran_lezzet;\nHazırlanıyor → Hazır\nve stok/menü yönetimi", False),
        ("4", "KRY", "Kurye Atama", "kurye_ali / veli;\nHaversine + 2×Aktif\nYolda → Teslim", False),
        ("5", "VT", "Rapor & Tablolar", "admin_mustafa;\ngünlük ciro, denetim\nve MySQL tabloları", True),
    ]
    cw = 2.20
    cx = MARGIN_X
    for idx, (num, tag, heading, desc, is_dark) in enumerate(cols):
        add_rect(slide, cx, 1.98, cw, 3.92, C_BLACK if is_dark else C_SURFACE, rounded=True, radius=0.06)
        add_circle_badge(slide, cx + cw / 2 - 0.30, 1.68, 0.60, num,
                         bg=C_DARK_GRAY if is_dark else C_BLACK, fg=C_WHITE, font_size=13.0, border=C_WHITE if is_dark else None)
        add_circle_badge(slide, cx + cw / 2 - 0.36, 2.52, 0.72, tag,
                         bg=C_WHITE, fg=C_BLACK, font_size=11.0, border=C_BORDER if not is_dark else None)
        add_textbox(slide, cx + 0.14, 3.44, cw - 0.28, 0.40, heading, size=13.0, color=C_WHITE if is_dark else C_BLACK, bold=True, align=PP_ALIGN.CENTER)
        add_textbox(slide, cx + 0.14, 3.92, cw - 0.28, 1.65, desc, size=10.0, color=C_OFF_WHITE if is_dark else C_MID_GRAY, align=PP_ALIGN.CENTER)
        if idx < 4:
            add_textbox(slide, cx + cw, 3.74, 0.258, 0.36, "→", size=14, color=C_DARK_GRAY, bold=True, align=PP_ALIGN.CENTER)
        cx += cw + 0.258

    add_textbox(slide, MARGIN_X, 6.26, CONTENT_W, 0.34,
                "Tüm örnek hesapların parolası: hash123  ·  Yerel (MySQL PDO): http://localhost:8000  ·  XAMPP: http://localhost/yemek-kurye-sistemi/",
                size=10.2, color=C_MID_GRAY, align=PP_ALIGN.CENTER)


def s19_live_screens(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header_footer(slide, 21, "Canlı uygulama ekranları (4 rol)")

    screens = [
        ("Müşteri Portalı — Sepet, Kupon & Canlı Takip", SCREENSHOTS["customer_dark"]),
        ("Restoran Mutfak Ekranı (KDS) — Stok & Günlük Ciro", SCREENSHOTS["restaurant_kds"]),
        ("Kurye Kokpiti — Haversine Puanı & Teslimat", SCREENSHOTS["courier_cockpit"]),
        ("Yönetici Komuta Merkezi — Filo & Denetim Günlüğü", SCREENSHOTS["admin_center"]),
    ]
    cw, ch = 5.84, 2.66
    coords = [
        (MARGIN_X, 1.26), (MARGIN_X + cw + 0.35, 1.26),
        (MARGIN_X, 1.26 + ch + 0.24), (MARGIN_X + cw + 0.35, 1.26 + ch + 0.24),
    ]
    for (caption, path), (x, y) in zip(screens, coords):
        add_rect(slide, x, y, cw, ch, C_SURFACE, border_color=C_BORDER, rounded=True, radius=0.04)
        add_textbox(slide, x + 0.14, y + 0.06, cw - 0.28, 0.26, caption, size=9.2, color=C_BLACK, bold=True)
        add_fitted_image(slide, path, x + 0.12, y + 0.34, cw - 0.24, ch - 0.42)


def generate_db_proof_png(out_path: Path) -> Path:
    """Gerçek PHPUnit PDO (11/11, SQLi dahil), PHPStan L5 ve 11 tablo tohum kanıtını monokrom PNG olarak çizer."""
    W, H = 2200, 1040
    img = Image.new("RGB", (W, H), (255, 255, 255))
    draw = ImageDraw.Draw(img)

    def load_font(names, size):
        for n in names:
            for base in [Path("C:/Windows/Fonts"), Path(".")]:
                p = base / n
                if p.exists():
                    try:
                        return ImageFont.truetype(str(p), size)
                    except Exception:
                        pass
        return ImageFont.load_default()

    f_title = load_font(["segoeuib.ttf", "arialbd.ttf"], 23)
    f_sub = load_font(["segoeui.ttf", "arial.ttf"], 17)
    f_mono = load_font(["consola.ttf", "cour.ttf"], 18)
    f_mono_b = load_font(["consolab.ttf", "courbd.ttf"], 18)
    f_tbl_h = load_font(["segoeuib.ttf", "arialbd.ttf"], 16)
    f_tbl = load_font(["segoeui.ttf", "arial.ttf"], 16)
    f_tbl_m = load_font(["consola.ttf", "cour.ttf"], 15)

    BLACK = (17, 19, 24)
    CHARCOAL = (31, 36, 45)
    DARK_GRAY = (55, 65, 81)
    MID_GRAY = (82, 91, 107)
    MUTED = (156, 163, 175)
    SURFACE = (244, 245, 247)
    BORDER = (208, 214, 224)
    WHITE = (255, 255, 255)
    OFF_WHITE = (229, 231, 235)

    # ---- SOL PANEL: Gerçek Terminal Çıktısı ----
    lx, ly, lw, lh = 20, 20, 1140, 1000
    draw.rounded_rectangle([lx, ly, lx + lw, ly + lh], radius=16, fill=BLACK, outline=CHARCOAL, width=2)
    # Top bar
    draw.rounded_rectangle([lx, ly, lx + lw, ly + 56], radius=16, fill=CHARCOAL)
    draw.rectangle([lx, ly + 36, lx + lw, ly + 56], fill=CHARCOAL)
    for i in range(3):
        cx = lx + 26 + i * 24
        draw.ellipse([cx - 6, ly + 22, cx + 6, ly + 34], fill=(113, 122, 138) if i > 0 else WHITE)
    draw.text((lx + 110, ly + 15), "Gerçek Terminal Doğrulaması — PHPUnit 11 PDO & PHPStan Seviye 5", fill=WHITE, font=f_title)

    term_lines = [
        ("cmd", "$ php vendor/bin/phpunit tests/Unit/PdoMySqlRepositoriesTest.php --testdox"),
        ("muted", "PHPUnit 11.5.58  |  Runtime: PHP 8.2.35  |  Config: phpunit.xml"),
        ("head", "Pdo My Sql Repositories (App\\Tests\\Unit\\PdoMySqlRepositories)"),
        ("ok", "  [x] User repository crud and duplicate username rejection"),
        ("ok", "  [x] Restaurant and menu item repository crud"),
        ("ok", "  [x] Courier repository find available and workload counters"),
        ("ok", "  [x] Order repository save with transaction commits and rolls back on error"),
        ("ok", "  [x] Order repository join queries and daily report"),
        ("ok", "  [x] Update status conditional prevents concurrent double transition"),
        ("ok", "  [x] Order service and platform feature service run end to end on pdo repositories"),
        ("ok", "  [x] Migration sql files exist and seed sql uses valid hash 123 bcrypt"),
        ("ok", "  [x] Wallet points atomic upsert and floor at zero"),
        ("ok", "  [x] Daily report handles invalid calendar dates safely and duplicate email update blocked"),
        ("hi", "  [x] Prepared statements block sql injection payloads across repositories"),
        ("pass", "OK (11 tests, 72 assertions)"),
        ("sep", ""),
        ("cmd", "$ php vendor/bin/phpunit"),
        ("pass", "OK (78 tests, 350 assertions)   |   Toplam Otomatik Süit: 384 / 384 PASS"),
        ("sep", ""),
        ("cmd", "$ php vendor/bin/phpstan analyse --memory-limit=512M --no-progress"),
        ("pass", "[OK] No errors   (59/59 kaynak dosya · PHPStan Level 5)"),
        ("sep", ""),
        ("cmd", "$ GitHub Actions CI  [service: mysql:8.0 · DB_TEST_MYSQL=1]"),
        ("ok", "  [x] php bin/migrate.php -> 001, 002, 003 uygulandı (schema_migrations=3)"),
        ("ok", "  [x] php bin/seed_db.php --fresh -> 11 tablo 1:1 tohumlandı"),
        ("pass", "  [x] PdoMySqlRepositoriesTest (Canlı MySQL 8.0) -> 11/11 PASS"),
    ]
    ty = ly + 74
    for kind, txt in term_lines:
        if kind == "sep":
            draw.line([(lx + 24, ty + 6), (lx + lw - 24, ty + 6)], fill=CHARCOAL, width=2)
            ty += 18
            continue
        if kind == "cmd":
            draw.text((lx + 24, ty), txt, fill=WHITE, font=f_mono_b)
        elif kind == "muted":
            draw.text((lx + 24, ty), txt, fill=MUTED, font=f_mono)
        elif kind == "head":
            draw.text((lx + 24, ty), txt, fill=OFF_WHITE, font=f_mono_b)
        elif kind == "hi":
            draw.rounded_rectangle([lx + 20, ty - 4, lx + lw - 20, ty + 27], radius=6, fill=CHARCOAL, outline=WHITE, width=1)
            draw.text((lx + 24, ty), txt, fill=WHITE, font=f_mono_b)
        elif kind == "pass":
            draw.rounded_rectangle([lx + 24, ty - 3, lx + lw - 24, ty + 27], radius=6, fill=WHITE)
            draw.text((lx + 34, ty + 1), txt, fill=BLACK, font=f_mono_b)
            ty += 4
        else:
            draw.text((lx + 24, ty), txt, fill=OFF_WHITE, font=f_mono)
        ty += 33

    # ---- SAĞ ÜST PANEL: 11 Tablolu InnoDB Şema & Tohum Envanteri ----
    rx, ry, rw = 1185, 20, 995
    top_h = 540
    draw.rounded_rectangle([rx, ry, rx + rw, ry + top_h], radius=16, fill=SURFACE, outline=BORDER, width=2)
    draw.rounded_rectangle([rx, ry, rx + rw, ry + 54], radius=16, fill=CHARCOAL)
    draw.rectangle([rx, ry + 34, rx + rw, ry + 54], fill=CHARCOAL)
    draw.text((rx + 22, ry + 14), "11 InnoDB Tablo & Tohum Envanteri (php bin/seed_db.php --fresh)", fill=WHITE, font=f_title)

    inv = [
        ("users", "10 kayıt", "4 rol · Bcrypt hash123"),
        ("restaurants", "7 kayıt", "Kadıköy GPS · is_active"),
        ("menu_items", "27 kayıt", "DECIMAL(10,2) · stok"),
        ("couriers", "4 kayıt", "Haversine · iş yükü"),
        ("orders", "4 kayıt", "6 ENUM · kurye/gel-al"),
        ("order_items", "5 kayıt", "N:M · anlık fiyat"),
        ("order_status_log", "4 kayıt", "Denetim tarihçesi"),
        ("reviews", "3 kayıt", "UNIQUE(order, user)"),
        ("order_messages", "1 kayıt", "Çift yönlü sohbet"),
        ("user_addresses", "3 kayıt", "Çoklu adres (1:N)"),
        ("user_wallets", "145 puan", "1:1 Cravelo Cüzdan"),
        ("schema_migrations", "3 sürüm", "001 · 002 · 003 SQL"),
    ]
    cw_cell = (rw - 54) // 2
    for idx, (tbl, cnt, note) in enumerate(inv):
        col = idx // 6
        row = idx % 6
        cx = rx + 20 + col * (cw_cell + 14)
        cy = ry + 72 + row * 74
        is_meta = (tbl == "schema_migrations")
        draw.rounded_rectangle([cx, cy, cx + cw_cell, cy + 62], radius=10,
                               fill=CHARCOAL if is_meta else WHITE, outline=BORDER, width=1)
        draw.text((cx + 14, cy + 10), tbl, fill=WHITE if is_meta else BLACK, font=f_mono_b)
        # Pill for count
        pill_x = cx + cw_cell - 118
        draw.rounded_rectangle([pill_x, cy + 10, cx + cw_cell - 12, cy + 36], radius=8,
                               fill=WHITE if is_meta else BLACK)
        draw.text((pill_x + 12, cy + 14), cnt, fill=BLACK if is_meta else WHITE, font=f_tbl_h)
        draw.text((cx + 14, cy + 37), note, fill=OFF_WHITE if is_meta else MID_GRAY, font=f_tbl)

    # ---- SAĞ ALT PANEL: Doğrulanmış Sorgu Kanıtları ----
    by = ry + top_h + 22
    bot_h = 1020 - by
    draw.rounded_rectangle([rx, by, rx + rw, by + bot_h], radius=16, fill=WHITE, outline=CHARCOAL, width=2)
    draw.rounded_rectangle([rx, by, rx + rw, by + 52], radius=16, fill=BLACK)
    draw.rectangle([rx, by + 32, rx + rw, by + 52], fill=BLACK)
    draw.text((rx + 22, by + 13), "Canlı Doğrulanmış Kritik SQL / PDO Çıktıları", fill=WHITE, font=f_title)

    proofs = [
        ("4 Tablo JOIN  (getOrderWithDetails)",
         "Müşteri: Ahmet Yılmaz  ·  Restoran: Lezzet Kebap Salonu  ·  Kurye: Ali Kaya (Rıhtım)  ·  1 kalem (2x)"),
        ("Günlük Ciro Toplama  (getDailyReport)",
         "total_orders = 1  ·  total_revenue = 380.00 TL  (iptal edilen 190 TL sipariş dışlandı)"),
        ("SQL Injection Savunması  (EMULATE_PREPARES=false)",
         "' OR '1'='1  |  '; DROP TABLE users; --  |  UNION SELECT  ->  0 sızıntı, tüm tablolar sağlam"),
        ("İyimser Kilit  (updateStatusConditional)",
         "Aynı 'alindi' siparişe 2 yarışan istek -> 1. çağrı true (1 satır), 2. çağrı false (0 satır)"),
        ("Yabancı Anahtar & Geri Alma  (saveWithTransaction)",
         "menu_item_id = 999999 -> PDOException + rollBack()  ->  orders tablosunda 0 yetim satır"),
    ]
    py = by + 68
    for title, val in proofs:
        draw.rounded_rectangle([rx + 18, py, rx + rw - 18, py + 64], radius=10, fill=SURFACE, outline=BORDER, width=1)
        draw.text((rx + 32, py + 8), title, fill=BLACK, font=f_tbl_h)
        draw.text((rx + 32, py + 34), val, fill=DARK_GRAY, font=f_tbl_m)
        py += 73

    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(str(out_path), format="PNG", optimize=True)
    return out_path


def s19b_db_proof_screen(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header_footer(slide, 22, "Canlı veritabanı ve PDO doğrulama kanıtı",
                      "Gerçek PHPUnit 11 PDO koşumu (11/11 · SQLi dahil), PHPStan Seviye 5 (0 hata) ve 11 tablo tohum envanteri")
    proof_img = generate_db_proof_png(DB_PROOF_PATH)
    add_fitted_image(slide, proof_img, MARGIN_X - 0.12, 1.32, CONTENT_W + 0.24, 5.10)


def s20_process_and_challenges(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header_footer(slide, 20, "Süreç nasıl gitti ve hangi sorunlarla karşılaştım?")

    # Left: 4 process steps (reference Slide 17 style)
    steps = [
        ("1", "Planlama (Bireysel Proje)", "Mustafa Güreşir tarafından tek geliştirici olarak yürütüldü; gereksinimler Aşama 1–2–3 kilometre taşlarına bölündü."),
        ("2", "Katmanlı Geliştirme", "Front Controller, Router, Service, State/Strategy ve çift sürücülü Repository mimarisi saf PHP 8.2+ ile kuruldu."),
        ("3", "Çapraz Test ve Canlı Denetim", "5 tur canlı Chrome tarayıcı denetimi, 17 API stres testi, PHPStan L5 ve 384 otomatik testle sürekli hata avı yapıldı."),
        ("4", "Belgeleme ve Otomasyon (CI)", "7/7 docs/*.md belgesi güncel tutuldu; GitHub Actions doğrulama + canlı mysql:8.0 işiyle her kayıt denetlendi."),
    ]
    sy = 1.54
    for num, heading, desc in steps:
        add_circle_badge(slide, MARGIN_X, sy + 0.04, 0.56, num, bg=C_BLACK if num != "3" else C_DARK_GRAY, fg=C_WHITE, font_size=13.0)
        add_textbox(slide, MARGIN_X + 0.76, sy, 4.95, 0.32, heading, size=12.5, color=C_BLACK, bold=True)
        add_textbox(slide, MARGIN_X + 0.76, sy + 0.34, 4.95, 0.74, desc, size=9.8, color=C_MID_GRAY)
        sy += 1.28

    # Right: Concrete Challenges & Solutions box
    rx = MARGIN_X + 6.08
    add_rect(slide, rx, 1.50, 5.95, 5.20, C_SURFACE, border_color=C_BORDER, rounded=True, radius=0.06)
    add_circle_badge(slide, rx + 0.26, 1.74, 0.50, "?", bg=C_BLACK, fg=C_WHITE, font_size=14.0)
    add_textbox(slide, rx + 0.90, 1.82, 4.80, 0.36, "Karşılaşılan teknik sorunlar ve çözümleri", size=13.0, color=C_BLACK, bold=True)
    tb = add_textbox(slide, rx + 0.26, 2.44, 5.42, 4.10)
    tf = tb.text_frame
    add_bullet(tf, "couriers.user_id boş (NULL) dönüşümü:", "SQL'den boş (NULL) gelince model yanlışlıkla kurye kimliğini kullanıcıya atıyordu → açık dönüşüm eklendi.", C_BLACK, C_MID_GRAY, 9.6, 7.5, first=True)
    add_bullet(tf, "PHPStan bellek ve geri alma uyarısı:", "128M bellek sınırı aşıldı ve inTransaction() ölü dal verdi → 512M sınır ve güvenli try/catch geri alma.", C_BLACK, C_MID_GRAY, 9.6, 7.5)
    add_bullet(tf, "F5 ile çift sipariş ve çıkış yarışı:", "PRG (303 yönlendirme) + tek seferlik bildirim ve çıkış sırasında AJAX yenileme durdurma bayrağı eklendi.", C_BLACK, C_MID_GRAY, 9.6, 7.5)
    add_bullet(tf, "XAMPP alt dizin 404 sorunu:", "Sabit /login yolları yerine Request::detectBasePath() ile her klasörde çalışan dinamik URL üretildi.", C_BLACK, C_MID_GRAY, 9.6, 7.5)
    add_bullet(tf, "Mobil 390px üst bar taşması:", "KDS, Kurye ve Yönetici ekranlarında Çıkış Yap dışarı taşıyordu → responsive CSS kurallarıyla 390px içine alındı.", C_BLACK, C_MID_GRAY, 9.6, 0)


def s21_ai_usage(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header_footer(slide, 21, "Yapay zekâdan nasıl faydalandık?")

    # Left: Where used + Dark "Kuralımız" box (reference Slide 18 structure)
    add_textbox(slide, MARGIN_X, 1.54, 5.20, 0.36, "Nerelerde kullandık", size=13.5, color=C_BLACK, bold=True)
    tb1 = add_textbox(slide, MARGIN_X, 1.98, 5.20, 2.15)
    tf1 = tb1.text_frame
    add_bullet(tf1, "", "Katmanlı mimari, State/Strategy ve PDO şema taslakları", C_BLACK, C_MID_GRAY, 10.5, 7, first=True)
    add_bullet(tf1, "", "Hata ayıklama, canlı tarayıcı denetimi ve regresyon test yazımı", C_BLACK, C_MID_GRAY, 10.5, 7)
    add_bullet(tf1, "", "Veritabanı geçiş/örnek veri betikleri ve çapraz sürücü eşlik kontrolü", C_BLACK, C_MID_GRAY, 10.5, 7)
    add_bullet(tf1, "", "Dokümantasyon tutarlılığı ve statik analiz (PHPStan) giderimi", C_BLACK, C_MID_GRAY, 10.5, 0)

    add_rect(slide, MARGIN_X, 4.35, 5.25, 2.28, C_BLACK, rounded=True, radius=0.06)
    add_textbox(slide, MARGIN_X + 0.30, 4.62, 4.65, 0.34, "Kuralımız", size=13.0, color=C_WHITE, bold=True)
    add_textbox(slide, MARGIN_X + 0.30, 5.04, 4.65, 1.38,
                "Hiçbir yapay zekâ önerisi ders şartnamesinden, PHPStan Seviye 5'ten ve otomatik testlerden geçmeden kabul edilmedi. Kabul, değişiklik ve ret kararları gerekçeleriyle docs/ai-gunlugu.md dosyasına kaydedildi.",
                size=10.2, color=C_OFF_WHITE)

    # Right: 3 stacked decision cards (Yanıldı / Reddedildi / Değiştirildi)
    rx = MARGIN_X + 5.68
    add_textbox(slide, rx, 1.54, 6.35, 0.36, "Günlükten somut örnekler", size=13.5, color=C_BLACK, bold=True)
    cases = [
        ("Yanıldı", C_DARK_GRAY, C_WHITE,
         "Aşama 2'de şartnameye aykırı SQLite/PDO önerdi; Aşama 3'te ise aynı ':q' parametresini 2 kez yazarak MySQL HY093 hatasına ve yanlış 'password' Bcrypt özetine yol açtı — testle yakalanıp düzeltildi."),
        ("Reddedildi", C_BLACK, C_WHITE,
         "Aşama 3'te Json*Repository sınıflarını tamamen silme ve yönlendirmelerde sabit /login kullanma önerileri reddedildi; RepositoryFactory çift sürücü ve Request::detectBasePath() uygulandı."),
        ("Değiştirildi", C_SURFACE_ALT, C_BLACK,
         "2D Öklid mesafesi → Haversine (R=6371 km) + 2×AktifSipariş formülüne; düz file_put_contents → flock(LOCK_EX) + .tmp + rename'e; yüzeysel oturum kontrolü → IDOR sahiplik denetimine dönüştürüldü."),
    ]
    cy = 2.02
    for label, pbg, pfg, text in cases:
        add_rect(slide, rx, cy, 6.35, 1.44, C_SURFACE, rounded=True, radius=0.06)
        add_pill(slide, rx + 0.24, cy + 0.18, 1.72, 0.34, label, bg=pbg, fg=pfg, border=C_BORDER if pbg == C_SURFACE_ALT else None, size=9.5)
        add_textbox(slide, rx + 0.24, cy + 0.62, 5.88, 0.72, text, size=9.4, color=C_MID_GRAY)
        cy += 1.60


def s22_journey_and_lessons(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header_footer(slide, 22, "Proje boyunca neler yaptım, ne tecrübe ettim?")

    # Top: 3 stage summary cards (reference Slide 16 structure)
    stages = [
        ("A1", "Aşama 1 · Analiz ve Tasarım",
         "• SRS gereksinimleri & izlenebilirlik\n• Katmanlı mimari, UML & ER diyagramı\n• State & Strategy tasarım desenleri"),
        ("A2", "Aşama 2 · Çalışan Prototip",
         "• Saf PHP 8.2+ MVC & AJAX 4 rol paneli\n• Haversine + iş yükü kurye motoru\n• JSON depolama, flock & atomik .tmp"),
        ("A3", "Aşama 3 · İlişkisel Veritabanı",
         "• MySQL / MariaDB, 11 tablo InnoDB\n• 3 geçiş dosyası, 5 PDO depo, çift sürücü\n• 384 test, PHPStan L5 (0 hata), otomasyon"),
    ]
    sw = 3.74
    sx = MARGIN_X
    for idx, (ico, title, body) in enumerate(stages):
        add_rect(slide, sx, 1.48, sw, 2.18, C_SURFACE, rounded=True, radius=0.06)
        add_circle_badge(slide, sx + 0.22, 1.68, 0.50, ico, bg=C_BLACK if idx == 2 else C_DARK_GRAY, fg=C_WHITE, font_size=10.5)
        add_textbox(slide, sx + 0.84, 1.76, sw - 0.98, 0.36, title, size=11.0, color=C_BLACK, bold=True)
        add_textbox(slide, sx + 0.22, 2.34, sw - 0.44, 1.22, body, size=9.6, color=C_MID_GRAY)
        if idx < 2:
            add_textbox(slide, sx + sw, 2.38, 0.40, 0.36, "→", size=16, color=C_BLACK, bold=True, align=PP_ALIGN.CENTER)
        sx += sw + 0.405

    # Bottom: 2 balanced cards (Edindiğim tecrübe & Yolunda gitmeyenler — reference Slide 19)
    add_rect(slide, MARGIN_X, 3.92, 5.84, 2.82, C_BLACK, rounded=True, radius=0.06)
    add_textbox(slide, MARGIN_X + 0.28, 4.12, 5.28, 0.34, "Edindiğim tecrübe", size=13.0, color=C_WHITE, bold=True)
    tb1 = add_textbox(slide, MARGIN_X + 0.28, 4.54, 5.28, 2.08)
    tf1 = tb1.text_frame
    add_bullet(tf1, "", "Doğru Repository arayüzü geçişi zahmetsiz kılar: depo değişti, servisler kaldı.", C_WHITE, C_OFF_WHITE, 9.6, 5.5, first=True)
    add_bullet(tf1, "", "Veritabanı kısıtları (FK, UNIQUE, DECIMAL) kodun gözden kaçırdığı hataları yakalar.", C_WHITE, C_OFF_WHITE, 9.6, 5.5)
    add_bullet(tf1, "", "Eşzamanlılık arayüzde değil, veri katmanında (Transaction / Optimistic Lock) çözülmelidir.", C_WHITE, C_OFF_WHITE, 9.6, 5.5)
    add_bullet(tf1, "", "Yapay zekâ geliştirme hızını artırır; doğrulama ve mimari sorumluluk geliştiricidedir.", C_WHITE, C_OFF_WHITE, 9.6, 0)

    rx = MARGIN_X + 6.19
    add_rect(slide, rx, 3.92, 5.84, 2.82, C_SURFACE, border_color=C_BORDER, rounded=True, radius=0.06)
    add_textbox(slide, rx + 0.28, 4.12, 5.28, 0.34, "Yolunda gitmeyenler / öğrenilen dersler", size=13.0, color=C_BLACK, bold=True)
    tb2 = add_textbox(slide, rx + 0.28, 4.54, 5.28, 2.08)
    tf2 = tb2.text_frame
    add_bullet(tf2, "", "Yerel Windows PHP'de mbstring/PDO uzantıları varsayılan kapalı geldi; CLI komutları uyarlandı.", C_BLACK, C_MID_GRAY, 9.6, 5.5, first=True)
    add_bullet(tf2, "", "seed.sql içindeki ilk Bcrypt özeti ve harici Unsplash yedeği ancak canlı testte yakalandı.", C_BLACK, C_MID_GRAY, 9.6, 5.5)
    add_bullet(tf2, "", "Ön yüz–arka yüz kupon/cüzdan/teslimat uyuşmazlıkları canlı tarayıcı denetimleriyle sıfırlandı.", C_BLACK, C_MID_GRAY, 9.6, 5.5)
    add_bullet(tf2, "", "Sonraki gerçek üretim adımı: zamanlanmış mysqldump/binlog, Redis/Nginx hız sınırı ve yük testi.", C_BLACK, C_MID_GRAY, 9.6, 0)


def s23_thanks(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(slide, C_BLACK)

    add_textbox(slide, MARGIN_X, 2.75, CONTENT_W, 1.15, "Teşekkürler",
                size=46.0, color=C_WHITE, bold=True, font=FONT_TITLE, align=PP_ALIGN.CENTER)
    add_rect(slide, SLIDE_W / 2 - 0.70, 4.02, 1.40, 0.03, RGBColor(0x6B, 0x72, 0x80))
    add_textbox(slide, MARGIN_X, 4.30, CONTENT_W, 0.42,
                "Mustafa Güreşir  ·  Cravelo (Aşama 3 Final)",
                size=14.0, color=C_OFF_WHITE, align=PP_ALIGN.CENTER)
    add_textbox(slide, MARGIN_X, 4.82, CONTENT_W, 0.36,
                "github.com/mustafaguresir/Cravelo  ·  mustafaguresir@gmail.com",
                size=10.5, color=RGBColor(0x9C, 0xA3, 0xAF), align=PP_ALIGN.CENTER)


# =============================================================================
# HER SLAYTIN ALTINDA DOĞRUDAN GÖRÜNEN VERİTABANI İLİŞKİSİ ŞERİDİ (27 SLAYT)
# =============================================================================
DB_STRIP_TEXTS = [
    # Slayt 1
    "Bu sunumda Cravelo'nun Aşama 2 JSON dosya deposundan 11 tablolu MySQL 8.0 / MariaDB InnoDB (PDO) ilişkisel veritabanına geçişi, kısıtları ve 384 testlik doğrulaması anlatılmaktadır.",
    # Slayt 2
    "Hedefimiz: 11 InnoDB tablosu, FOREIGN KEY/UNIQUE/ENUM/DECIMAL kısıtları, PDO Transaction + Optimistic Locking ve migration/seed betikleriyle kalıcı, tutarlı ve tekrar kurulabilir bir veritabanı kurmaktır.",
    # Slayt 3
    "RepositoryFactory (.env -> DB_DRIVER=mysql) sayesinde iş mantığı hiç değişmeden 5 MySql*Repository PDO sınıfına geçildi; .env yoksa sistem otomatik JSON + flock deposuna düşer.",
    # Slayt 4
    "Aşama 1–2'deki asgari 7 tablo, Migration 002 ile +4 platform tablosuna (reviews, order_messages, user_addresses, user_wallets) ve GPS/delivery_mode/indeks yapısına genişletildi.",
    # Slayt 5
    "database/schema.sql içindeki 11 tablo: Kullanıcılar (1:N, 1:1 Cüzdan, 1:0..1 Kuryeler), Restoranlar (1:N Menü/Sipariş/Yorum) ve Siparişler (N:M Kalemler, 1:N Tarihçe/Mesaj, 1:0..1 Yorum).",
    # Slayt 6
    "Her tablo tek bir varlık sorumluluğu taşır (3NF): kimlik (users), şube/menü (restaurants, menu_items), lojistik (couriers, orders, order_items), denetim (order_status_log) ve platform verileri.",
    # Slayt 7
    "InnoDB + utf8mb4 seçildi; user_wallets kilit çekişmesini önlemek için ayrıldı. order_items.unit_price/item_name ise menü zammında eski fişin bozulmaması için bilinçli snapshot olarak tekrar tutulur.",
    # Slayt 8
    "4-tablo INNER/LEFT JOIN (getOrderWithDetails) N+1 sorgusunu önler ve Gel-Al (courier_id NULL) siparişlerini korur; getDailyReport() tarih aralığıyla idx_orders_rest_date indeksini tam kullanır.",
    # Slayt 9
    "php bin/migrate.php veritabanını açıp schema_migrations üzerinden 001..003 SQL dosyalarını uygular; php bin/seed_db.php --fresh 10 kullanıcı, 7 restoran, 27 ürün, 4 kurye ve 4 siparişi idempotent yükler.",
    # Slayt 10
    "JSON'daki bool -> TINYINT(1), iç içe items[] -> 1:N order_items, tags[] -> JSON, user_profiles -> user_addresses + user_wallets, dosya sayacı -> AUTO_INCREMENT olarak MySQL şemasına taşındı.",
    # Slayt 11
    "5 MySql*Repository PDO sınıfı + RepositoryFactory ile servis kuralları korunarak geçildi; php bin/migrate.php 11 tabloyu kurar, bin/seed_db.php Aşama 2 verisinin birebir 1:1 aynısını MySQL'e yükler.",
    # Slayt 12
    "Çakışmalar DB katmanında engellenir: PDO beginTransaction/rollBack atomik kayıt sağlar, updateStatusConditional (WHERE status=:old) çift geçişi keser, active_orders_count+1 atomik sayaç çalışır.",
    # Slayt 13
    "PdoMySqlRepositoriesTest.php gerçek PDO sorgularıyla FK ihlalinde rollBack (0 yetim satır), 4-tablo JOIN + iptal hariç ciro (380 TL) ve eşzamanlı çift durum geçiş kilidini otomatik doğrular.",
    # Slayt 14
    "PDO prepare + EMULATE_PREPARES=false SQLi'yi engeller; backup_storage.sh cron/manuel çalışır (her istekte yedek alınmaz); MySQL otomatik mysqldump cron ve Rate-Limit üretim yol haritasındadır.",
    # Slayt 15
    "6 kanıtlı PDO/DB testi: FK rollBack (0 yetim satır), SQL Injection payload testi (' OR '1'='1, DROP TABLE, UNION), Optimistic Lock, tekil e-posta/kayıt, Bcrypt hash123 ve atomik cüzdan/takvim.",
    # Slayt 16
    "Uygulama katmanında kapatılan 6 somut açık (IDOR sahiplik, login.html prototip/XSS, e-posta hijack/admin kilidi, GET /logout CSRF, javascript: XSS/şube, fiyat/cüzdan/path traversal) veritabanını korur.",
    # Slayt 17
    "78 PHPUnit (350 doğrulama) içinde 11 PDO/Transaction/JOIN/SQLi testi yerelde SQLite :memory:, GitHub Actions CI'da ise canlı mysql:8.0 sunucusu üzerinde migrate + seed ile birlikte 0 hatayla koşar.",
    # Slayt 18
    "Veritabanı geçişinde yakalanan gerçek hatalar (HY093 çift :q parametresi, seed.sql Bcrypt uyuşmazlığı, cüzdan F5 düşümü, 2026-02-31 tarih kontrolü) çözüldü; 400/403 kural retleri beklenen davranıştır.",
    # Slayt 19
    "users.role ENUM(4) ile ayrılan her rolün DB yetkisi izoledir: Müşteri sipariş/cüzdan/yorum (IDOR), Restoran menu_items/restaurants/orders, Kurye orders/couriers, Yönetici tüm 11 tabloyu yönetir.",
    # Slayt 20
    "Yönetici paneli orders & restaurants üzerinden ciro/durum analitiği çıkarır, kurye yeniden atamada tek PDO transaction ile couriers.active_orders_count günceller ve order_status_log denetimini izler.",
    # Slayt 21
    "5 adımlı canlı demo tek akışta 8 tabloyu tetikler: users (giriş) -> orders, order_items, user_wallets (sipariş) -> menu_items (KDS) -> couriers (Haversine teslim) -> order_status_log (denetim).",
    # Slayt 22 (Canlı 4 Rol Ekranı)
    "4 rolün canlı ekranları tek giriş noktası public/index.php ve /api/* uçları üzerinden RepositoryFactory aracılığıyla doğrudan MySQL PDO (veya JSON yedeği) tablolarıyla eşzamanlı çalışır.",
    # Slayt 23 (YENİ — Canlı Veritabanı ve PDO Doğrulama Kanıtı)
    "Gerçek terminal çıktısı: PdoMySqlRepositoriesTest 11/11 (72 doğrulama, SQL Injection dahil), PHPUnit 78/78 (350 doğrulama), PHPStan L5 0 hata ve 11 InnoDB tablosu 1:1 tohum doğrulaması.",
    # Slayt 24
    "Süreçte karşılaşılan DB/kod sorunları (couriers.user_id NULL hidrasyonu, PHPStan inTransaction uyarısı, PRG çift sipariş engeli) giderilerek PDO ve JSON depoları arasında tam eşlik sağlandı.",
    # Slayt 25
    "AI önerileri DB katmanında eleştirel süzgeçten geçirildi: Aşama 2 SQLite dayatması ve Aşama 3 JSON silme önerisi reddedildi; ':q' HY093 ve yanlış seed.sql Bcrypt hash'i testlerle yakalanıp düzeltildi.",
    # Slayt 26
    "Aşama 1 ER planından Aşama 3 11 tablolu MySQL/PDO uygulamasına geçişte temel kazanım: Repository arayüzü servisleri izole tuttu, veri tutarlılığı ve eşzamanlılık doğrudan veritabanı katmanında çözüldü.",
    # Slayt 27
    "Cravelo Aşama 3 Final: 11 InnoDB Tablo · 3 Migration · 5 PDO Repository · Çift Sürücü (MySQL + JSON) · 384/384 Test (SQLi Dahil) · PHPStan Seviye 5 (0 Hata) · Canlı MySQL 8.0 CI.",
]


def load_detailed_speaker_notes(md_path: Path, expected_count: int):
    """docs/SUNUM_KONUSMA_NOTLARI.md içindeki '### Slayt N — ...' bölümlerini birebir PowerPoint notlarına yükler."""
    import re
    raw = md_path.read_text(encoding="utf-8")
    parts = re.split(r"(?m)^### Slayt \d+ — .+$", raw)
    # parts[0] üst başlık; parts[1:] her slaydın tam konuşma metni
    notes = []
    for chunk in parts[1:]:
        cleaned = re.sub(r"(?m)^---\s*$", "", chunk).strip()
        # Markdown **bold** ve `code` işaretlerini PowerPoint notlarında temiz düz okunur metne çevir
        cleaned = cleaned.replace("**", "").replace("`", "")
        cleaned = re.sub(r"\n{3,}", "\n\n", cleaned)
        notes.append(cleaned)
    assert len(notes) == expected_count, f"Not sayisi uyusmuyor: {len(notes)} != {expected_count}"
    return notes


def build() -> Path:
    prs = Presentation()
    prs.slide_width = Inches(SLIDE_W)
    prs.slide_height = Inches(SLIDE_H)

    builders = [
        s01_cover,
        s02_purpose_and_goals,
        s03_architecture_layer_swap,
        s04_er_old_vs_new,
        s05_er_visual_schema,
        s06_table_purposes,
        s07_schema_decisions,
        s08_joins_grouping_constraints,
        s09_setup_and_seed,
        s10_json_to_db_migration,
        s10b_json_migration_details,
        s11_concurrency,
        s12_db_test_examples,
        s13_security_backup_flood,
        s13b_db_security_tests,
        s13c_security_vulns_found_and_fixed,
        s14_test_results,
        s15_bugs_and_limits,
        s16_user_roles,
        s17_admin_panel,
        s18_demo_flow,
        s19_live_screens,
        s19b_db_proof_screen,
        s20_process_and_challenges,
        s21_ai_usage,
        s22_journey_and_lessons,
        s23_thanks,
    ]
    detailed_notes = load_detailed_speaker_notes(SPEAKER_NOTES_MD, TOTAL_SLIDES)
    assert len(builders) == TOTAL_SLIDES
    assert len(DB_STRIP_TEXTS) == TOTAL_SLIDES
    for idx, (fn, note, db_txt) in enumerate(zip(builders, detailed_notes, DB_STRIP_TEXTS), 1):
        fn(prs)
        slide = prs.slides[-1]
        is_dark_slide = idx in (1, TOTAL_SLIDES)
        if not is_dark_slide:
            fit_content_for_db_strip(slide, target_top_in=1.18, target_bottom_in=6.42)
            add_textbox(slide, SLIDE_W - MARGIN_X - 1.2, 7.19, 1.2, 0.24,
                        str(idx), size=9.0, color=C_DARK_GRAY, bold=True, align=PP_ALIGN.RIGHT)
        add_db_strip(slide, idx, db_txt, dark_slide=is_dark_slide)
        slide.notes_slide.notes_text_frame.text = note

    target = OUTPUT_PATH
    try:
        prs.save(str(target))
    except PermissionError:
        target = FALLBACK_OUTPUT_PATH
        prs.save(str(target))
        print(f"[WARN] {OUTPUT_PATH} baska bir programda (PowerPoint) acik; yedek olarak {target} yazildi.")

    avg_chars = sum(len(n) for n in detailed_notes) // len(detailed_notes)
    print(f"[OK] {target} olusturuldu ({len(prs.slides)} slayt + {TOTAL_SLIDES} detayli sunucu notu [ort. {avg_chars} kar.], {target.stat().st_size:,} bayt).")
    return target


def verify(pptx_path: Path):
    prs = Presentation(str(pptx_path))
    assert len(prs.slides) == TOTAL_SLIDES
    forbidden = ["gustogo", "tgo express", "@mimar-uye", "@vt-test-uye", "@ui-doc-uye", "berkay", "yusuf taha", "boran"]
    w_max, h_max = prs.slide_width, prs.slide_height
    oob = 0
    for idx, slide in enumerate(prs.slides, 1):
        texts = []
        for shp in slide.shapes:
            if shp.left < 0 or shp.top < 0 or (shp.left + shp.width) > w_max + 20000 or (shp.top + shp.height) > h_max + 20000:
                oob += 1
                print(f"[WARN] Slide {idx} shape out of bounds!")
            if shp.has_text_frame:
                texts.append(shp.text_frame.text)
            if shp.has_table:
                for row in shp.table.rows:
                    for cell in row.cells:
                        texts.append(cell.text)
        joined = "\n".join(texts)
        assert len(joined.strip()) > 30, f"Slayt {idx} cok bos!"
        low = joined.lower()
        for bad in forbidden:
            assert bad not in low, f"Slayt {idx} yasakli ifade iceriyor: {bad}"
    assert oob == 0, f"{oob} sekil sinir disinda!"
    print(f"[OK] Dogrulama gecti: {len(prs.slides)} slayt, 0 sinir tasmasi, 0 marka/kopya ihlali.")


if __name__ == "__main__":
    written = build()
    verify(written)
