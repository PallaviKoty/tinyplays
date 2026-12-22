"""Little Steps Studio - Streamlit app: activity finder, favourites and parent tips."""

import html
import random
from pathlib import Path
from typing import Literal

import streamlit as st

from activities import (
    ACTIVITIES,
    ALL_AGE_GROUPS,
    ANY_CATEGORY,
    CATEGORIES,
    DURATION_OPTIONS,
    LOCATION_OPTIONS,
)

st.set_page_config(page_title="TinyPlays | Little Steps Studio", page_icon="🧸", layout="centered")

ASSETS = Path(__file__).with_name("assets")
GARDEN = ("play-garden.svg", "A smiling bunny flies a paper kite in a sunny garden.")
BLOCKS = ("block-corner.svg", "A bear puts a yellow roof on a tower of colourful blocks.")
PAINTING = ("paint-picnic.svg", "A fox paints a rainbow on a picnic blanket.")
ACTIVITY_ART = {
    "Movement": GARDEN,
    "Confidence": GARDEN,
    "Problem-solving": BLOCKS,
    "Independence": BLOCKS,
    "Creativity and connection": PAINTING,
}
CATEGORY_BADGES = {
    "Movement": "orange",
    "Confidence": "violet",
    "Problem-solving": "blue",
    "Independence": "green",
    "Creativity and connection": "red",
}

# Pill colours for each category: (background, text) - all high contrast
CATEGORY_COLOURS = {
    "Movement": ("#B94419", "#FFFFFF"),
    "Confidence": ("#6F42C1", "#FFFFFF"),
    "Problem-solving": ("#0B7285", "#FFFFFF"),
    "Independence": ("#267637", "#FFFFFF"),
    "Creativity and connection": ("#C2255C", "#FFFFFF"),
}

SAMPLE_CSS = """
<style>
.print-card .lss-pill {
    display: inline-block; padding: 0.25rem 0.8rem; border-radius: 999px;
    font-size: 0.85rem; font-weight: 700; margin-bottom: 0.4rem;
}

/* Free 5-Card Sample (printable) */
.no-print {
    background: #FFF4E6; border: 2px dashed #FF6B5B; border-radius: 12px;
    padding: 0.9rem 1rem; margin-bottom: 1rem; color: #2D3142;
}
.print-cover {
    background: #FFE8D9; color: #35283A;
    border-radius: 16px; padding: 1.4rem 1.2rem; text-align: center; margin-bottom: 1rem;
}
.print-cover h2 { margin: 0; padding: 0; font-size: 1.6rem; color: inherit; }
.print-cover .tagline { margin: 0.3rem 0 0; font-size: 1.1rem; font-weight: 600; color: inherit; }
.print-cover .note { margin: 0.5rem 0 0; font-size: 0.95rem; color: inherit; }
.print-card {
    background: #FFFFFF; border: 1px solid #F3D9B8; border-radius: 16px;
    padding: 1.1rem 1.2rem; margin-bottom: 1.2rem; color: #2D3142;
    break-inside: avoid; page-break-inside: avoid;
}
.print-card h3 { margin: 0.2rem 0 0.3rem; padding: 0; font-size: 1.3rem; color: #2D3142; }
.print-card .meta { color: #495057; font-size: 0.95rem; margin-bottom: 0.5rem; }
.print-card h4 { margin: 0.6rem 0 0.2rem; padding: 0; font-size: 1rem; color: #A53E32; }
.print-card ul, .print-card ol { margin: 0.1rem 0 0.2rem; padding-left: 1.3rem; }
.print-card .bonus { background: #E7F5FF; border-radius: 10px; padding: 0.5rem 0.7rem; margin-top: 0.6rem; }
.print-card .safety { background: #FFF3BF; border-radius: 10px; padding: 0.5rem 0.7rem; margin-top: 0.5rem; }
.print-footer {
    text-align: center; color: #495057; font-size: 0.9rem; padding-top: 0.8rem;
    border-top: 2px solid #F3D9B8; break-inside: avoid; page-break-inside: avoid;
}

@media print {
    header, [data-testid="stHeader"], [data-testid="stToolbar"], [data-testid="stDecoration"],
    [data-testid="stSidebar"], [data-testid="stTabs"] [role="tablist"],
    div[data-baseweb="tab-list"], .no-print, .st-key-studio_heading {
        display: none !important;
    }
    * { -webkit-print-color-adjust: exact; print-color-adjust: exact; }
    .block-container { max-width: 100% !important; padding: 0 !important; }
    .print-cover { margin-bottom: 0.8cm; }
    .print-card {
        break-inside: avoid; page-break-inside: avoid;
        margin-bottom: 0.8cm; padding: 0.6cm;
    }
}
</style>
"""


