"""Build the printable A4 activity-card PDF packs from activities.py.

Run:  python generate_products.py
Output goes to the products/ folder (ignored by git).
"""

import os
import sys
import unicodedata

from fpdf import FPDF

from activities import ACTIVITIES

OUTPUT_DIR = "products"
PAGE_W, PAGE_H = 210, 297
CARD_X, CARD_W, CARD_H = 10, 190, 136
CARD_Y = (7, 154)
CUT_Y = 148.5
MAX_FONT, MIN_FONT = 11.0, 6.5

CATEGORY_COLOURS = {
    "Movement": (231, 111, 81),
    "Confidence": (233, 160, 20),
    "Problem-solving": (42, 157, 143),
    "Independence": (69, 123, 157),
    "Creativity and connection": (155, 93, 175),
}
DEFAULT_COLOUR = (90, 90, 90)
CREAM = (255, 246, 232)
INK = (50, 45, 60)

# Candidate regular / bold / italic font files for Unicode text.
FONT_SETS = [
    ("C:/Windows/Fonts/arial.ttf", "C:/Windows/Fonts/arialbd.ttf", "C:/Windows/Fonts/ariali.ttf"),
    ("/Library/Fonts/Arial.ttf", "/Library/Fonts/Arial Bold.ttf", "/Library/Fonts/Arial Italic.ttf"),
    ("/System/Library/Fonts/Supplemental/Arial.ttf", "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
     "/System/Library/Fonts/Supplemental/Arial Italic.ttf"),
    ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
     "/usr/share/fonts/truetype/dejavu/DejaVuSans-Oblique.ttf"),
]
LATIN1_REPLACEMENTS = {
    "–": "-", "—": "-", "‘": "'", "’": "'", "“": '"', "”": '"',
    "…": "...", "\u00a0": " ", "\u200b": "",
}

PACKS = [
    {
        "file": "Little_Steps_Baby_Toddler_Pack_0_to_3.pdf",
        "title": "Baby & Toddler Play Pack",
        "ages": "Ages 0–3 years",
        "numbers": range(101, 176),
        "colour": (233, 120, 100),
        "intro": "75 gentle, screen-free play cards for babies and toddlers using everyday household items.",
        "guide": [
            "Stay within arm's reach of your baby or toddler at all times during every activity.",
            "Keep soft items such as scarves, blankets and soft toys away from a baby's face and never leave them unattended.",
            "Use only objects too large to fit inside a cardboard toilet-roll tube. Avoid small parts, buttons, coins, caps and batteries.",
            "Never use balloons, strings or ribbons. Any scarf or fabric must stay in your hands under constant control.",
            "Water play (if you add it) needs constant touch supervision. Babies can drown in very little water.",
            "Follow your child's lead. Every child develops at their own pace, so adapt or skip any card that doesn't feel right.",
            "Watch for tiredness and hunger. Stop an activity when your child is fussy, and try again another day.",
            "Tummy time and floor play only on a firm, flat, clean surface, away from stairs, cords and hot items.",
        ],
    },
    {
        "file": "Little_Steps_Preschool_Play_Pack_3_to_6.pdf",
        "title": "Preschool Play Pack",
        "ages": "Ages 3–6 years",
        "numbers": range(1, 101),
        "colour": (42, 157, 143),
        "intro": "100 fun, screen-free play cards for preschool children using everyday household items.",
        "guide": [
            "Always supervise young children during play, and stay close for active or outdoor activities.",
            "No climbing on furniture. Keep play on the floor or ground, and clear away tripping hazards first.",
            "Avoid small parts that could be a choking hazard, such as buttons, coins, marbles, small beads and dry beans.",
            "Balloon and water activities need an adult present at all times. Never let children chew or mouth balloons, and pick up burst pieces straight away.",
            "No sharp objects, hot items or plastic bags. An adult should prepare anything that needs cutting.",
            "Check for allergies before any activity that involves food, and use sun protection outdoors.",
            "Praise effort over results. Let your child lead, change the rules and make the activity their own.",
            "Adapt each card to your child's age and stage. Make it easier for younger children, or add the bonus challenge for older ones.",
        ],
    },
]


class Fonts:
    def __init__(self, pdf):
        self.pdf = pdf
        self.family = "helvetica"
        self.allowed = None
        for regular, bold, italic in FONT_SETS:
            if not os.path.exists(regular):
                continue
            from fontTools.ttLib import TTFont

            self.allowed = set(TTFont(regular, fontNumber=0).getBestCmap())
            pdf.add_font("Body", "", regular)
            pdf.add_font("Body", "B", bold if os.path.exists(bold) else regular)
            pdf.add_font("Body", "I", italic if os.path.exists(italic) else regular)
            self.family = "Body"
            break
        if self.allowed is None:
            print("Warning: no Unicode font found, falling back to Helvetica with plain-text replacements.")

    def clean(self, text):
        text = unicodedata.normalize("NFC", str(text))
        out = []
        for ch in text:
            if self.allowed is None:
                ch = LATIN1_REPLACEMENTS.get(ch, ch)
                if ch == "•":
                    ch = "*"
                out.append(ch if ord(ch) < 256 else "")
            elif ch == "\n" or ord(ch) in self.allowed:
                out.append(ch)
            else:
                out.append(LATIN1_REPLACEMENTS.get(ch, ""))
        return "".join(out)

    def has(self, ch):
        return self.allowed is None and ord(ch) < 256 or self.allowed is not None and ord(ch) in self.allowed


def age_label(ages):
    starts = [int(a[0]) for a in ages]
    ends = [int(a[2]) for a in ages]
    return f"{min(starts)}–{max(ends)} years"


class PackPDF(FPDF):
    def rounded_rect(self, x, y, w, h, r, style=""):
        self.rect(x, y, w, h, style=style, round_corners=True, corner_radius=r)


def new_pdf():
    pdf = PackPDF(orientation="P", unit="mm", format="A4")
    pdf.set_auto_page_break(False)
    pdf.set_margins(0, 0, 0)
    return pdf


def text_block(pdf, fonts, x, y, w, lh, text, dry):
    pdf.set_xy(x, y)
    return pdf.multi_cell(w, lh, fonts.clean(text), dry_run=dry, output="HEIGHT", new_x="LEFT", new_y="NEXT")