def show_illustration(art: tuple[str, str], width: int | Literal["stretch"] = "stretch"):
    filename, description = art
    st.image(str(ASSETS / filename), alt=description, width=width)


def category_pill_html(category):
    """Return a coloured pill badge for a category."""
    background, text_colour = CATEGORY_COLOURS.get(category, ("#495057", "#FFFFFF"))
    return (f'<span class="lss-pill" style="background:{background};'
            f'color:{text_colour};">{category}</span>')


def minutes_from_text(duration_text):
    """Turn '15 minutes' into the number 15."""
    return int(duration_text.split()[0])


def find_matching_activities(age, location, available_time, category):
    """Return activities that match all four filters.

    - Age: the chosen age group must be one the activity supports.
    - Location: 'Either' (chosen) matches everything; otherwise the activity
      must be that location or 'Either'.
    - Time: the activity must fit within the available time.
    - Category: 'Any category' matches everything.
    """
    available_minutes = minutes_from_text(available_time)
    return [
        activity
        for activity in ACTIVITIES
        if age in activity["recommended_age"]
        and (location == "Either" or activity["location"] in (location, "Either"))
        and minutes_from_text(activity["duration"]) <= available_minutes
        and (category == ANY_CATEGORY or activity["category"] == category)
    ]


def get_favourites():
    """Return the saved activity numbers (safe even if session_state was reset)."""
    if "favourites" not in st.session_state:
        st.session_state.favourites = []
    return st.session_state.favourites


def toggle_favourite(activity_number):
    """Add the activity to favourites, or remove it if already saved."""
    favourites = get_favourites()
    if activity_number in favourites:
        favourites.remove(activity_number)
    else:
        favourites.append(activity_number)


def find_activity_by_number(activity_number):
    """Look up an activity by its number; returns None if not found."""
    return next((a for a in ACTIVITIES if a["number"] == activity_number), None)


def show_activity_card(activity, key_prefix):
    """Display one activity inside a bordered card with a favourite button."""
    with st.container(border=True):
        category = activity["category"]
        details, scene = st.columns([3, 2], vertical_alignment="center")
        with details:
            st.badge(category, color=CATEGORY_BADGES[category])
            st.subheader(f"#{activity['number']} {activity['title']}")
            st.caption(
                f"Ages: {', '.join(activity['recommended_age'])} · "
                f"{activity['duration']} · {activity['location']}"
            )
        with scene:
            show_illustration(ACTIVITY_ART[category], width=280)
        st.markdown("**Materials**")
        st.markdown("\n".join(f"- {item}" for item in activity["materials"]))
        st.markdown("**Steps**")
        st.markdown("\n".join(f"{i}. {s}" for i, s in enumerate(activity["instructions"], 1)))
        st.markdown("**Skills developed:** " + ", ".join(activity["skills_developed"]))
        st.info(f"⭐ Bonus challenge: {activity['bonus_challenge']}")
        if activity["safety_note"]:
            st.warning(f"🛟 Safety: {activity['safety_note']}")
        is_saved = activity["number"] in get_favourites()
        st.button(
            "💛 Saved in Favourites (Remove)" if is_saved else "🤍 Save to Favourites",
            key=f"{key_prefix}_fav_{activity['number']}",
            on_click=toggle_favourite,
            args=(activity["number"],),
        )