def layout_card(pdf, fonts, act, x, y, w, h, colour, size, draw):
    """Lay out one card at a font size. Returns the content bottom (mm). Draws only if draw=True."""
    fam = fonts.family
    pad = 5
    inner_w = w - 2 * pad
    lh = size * 0.48
    cy = y + 14 + 4

    if draw:
        pdf.set_fill_color(*colour)
        pdf.rect(x, y, w, 14, style="F")
        pdf.set_text_color(255, 255, 255)
        pdf.set_font(fam, "B", 14)
        pdf.set_xy(x + pad, y)
        pdf.cell(inner_w, 14, fonts.clean(f"#{act['number']}  {act['title']}"), align="L")

    # Meta chips
    chips = [
        act["category"],
        age_label(act["recommended_age"]),
        act["duration"],
        act["location"],
    ]
    pdf.set_font(fam, "B", size - 0.5)
    cx = x + pad
    for i, chip in enumerate(chips):
        label = fonts.clean(chip)
        cw = pdf.get_string_width(label) + 6
        if draw:
            if i == 0:
                pdf.set_fill_color(*colour)
                pdf.set_text_color(255, 255, 255)
            else:
                pdf.set_fill_color(*[int(c + (255 - c) * 0.82) for c in colour])
                pdf.set_text_color(*INK)
            pdf.rounded_rect(cx, cy, cw, 6, 3, style="F")
            pdf.set_xy(cx, cy)
            pdf.cell(cw, 6, label, align="C")
        cx += cw + 2.5
    cy += 6 + 3.5

    def section(label, body_fn):
        nonlocal cy
        if draw:
            pdf.set_text_color(*colour)
            pdf.set_font(fam, "B", size + 0.5)
            pdf.set_xy(x + pad, cy)
            pdf.cell(inner_w, lh + 0.5, fonts.clean(label.upper()))
        cy += lh + 0.8
        body_fn()
        cy += 1.6

    def plain(text, style=""):
        nonlocal cy
        pdf.set_font(fam, style, size)
        if draw:
            pdf.set_text_color(*INK)
        cy += text_block(pdf, fonts, x + pad, cy, inner_w, lh, text, not draw)

    def steps():
        nonlocal cy
        pdf.set_font(fam, "", size)
        for i, step in enumerate(act["instructions"], 1):
            if draw:
                pdf.set_text_color(*colour)
                pdf.set_font(fam, "B", size)
                pdf.set_xy(x + pad, cy)
                pdf.cell(5, lh, f"{i}.")
                pdf.set_font(fam, "", size)
                pdf.set_text_color(*INK)
            else:
                pdf.set_font(fam, "", size)
            cy += text_block(pdf, fonts, x + pad + 5, cy, inner_w - 5, lh, step, not draw)

    section("Materials", lambda: plain("  •  ".join(act["materials"])))
    section("Steps", steps)
    section("Skills developed", lambda: plain("  •  ".join(act["skills_developed"])))
    section("Bonus challenge", lambda: plain(act["bonus_challenge"], "I"))

    # Safety note box
    pdf.set_font(fam, "", size - 0.5)
    safety_h = text_block(pdf, fonts, x + pad + 3, 0, inner_w - 6, lh, act["safety_note"], True)
    box_h = safety_h + lh + 4
    if draw:
        pdf.set_fill_color(255, 238, 214)
        pdf.set_draw_color(*colour)
        pdf.set_line_width(0.3)
        pdf.set_dash_pattern()
        pdf.rounded_rect(x + pad, cy, inner_w, box_h, 2, style="DF")
        pdf.set_text_color(*colour)
        pdf.set_font(fam, "B", size - 0.5)
        pdf.set_xy(x + pad + 3, cy + 1.5)
        pdf.cell(inner_w - 6, lh, "SAFETY NOTE")
        pdf.set_text_color(*INK)
        pdf.set_font(fam, "", size - 0.5)
        text_block(pdf, fonts, x + pad + 3, cy + 1.5 + lh, inner_w - 6, lh, act["safety_note"], False)
    cy += box_h
    return cy


def draw_card(pdf, fonts, act, x, y, w, h):
    colour = CATEGORY_COLOURS.get(act["category"], DEFAULT_COLOUR)
    size = MAX_FONT
    while size >= MIN_FONT:
        bottom = layout_card(pdf, fonts, act, x, y, w, h, colour, size, draw=False)
        if bottom <= y + h - 3:
            break
        size = round(size - 0.25, 2)
    else:
        raise RuntimeError(f"Activity #{act['number']} does not fit on a card even at {MIN_FONT}pt")

    layout_card(pdf, fonts, act, x, y, w, h, colour, size, draw=True)
    # Dashed cut outline
    pdf.set_draw_color(150, 150, 150)
    pdf.set_line_width(0.25)
    pdf.set_dash_pattern(dash=2, gap=1.6)
    pdf.rect(x, y, w, h)
    pdf.set_dash_pattern()
    return size


def draw_cut_guides(pdf, fonts):
    pdf.set_draw_color(150, 150, 150)
    pdf.set_line_width(0.25)
    pdf.set_dash_pattern(dash=2, gap=1.6)
    pdf.line(4, CUT_Y, PAGE_W - 4, CUT_Y)
    pdf.set_dash_pattern()
    pdf.set_font(fonts.family, "I", 6)
    pdf.set_text_color(150, 150, 150)
    label = "cut here"
    lw = pdf.get_string_width(label) + 3
    pdf.set_fill_color(255, 255, 255)
    pdf.rect(PAGE_W / 2 - lw / 2, CUT_Y - 1.6, lw, 3.2, style="F")
    pdf.set_xy(PAGE_W / 2 - lw / 2, CUT_Y - 1.6)
    pdf.cell(lw, 3.2, label, align="C")