def show_finder_tab():
    with st.container(border=True):
        copy, scene = st.columns([3, 2], vertical_alignment="center")
        with copy:
            st.header("What shall we play today?", anchor=False)
            st.markdown("Find a screen-free activity for ages 0–6 using things you already have at home.")
        with scene:
            show_illustration(GARDEN, width=300)

    with st.container(border=True):
        st.subheader("Choose your playtime", anchor=False)
        left, right = st.columns(2)
        with left:
            age = st.selectbox("Child's age", ALL_AGE_GROUPS, index=None, placeholder="Choose an age", key="play_age")
            location = st.radio("Location", LOCATION_OPTIONS, index=None, horizontal=True, key="play_location")
        with right:
            category = st.selectbox("Category", [ANY_CATEGORY] + CATEGORIES, key="play_category")
            minutes = st.radio("Available time", DURATION_OPTIONS, index=None, horizontal=True, key="play_time")
        search = st.button("Find an Activity", type="primary", width="stretch", key="find_activity")

    if search:
        if None in (age, location, minutes):
            st.session_state["current_number"] = None
            st.session_state["missing_filters"] = True
        else:
            st.session_state["missing_filters"] = False
            matches = find_matching_activities(age, location, minutes, category)
            # Store only numbers so the data stays simple and safe
            st.session_state["match_numbers"] = [a["number"] for a in matches]
            st.session_state["current_number"] = random.choice(matches)["number"] if matches else None
            st.session_state["searched"] = True

    if st.session_state.get("missing_filters"):
        st.info("👋 Pick an age, location and time above, then press the button!")
        return

    if not st.session_state.get("searched"):
        st.info("🌈 Choose your options above and we'll find a fun activity for you.")
        return

    match_numbers = st.session_state.get("match_numbers", [])
    current = find_activity_by_number(st.session_state.get("current_number"))
    if not match_numbers or current is None:
        st.warning(
            "😕 We couldn't find an activity for all those choices.\n\n"
            "Try relaxing one filter: set **Location** to \"Either\", "
            "set **Category** to \"Any category\", or choose a longer time."
        )
        return

    show_activity_card(current, key_prefix="finder")

    if len(match_numbers) > 1:
        if st.button("Find another activity", key="another_activity"):
            others = [n for n in match_numbers if n != current["number"]]
            st.session_state["current_number"] = random.choice(others)
            st.rerun()
    else:
        st.caption("✨ This is the only exact match for these choices. "
                   "Try a different filter to see more ideas!")

    st.caption(
        "Want all 175 activities as ready-to-print A4 play cards? Open the **Printable Packs** tab.",
    )


def show_favourites_tab():
    st.header("My Favourites")
    saved = [a for a in map(find_activity_by_number, get_favourites()) if a]
    if not saved:
        st.info("💛 Nothing saved yet. Tap \"Save to Favourites\" on an activity "
                "you love and it will appear here.")
        return
    for activity in saved:
        with st.expander(f"#{activity['number']} {activity['title']}"):
            show_activity_card(activity, key_prefix="favourites")


def show_about_tab():
    st.header("About Little Steps Studio")
    st.write(
        "Little Steps Studio helps parents of children aged 0–6 find simple, "
        "screen-free, low-prep play ideas using everyday household items. "
        "No special equipment, no long preparation — just time together."
    )
    show_illustration(PAINTING, width=320)
    st.subheader("Quick tips for busy parents")
    st.markdown(
        "- 🧒 **Follow your child's lead.** If they want to change the game, go with it.\n"
        "- ⏱ **Keep it short.** Ten happy minutes beat twenty tired ones.\n"
        "- 🌟 **Celebrate effort, not perfection.** Say \"I love how hard you tried!\"\n"
        "- 👀 **Stay close.** Supervise play, especially with balloons, small items or active games.\n"
        "- 🧹 **Check the space.** Clear tripping hazards and keep small objects away from mouths."
    )


SAMPLE_ACTIVITY_NUMBERS = [3, 9, 14, 20, 25]

PRINTABLE_PACKS = [
    {
        "title": "Baby & Toddler Play Deck (Ages 0–3)",
        "description": "75 gentle, safety-checked sensory, bonding, and movement cards for babies and toddlers.",
        "saving": "",
        "button": "Get the 0–3 Deck (SGD 7.90)",
        "url": "https://payhip.com/b/p8BRj",
        "art": BLOCKS,
    },
    {
        "title": "Preschool Play Deck (Ages 3–6)",
        "description": "100 screen-free, low-prep activity cards covering movement, confidence, "
                       "problem-solving, independence, and creativity.",
        "saving": "",
        "button": "Get the 3–6 Deck (SGD 7.90)",
        "url": "https://payhip.com/b/2AXzS",
        "art": GARDEN,
    },
    {
        "title": "Complete Early Years Bundle (Ages 0–6)",
        "description": "All 175 printable activity cards (0–3 + 3–6 decks together) — "
                       "best value for growing families and siblings.",
        "saving": "Save SGD 2.90",
        "button": "Get the Complete Bundle (SGD 12.90)",
        "url": "https://payhip.com/b/2KzoX",
        "art": PAINTING,
    },
]