def cover_page(pdf, fonts, pack, count):
    fam = fonts.family
    colour = pack["colour"]
    pdf.add_page()
    pdf.set_fill_color(*CREAM)
    pdf.rect(0, 0, PAGE_W, PAGE_H, style="F")
    pdf.set_fill_color(*colour)
    pdf.rect(0, 0, PAGE_W, 120, style="F")

    for (cx, cy, d, col) in [
        (-15, 70, 60, (255, 255, 255)), (160, -15, 70, (255, 255, 255)),
        (150, 80, 40, (233, 160, 20)), (20, 10, 28, (233, 160, 20)),
    ]:
        pdf.set_fill_color(*[int(c * 0.35 + base * 0.65) for c, base in zip(col, colour)])
        pdf.ellipse(cx, cy, d, d, style="F")

    pdf.set_text_color(255, 255, 255)
    pdf.set_font(fam, "B", 40)
    pdf.set_xy(0, 38)
    pdf.cell(PAGE_W, 18, fonts.clean("Little Steps Studio"), align="C")
    pdf.set_font(fam, "I", 16)
    pdf.set_xy(0, 60)
    pdf.cell(PAGE_W, 10, fonts.clean("Play, learn and grow together."), align="C")

    pdf.set_text_color(*INK)
    pdf.set_font(fam, "B", 30)
    pdf.set_xy(15, 140)
    pdf.multi_cell(PAGE_W - 30, 14, fonts.clean(pack["title"]), align="C", new_x="LEFT", new_y="NEXT")
    pdf.set_text_color(*colour)
    pdf.set_font(fam, "B", 22)
    pdf.set_x(15)
    pdf.cell(PAGE_W - 30, 14, fonts.clean(pack["ages"]), align="C", new_x="LEFT", new_y="NEXT")
    pdf.set_text_color(*INK)
    pdf.set_font(fam, "", 13)
    pdf.set_xy(25, pdf.get_y() + 8)
    pdf.multi_cell(PAGE_W - 50, 7, fonts.clean(pack["intro"]), align="C", new_x="LEFT", new_y="NEXT")

    # Category colour dots legend
    y = 215
    pdf.set_font(fam, "B", 10)
    x = 22
    for name, col in CATEGORY_COLOURS.items():
        label = fonts.clean(name)
        w = pdf.get_string_width(label) + 12
        pdf.set_fill_color(*col)
        pdf.rounded_rect(x, y, w, 8, 4, style="F")
        pdf.set_text_color(255, 255, 255)
        pdf.set_xy(x, y)
        pdf.cell(w, 8, label, align="C")
        x += w + 3
        if x > PAGE_W - 60 and name != list(CATEGORY_COLOURS)[-1]:
            x, y = 22, y + 11
    pdf.set_text_color(120, 110, 125)
    pdf.set_font(fam, "", 9)
    pdf.set_xy(0, 275)
    pdf.cell(PAGE_W, 5, fonts.clean(f"{count} printable activity cards  •  Print on A4, cut along the dashed lines"),
             align="C")