def show_packs_tab():
    st.header("Printable play card decks")
    st.markdown(
        "Print these A4 decks at home, cut out the cards, and keep them handy for screen-free play."
    )
    with st.grid(3, min_column_width=210):
        for pack in PRINTABLE_PACKS:
            with st.container(border=True, height="stretch"):
                show_illustration(pack["art"])
                st.subheader(pack["title"], anchor=False)
                st.markdown(pack["description"])
                st.space("stretch")
                if pack["saving"]:
                    st.badge(pack["saving"], color="green")
                st.link_button(pack["button"], pack["url"], width="stretch", wrap=True)
    st.caption(
        "Instant digital PDF download · Prints on standard A4 paper · Uses everyday household items"
    )


def printable_card_html(activity):
    """Return a self-contained HTML card for one activity (print-friendly)."""
    esc = html.escape
    materials = "".join(f"<li>{esc(m)}</li>" for m in activity["materials"])
    steps = "".join(f"<li>{esc(s)}</li>" for s in activity["instructions"])
    safety = (f'<div class="safety"><strong>🛟 Safety note:</strong> '
              f'{esc(activity["safety_note"])}</div>') if activity["safety_note"] else ""
    return (
        '<div class="print-card">'
        f'{category_pill_html(esc(activity["category"]))}'
        f'<h3>#{activity["number"]} {esc(activity["title"])}</h3>'
        f'<div class="meta">👧 <strong>Age:</strong> {esc(", ".join(activity["recommended_age"]))} · '
        f'⏱ <strong>Duration:</strong> {esc(activity["duration"])} · '
        f'📍 <strong>Location:</strong> {esc(activity["location"])}</div>'
        f'<h4>Materials</h4><ul>{materials}</ul>'
        f'<h4>Steps</h4><ol>{steps}</ol>'
        f'<h4>Skills developed</h4><div>{esc(", ".join(activity["skills_developed"]))}</div>'
        f'<div class="bonus"><strong>⭐ Bonus challenge:</strong> {esc(activity["bonus_challenge"])}</div>'
        f'{safety}'
        '</div>'
    )


def show_sample_tab():
    st.html(SAMPLE_CSS)
    st.markdown(
        '<div class="no-print">🖨️ To export this 5-card sample as a PDF, press '
        '<strong>Ctrl + P</strong> (or <strong>Cmd + P</strong> on Mac) and choose '
        '\'Save as PDF\' as the destination. Tip: Disable \'Headers and footers\' in '
        'browser print settings for the cleanest look.</div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div class="print-cover"><h2>Little Steps Studio — Free 5-Card Play Sample</h2>'
        '<p class="tagline">Play, learn and grow together.</p>'
        '<p class="note">5 simple, screen-free activities for children aged 0–6 '
        'using everyday household items.</p></div>',
        unsafe_allow_html=True,
    )
    cards = [a for a in map(find_activity_by_number, SAMPLE_ACTIVITY_NUMBERS) if a]
    for activity in cards:
        st.markdown(printable_card_html(activity), unsafe_allow_html=True)
    st.markdown(
        '<div class="print-footer">Little Steps Studio • Play, learn and grow together. • '
        'Always supervise young children during play.</div>',
        unsafe_allow_html=True,
    )


def main():
    with st.container(key="studio_heading", gap=None):
        st.caption("Little Steps Studio")
        st.title("TinyPlays", anchor=False)
    favourite_count = len(get_favourites())
    favourites_label = f"My Favourites ({favourite_count})" if favourite_count else "My Favourites"
    finder_tab, favourites_tab, about_tab, sample_tab, packs_tab = st.tabs(
        ["Activity Finder", favourites_label, "About & Parent Tips", "Free 5-Card Sample", "Printable Packs"]
    )
    with finder_tab:
        show_finder_tab()
    with favourites_tab:
        show_favourites_tab()
    with about_tab:
        show_about_tab()
    with sample_tab:
        show_sample_tab()
    with packs_tab:
        show_packs_tab()


main()