def guide_page(pdf, fonts, pack):
    fam = fonts.family
    colour = pack["colour"]
    pdf.add_page()
    pdf.set_fill_color(*colour)
    pdf.rect(0, 0, PAGE_W, 34, style="F")
    pdf.set_text_color(255, 255, 255)
    pdf.set_font(fam, "B", 24)
    pdf.set_xy(0, 8)
    pdf.cell(PAGE_W, 12, fonts.clean("Parent Safety & Play Guide"), align="C")
    pdf.set_font(fam, "I", 12)
    pdf.set_xy(0, 21)
    pdf.cell(PAGE_W, 8, fonts.clean("Please read before you start playing"), align="C")

    y = 46
    pdf.set_font(fam, "B", 13)
    pdf.set_text_color(*colour)
    pdf.set_xy(18, y)
    pdf.cell(0, 8, fonts.clean("Safety first"))
    y += 11
    for item in pack["guide"]:
        pdf.set_fill_color(*colour)
        pdf.ellipse(19, y + 2.2, 2.6, 2.6, style="F")
        pdf.set_text_color(*INK)
        pdf.set_font(fam, "", 11)
        y += text_block(pdf, fonts, 25, y, PAGE_W - 43, 5.8, item, False) + 3

    y += 4
    pdf.set_font(fam, "B", 13)
    pdf.set_text_color(*colour)
    pdf.set_xy(18, y)
    pdf.cell(0, 8, fonts.clean("How to use your cards"))
    y += 11
    tips = [
        "Print on A4 paper at 100% (Actual size). Thicker paper or card makes the cards last longer.",
        "Cut along the dashed lines, then keep your favourites in a box or a pouch.",
        "Choose a card, gather the materials, and let your child help set things up.",
        "Follow the steps, then try the bonus challenge when your child is ready.",
    ]
    for item in tips:
        pdf.set_fill_color(233, 160, 20)
        pdf.ellipse(19, y + 2.2, 2.6, 2.6, style="F")
        pdf.set_text_color(*INK)
        pdf.set_font(fam, "", 11)
        y += text_block(pdf, fonts, 25, y, PAGE_W - 43, 5.8, item, False) + 3

    if y > 270:
        raise RuntimeError("Guide page content overflows the page")
    pdf.set_text_color(120, 110, 125)
    pdf.set_font(fam, "I", 8.5)
    pdf.set_xy(15, 278)
    pdf.multi_cell(PAGE_W - 30, 4.5, fonts.clean(
        "© Little Steps Studio. For personal and family use only. Please do not copy, share or resell. "
        "These activities are general play ideas and do not replace professional advice."),
        align="C", new_x="LEFT", new_y="NEXT")


def build_pack(pack, activities):
    pdf = new_pdf()
    pdf.set_title(f"Little Steps Studio - {pack['title']}")
    pdf.set_author("Little Steps Studio")
    pdf.set_subject("Printable screen-free play activity cards")
    fonts = Fonts(pdf)

    cover_page(pdf, fonts, pack, len(activities))
    guide_page(pdf, fonts, pack)

    sizes = []
    for i in range(0, len(activities), 2):
        pdf.add_page()
        pair = activities[i:i + 2]
        for slot, act in enumerate(pair):
            sizes.append(draw_card(pdf, fonts, act, CARD_X, CARD_Y[slot], CARD_W, CARD_H))
        draw_cut_guides(pdf, fonts)
        pdf.set_text_color(150, 150, 150)
        pdf.set_font(fonts.family, "", 6.5)
        pdf.set_xy(0, 291.5)
        pdf.cell(PAGE_W, 4, fonts.clean("Little Steps Studio  •  Play, learn and grow together.  •  "
                                        "Always supervise young children during play."), align="C")

    os.makedirs(OUTPUT_DIR, exist_ok=True)
    path = os.path.join(OUTPUT_DIR, pack["file"])
    pdf.output(path)
    return path, pdf.page_no(), min(sizes), max(sizes)


def main():
    by_number = {a["number"]: a for a in ACTIVITIES}
    for pack in PACKS:
        acts = [by_number[n] for n in pack["numbers"]]
        path, pages, lo, hi = build_pack(pack, acts)
        print(f"{path}: {len(acts)} cards, {pages} pages, card font {lo}-{hi}pt, "
              f"{os.path.getsize(path) / 1024:.0f} KB")


if __name__ == "__main__":
    sys.exit(main())
