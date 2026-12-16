
import streamlit as st
import hashlib
from supabase import create_client

# UI-only helpers (countdown, safe text, Santa image)
import html
import base64
from datetime import date
from pathlib import Path

# ---------------- PAGE CONFIG ----------------

st.set_page_config(
    page_title="Christmas Gift Exchange",
    page_icon="🎄",
    layout="centered"
)

# ---------------- DATABASE ----------------

@st.cache_resource
def connect_database():
    return create_client(
        st.secrets["SUPABASE_URL"],
        st.secrets["SUPABASE_KEY"]
    )

try:
    supabase = connect_database()
except Exception:
    st.error("Unable to connect. Please try again later.")
    st.stop()


def hash_code(code):
    return hashlib.sha256(code.encode()).hexdigest()


# ---------------- BACKGROUND MUSIC ----------------
# Loaded first (before the large images/styles) so it starts as early as
# possible, and kept at the top so it stays mounted and keeps playing when
# the page reruns after a code is submitted.

MUSIC_PATH = (
    Path(__file__).parent / "music"
    / "Michael_Buble_-_Holly_Jolly_Christmas_minus_P-3_(mp3.pm).mp3"
)

MUSIC_PLAYER_HTML = """
<div class="xmas-music-anchor"></div>
<style>
/* hide Streamlit's own audio bar: our round button controls it */
[data-testid="stElementContainer"]:has([data-testid="stAudio"]),
[data-testid="stElementContainer"]:has(.xmas-music-anchor) {
    position: absolute !important;
    width: 1px !important;
    height: 1px !important;
    overflow: hidden !important;
    opacity: 0 !important;
    pointer-events: none !important;
}

#xmas-music-btn {
    position: fixed;
    right: 20px;
    bottom: 20px;
    z-index: 10000;
    width: 62px;
    height: 62px;
    border-radius: 50%;
    border: 3px solid #fff;
    outline: 3px solid #c0392b;
    background: radial-gradient(circle at 35% 30%, #e0533f, #c0392b 60%, #a52f23);
    box-shadow: 0 10px 22px rgba(92, 53, 25, 0.35);
    display: flex;
    align-items: center;
    justify-content: center;
    cursor: pointer;
    padding: 0;
    transition: transform 0.15s ease, background 0.2s ease, outline-color 0.2s ease;
    -webkit-tap-highlight-color: transparent;
}
#xmas-music-btn:hover { transform: scale(1.07); }
#xmas-music-btn:active { transform: scale(0.94); }
#xmas-music-btn svg {
    width: 28px;
    height: 28px;
    fill: #fff;
    position: relative;
    z-index: 1;
}

/* dashed "record" ring that spins while music plays */
#xmas-music-btn::after {
    content: "";
    position: absolute;
    inset: 5px;
    border-radius: 50%;
    border: 2px dashed rgba(255, 255, 255, 0.75);
}
#xmas-music-btn.is-playing::after {
    animation: xmasSpin 6s linear infinite;
}

/* muted / not playing: warm brown, like the theme's other buttons */
#xmas-music-btn.is-off {
    background: radial-gradient(circle at 35% 30%, #94603a, #7a4a2a 60%, #5c3519);
    outline-color: #7a4a2a;
}

/* browser blocked autoplay: pulse + "tap for music" bubble */
#xmas-music-btn.needs-tap { animation: xmasPulse 1.6s ease-in-out infinite; }
#xmas-music-btn .xmas-hint {
    display: none;
    position: absolute;
    right: 74px;
    top: 50%;
    transform: translateY(-50%);
    white-space: nowrap;
    background: #fdf6ec;
    color: #7a4a2a;
    border: 2px solid #fff;
    border-radius: 999px;
    padding: 6px 12px;
    font: 700 13px 'Nunito', sans-serif;
    box-shadow: 0 6px 14px rgba(92, 53, 25, 0.2);
}
#xmas-music-btn.needs-tap .xmas-hint { display: block; }

@keyframes xmasSpin { to { transform: rotate(360deg); } }
@keyframes xmasPulse {
    0%, 100% { box-shadow: 0 10px 22px rgba(92, 53, 25, 0.35), 0 0 0 0 rgba(192, 57, 43, 0.5); }
    50%      { box-shadow: 0 10px 22px rgba(92, 53, 25, 0.35), 0 0 0 14px rgba(192, 57, 43, 0); }
}
@media (max-width: 640px) {
    #xmas-music-btn { right: 14px; bottom: 14px; width: 54px; height: 54px; }
    #xmas-music-btn svg { width: 24px; height: 24px; }
    #xmas-music-btn .xmas-hint { right: 64px; }
}
@media (prefers-reduced-motion: reduce) {
    #xmas-music-btn, #xmas-music-btn::after { animation: none !important; }
}
</style>
<script>
(function () {
    var STORE_KEY = "xmasMusicMuted";
    var ICON_ON =
        '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 9v6h4l5 5V4L7 9H3z"/>' +
        '<path d="M16.5 12a4.5 4.5 0 0 0-2.5-4v8a4.5 4.5 0 0 0 2.5-4z"/>' +
        '<path d="M14 3.2v2.1a7 7 0 0 1 0 13.4v2.1a9 9 0 0 0 0-17.6z"/></svg>';
    var ICON_OFF =
        '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 9v6h4l5 5V4L7 9H3z"/>' +
        '<path d="M16.6 8.2l-1.4 1.4 2.4 2.4-2.4 2.4 1.4 1.4 2.4-2.4 2.4 2.4 1.4-1.4-2.4-2.4 2.4-2.4-1.4-1.4-2.4 2.4z"/></svg>';

    function userMuted() {
        try { return localStorage.getItem(STORE_KEY) === "1"; } catch (e) { return false; }
    }
    function setUserMuted(value) {
        try { localStorage.setItem(STORE_KEY, value ? "1" : "0"); } catch (e) {}
    }
    function getAudio() {
        return document.querySelector('audio[data-testid="stAudio"]') ||
               document.querySelector('[data-testid="stAudio"] audio');
    }

    function render() {
        var btn = document.getElementById("xmas-music-btn");
        if (!btn) return;
        var audio = getAudio();
        var playing = !!audio && !audio.paused && !audio.muted;
        btn.classList.toggle("is-playing", playing);
        btn.classList.toggle("is-off", !playing);
        btn.classList.toggle("needs-tap", !!audio && audio.paused && !userMuted());
        btn.setAttribute("aria-label", playing ? "Mute music" : "Play music");
        btn.setAttribute("aria-pressed", playing ? "true" : "false");
        btn.title = playing ? "Mute music" : "Play music";
        btn.querySelector(".xmas-icon").innerHTML = playing ? ICON_ON : ICON_OFF;
    }

    function tryPlay() {
        var audio = getAudio();
        if (!audio) return;
        audio.loop = true;
        audio.volume = 0.6;
        audio.muted = userMuted();
        if (userMuted()) { render(); return; }
        var attempt = audio.play();
        if (attempt && attempt.then) {
            attempt.then(render, render);
        } else {
            render();
        }
    }

    // Only set up once per page, even if Streamlit reruns the script
    if (!window.__xmasMusicSetup) {
        window.__xmasMusicSetup = true;

        var btn = document.createElement("button");
        btn.id = "xmas-music-btn";
        btn.type = "button";
        btn.innerHTML = '<span class="xmas-icon"></span><span class="xmas-hint">Tap for music 🎄</span>';
        btn.addEventListener("click", function (event) {
            event.stopPropagation();
            var audio = getAudio();
            if (!audio) return;
            if (audio.paused || audio.muted) {
                setUserMuted(false);
                audio.muted = false;
                audio.loop = true;
                var attempt = audio.play();
                if (attempt && attempt.then) attempt.then(render, render);
            } else {
                setUserMuted(true);
                audio.muted = true;
            }
            render();
        });
        document.body.appendChild(btn);

        // Autoplay blocked? Start on the very first tap / click / key anywhere
        var unlockEvents = ["pointerdown", "touchstart", "keydown"];
        function unlock(event) {
            if (event.target && event.target.closest && event.target.closest("#xmas-music-btn")) return;
            var audio = getAudio();
            if (!audio || userMuted() || !audio.paused) return;
            audio.muted = false;
            var attempt = audio.play();
            if (attempt && attempt.then) attempt.then(render, render);
        }
        unlockEvents.forEach(function (name) {
            document.addEventListener(name, unlock, true);
        });

        // Keep the button in sync with the audio (media events don't bubble,
        // so listen in the capture phase)
        ["play", "playing", "pause", "volumechange", "ended"].forEach(function (name) {
            document.addEventListener(name, render, true);
        });

        // Start as soon as the audio element appears (and again if
        // Streamlit ever re-creates it)
        var lastAudio = null;
        function check() {
            var audio = getAudio();
            if (audio && audio !== lastAudio) {
                lastAudio = audio;
                audio.preload = "auto";
                tryPlay();
            }
        }
        new MutationObserver(check).observe(document.body, { childList: true, subtree: true });
        check();
    }
    render();
})();
</script>
"""

if MUSIC_PATH.exists():
    st.audio(
        str(MUSIC_PATH),
        format="audio/mpeg",
        loop=True,
        autoplay=True
    )
    st.html(MUSIC_PLAYER_HTML, unsafe_allow_javascript=True)


# ---------------- CHRISTMAS DESIGN ----------------

# Santa picture, embedded so it works locally and on Streamlit Cloud
SANTA_IMAGE_PATH = Path(__file__).parent / "images" / "santa.png"


def _santa_image_version():
    # Changes whenever the image file is replaced, so the cache refreshes
    try:
        return SANTA_IMAGE_PATH.stat().st_mtime
    except FileNotFoundError:
        return 0


@st.cache_data
def load_santa_image(version=None):
    # "version" is only used as the cache key: a new image file = a fresh load
    image_path = SANTA_IMAGE_PATH
    try:
        encoded = base64.b64encode(image_path.read_bytes()).decode()
        return f'<img class="santa-img" src="data:image/png;base64,{encoded}" alt="Santa">'
    except FileNotFoundError:
        return '<div class="santa-fallback">🎅</div>'

# Page wallpaper: small Christmas icons scattered on a repeating tile
DECOR_DIR = Path(__file__).parent / "images" / "decor"
DECOR_NAMES = ["tree", "holly", "candy-cane", "gingerbread"]

# (icon, x, y, width, height, rotation) inside a 360 x 360 tile
DECOR_LAYOUT = [
    ("tree",        36,  18, 54, 78,  -8),
    ("gingerbread", 196, 34, 64, 60,  10),
    ("holly",       300, 26, 44, 46, -14),
    ("holly",       118, 150, 56, 58,  15),
    ("candy-cane",  292, 132, 38, 68,  20),
    ("gingerbread", 18,  236, 56, 52, -12),
    ("candy-cane",  178, 262, 36, 64, -18),
    ("tree",        270, 262, 48, 70,   6),
]


def _decor_version():
    # Changes whenever an icon file is replaced, so the cache refreshes
    try:
        return tuple((DECOR_DIR / f"{n}.png").stat().st_mtime for n in DECOR_NAMES)
    except FileNotFoundError:
        return ()


@st.cache_data
def build_wallpaper_css(version=None):
    # "version" is only used as the cache key
    try:
        icons = {
            n: base64.b64encode((DECOR_DIR / f"{n}.png").read_bytes()).decode()
            for n in DECOR_NAMES
        }
    except FileNotFoundError:
        return ""  # icons missing: keep the plain background

    defs = "".join(
        f'<image id="{n}" width="100" height="100" preserveAspectRatio="xMidYMid meet" '
        f'href="data:image/png;base64,{data}" xlink:href="data:image/png;base64,{data}"/>'
        for n, data in icons.items()
    )
    placed = "".join(
        f'<use href="#{n}" xlink:href="#{n}" '
        f'transform="translate({x} {y}) rotate({r} {max(w, h) / 2} {max(w, h) / 2}) '
        f'scale({max(w, h) / 100})"/>'
        for n, x, y, w, h, r in DECOR_LAYOUT
    )
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
        'width="360" height="360" viewBox="0 0 360 360">'
        f'<defs>{defs}</defs><g opacity="0.7">{placed}</g></svg>'
    )
    encoded = base64.b64encode(svg.encode()).decode()
    return f'background-image: url("data:image/svg+xml;base64,{encoded}");'


_wallpaper_css = build_wallpaper_css(_decor_version())

st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Fredoka:wght@500;600;700&family=Nunito:wght@400;600;700;800&display=swap');

:root {{
    --cream: #fdf6ec;
    --cream-2: #fbefdf;
    --card-border: #f0dcc4;
    --brown: #7a4a2a;
    --brown-dark: #5c3519;
    --red: #c0392b;
    --red-light: #e0533f;
    --muted: #a07c5f;
}}

.stApp {{
    background-color: #e9cfae;
    {_wallpaper_css}
    background-size: 360px 360px;
    background-repeat: repeat;
    font-family: 'Nunito', sans-serif;
}}
@media (max-width: 640px) {{
    .stApp {{ background-size: 280px 280px; }}
}}

header[data-testid="stHeader"] {{
    background: transparent;
}}

.main .block-container,
[data-testid="stMainBlockContainer"] {{
    max-width: 760px;
    padding-top: 2.5rem;
    padding-bottom: 3rem;
}}

h1, h2, h3, p, label, span, div {{
    font-family: 'Nunito', sans-serif;
}}

p, label {{
    color: var(--brown) !important;
}}

/* ---------- Hero card ---------- */
.hero {{
    position: relative;
    background: var(--cream);
    border: 3px solid #fff;
    border-radius: 28px;
    padding: 48px 36px 36px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 24px;
    flex-wrap: wrap;
    box-shadow: 0 10px 30px rgba(92, 53, 25, 0.18);
    overflow: hidden;
}}

/* white icing drips along the top edge */
.hero::before {{
    content: "";
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 14px;
    background: #fff;
}}
.hero::after {{
    content: "";
    position: absolute;
    top: 12px; left: 0; right: 0;
    height: 22px;
    background:
        radial-gradient(circle at 24px 0, #fff 13px, transparent 14px) 0 0 / 70px 22px repeat-x,
        radial-gradient(circle at 12px 0, #fff 8px, transparent 9px) 40px 0 / 70px 22px repeat-x;
}}

.hero-text {{
    flex: 1 1 300px;
    min-width: 260px;
}}

.kicker {{
    color: var(--red) !important;
    font-weight: 800;
    font-size: 12px;
    letter-spacing: 2px;
    text-transform: uppercase;
    margin: 0 0 8px 0;
}}

.hero-title {{
    font-family: 'Fredoka', sans-serif !important;
    color: var(--brown-dark) !important;
    font-size: clamp(32px, 6vw, 46px);
    font-weight: 700;
    line-height: 1.05;
    margin: 0 0 10px 0;
    padding: 0;
}}
.hero-title .accent {{
    color: var(--red) !important;
    font-family: 'Fredoka', sans-serif !important;
}}

.hero-sub {{
    color: var(--brown) !important;
    font-weight: 700;
    font-size: 17px;
    margin: 0 0 6px 0;
}}

.hero-tag {{
    color: var(--muted) !important;
    font-size: 14px;
    margin: 0 0 20px 0;
}}

.countdown {{
    display: inline-flex;
    align-items: center;
    gap: 12px;
    background: var(--red);
    border: 2px dashed rgba(255, 255, 255, 0.7);
    outline: 4px solid var(--red);
    border-radius: 14px;
    padding: 8px 16px;
}}
.countdown .num {{
    font-family: 'Fredoka', sans-serif !important;
    color: #fff !important;
    font-size: 32px;
    font-weight: 700;
    line-height: 1;
}}
.countdown .lbl {{
    color: #fff !important;
    font-size: 13px;
    font-weight: 700;
    line-height: 1.2;
}}

.santa-wrap {{
    position: relative;
    flex: 0 0 auto;
    width: clamp(160px, 30vw, 230px);
    margin: -20px auto -16px;
}}
.santa-img {{
    display: block;
    width: 100%;
    height: auto;
    /* blend into the hero: any light edge pixels take on the cream colour */
    mix-blend-mode: multiply;
}}
.santa-fallback {{
    font-size: 110px;
    line-height: 1;
    text-align: center;
}}

/* ---------- Small info cards ---------- */
.steps {{
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 14px;
    margin: 20px 0 22px;
}}
.step {{
    background: var(--cream);
    border: 2px solid #fff;
    border-radius: 18px;
    padding: 14px 16px;
    box-shadow: 0 6px 16px rgba(92, 53, 25, 0.12);
}}
.step .step-label {{
    color: var(--muted) !important;
    font-size: 11px;
    font-weight: 800;
    letter-spacing: 1.5px;
    text-transform: uppercase;
    margin: 0 0 4px 0;
}}
.step .step-value {{
    font-family: 'Fredoka', sans-serif !important;
    color: var(--brown-dark) !important;
    font-size: 20px;
    font-weight: 600;
    margin: 0 0 8px 0;
}}
.step .bar {{
    height: 7px;
    border-radius: 99px;
    background: #f1dfcc;
    overflow: hidden;
}}
.step .bar span {{
    display: block;
    height: 100%;
    border-radius: 99px;
    background: repeating-linear-gradient(
        45deg, #8a5a36, #8a5a36 6px, #a26c43 6px, #a26c43 12px
    );
}}


/* ---------- Reveal section ---------- */
.section-head {{
    display: flex;
    align-items: center;
    gap: 14px;
    margin: 6px 0 12px;
    background: var(--cream);
    border: 2px solid #fff;
    border-radius: 20px;
    padding: 16px 20px;
    box-shadow: 0 6px 16px rgba(92, 53, 25, 0.12);
}}
.section-head .icon {{
    width: 46px;
    height: 46px;
    border-radius: 14px;
    background: var(--brown);
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 24px;
    box-shadow: 0 4px 10px rgba(92, 53, 25, 0.25);
}}
.section-head h3 {{
    font-family: 'Fredoka', sans-serif !important;
    color: var(--brown-dark) !important;
    font-size: 24px;
    font-weight: 600;
    margin: 0;
    padding: 0;
}}
.section-head p {{
    margin: 0;
    font-size: 14px;
    color: var(--muted) !important;
}}

div[data-testid="stForm"] {{
    background: var(--cream);
    border: 2px solid #fff;
    border-radius: 22px;
    padding: 22px 22px 18px;
    box-shadow: 0 8px 22px rgba(92, 53, 25, 0.15);
}}

div[data-testid="stTextInput"] label p {{
    color: var(--brown) !important;
    font-weight: 700;
}}

div[data-testid="stTextInput"] div[data-baseweb="input"] {{
    background: #fff;
    border: 2px solid var(--card-border);
    border-radius: 12px;
}}
div[data-testid="stTextInput"] div[data-baseweb="input"]:focus-within {{
    border-color: var(--red);
}}
div[data-testid="stTextInput"] input {{
    background: #fff;
    color: var(--brown-dark);
    border-radius: 12px;
}}

div.stButton > button,
div[data-testid="stFormSubmitButton"] > button {{
    background: var(--red);
    color: #fff;
    border: none;
    border-radius: 999px;
    padding: 12px 22px;
    font-weight: 800;
    font-family: 'Nunito', sans-serif;
    box-shadow: 0 6px 14px rgba(192, 57, 43, 0.35);
    transition: transform 0.15s ease, background 0.15s ease;
}}
div.stButton > button p,
div[data-testid="stFormSubmitButton"] > button p {{
    color: #fff !important;
    font-weight: 800;
}}
div.stButton > button:hover,
div[data-testid="stFormSubmitButton"] > button:hover {{
    background-color: var(--red-light);
    color: #fff;
    transform: translateY(-1px);
}}
div.stButton > button:focus,
div[data-testid="stFormSubmitButton"] > button:focus {{
    color: #fff;
}}

div[data-testid="stAlert"] {{
    border-radius: 14px;
}}

/* ---------- Assignment card ---------- */
.assign-card {{
    background: var(--cream);
    border: 2px solid #fff;
    border-radius: 22px;
    padding: 22px;
    margin: 18px 0;
    box-shadow: 0 8px 22px rgba(92, 53, 25, 0.15);
}}
.assign-top {{
    display: flex;
    align-items: center;
    gap: 14px;
    padding-bottom: 14px;
    border-bottom: 2px dashed var(--card-border);
}}
.avatar {{
    width: 56px;
    height: 56px;
    border-radius: 50%;
    background: var(--red);
    border: 3px solid #fff;
    outline: 2px solid var(--red);
    display: flex;
    align-items: center;
    justify-content: center;
    color: #fff;
    font-family: 'Fredoka', sans-serif;
    font-size: 26px;
    font-weight: 700;
}}
.assign-top .who-label {{
    color: var(--muted) !important;
    font-size: 13px;
    margin: 0;
}}
.assign-top .who {{
    font-family: 'Fredoka', sans-serif !important;
    color: var(--brown-dark) !important;
    font-size: 30px;
    font-weight: 700;
    margin: 0;
    padding: 0;
    line-height: 1.1;
}}
.pills {{
    display: flex;
    gap: 8px;
    margin-top: 14px;
    flex-wrap: wrap;
}}
.pill {{
    background: #fff;
    border: 2px solid var(--card-border);
    color: var(--brown) !important;
    border-radius: 12px;
    padding: 6px 12px;
    font-size: 13px;
    font-weight: 700;
}}
.pill.on {{
    background: var(--brown);
    border-color: var(--brown);
    color: #fff !important;
}}
.secret-note {{
    margin-top: 14px;
    background: var(--cream-2);
    border-radius: 12px;
    padding: 10px 14px;
    color: var(--brown) !important;
    font-size: 14px;
}}

.footer {{
    text-align: center;
    margin-top: 28px;
}}
.footer span {{
    display: inline-block;
    background: var(--cream);
    border: 2px solid #fff;
    border-radius: 999px;
    padding: 8px 18px;
    color: var(--brown) !important;
    font-weight: 700;
    box-shadow: 0 4px 12px rgba(92, 53, 25, 0.12);
}}
/* ================= ANIMATIONS (CSS-only, React Bits style) ================= */

@keyframes fadeUp {{
    from {{ opacity: 0; transform: translateY(24px); }}
    to   {{ opacity: 1; transform: none; }}
}}
@keyframes letterRise {{
    from {{ opacity: 0; transform: translateY(60%) rotate(6deg); filter: blur(4px); }}
    to   {{ opacity: 1; transform: none; filter: blur(0); }}
}}
@keyframes popIn {{
    0%   {{ opacity: 0; transform: scale(0.6); }}
    60%  {{ opacity: 1; transform: scale(1.12); }}
    100% {{ opacity: 1; transform: scale(1); }}
}}
@keyframes shine {{
    from {{ background-position: 150% 0; }}
    to   {{ background-position: -50% 0; }}
}}
@keyframes santaDance {{
    0%, 100% {{ transform: rotate(-3deg) translateY(0); }}
    50%      {{ transform: rotate(3deg) translateY(-6px); }}
}}
@keyframes santaEnter {{
    from {{ opacity: 0; transform: translateX(40px) rotate(8deg); }}
    to   {{ opacity: 1; transform: none; }}
}}
@keyframes pulse {{
    0%, 100% {{ transform: scale(1); box-shadow: 0 0 0 0 rgba(192, 57, 43, 0.45); }}
    50%      {{ transform: scale(1.04); box-shadow: 0 0 0 10px rgba(192, 57, 43, 0); }}
}}
@keyframes barFill {{
    from {{ transform: scaleX(0); }}
    to   {{ transform: scaleX(1); }}
}}
@keyframes snowFall {{
    0%   {{ transform: translate(0, -20px); }}
    50%  {{ transform: translate(14px, 320px); }}
    100% {{ transform: translate(-8px, 680px); }}
}}
@keyframes cardPop {{
    0%   {{ opacity: 0; transform: translateY(20px) scale(0.92); }}
    70%  {{ opacity: 1; transform: translateY(-4px) scale(1.02); }}
    100% {{ opacity: 1; transform: none; }}
}}
@keyframes avatarSpin {{
    from {{ opacity: 0; transform: rotate(-180deg) scale(0.3); }}
    to   {{ opacity: 1; transform: none; }}
}}

/* page entrance, staggered */
.hero {{ animation: fadeUp 0.7s ease-out both; }}
.step {{ animation: fadeUp 0.6s ease-out both; }}
.step:nth-child(1) {{ animation-delay: 0.35s; }}
.step:nth-child(2) {{ animation-delay: 0.5s; }}
.step:nth-child(3) {{ animation-delay: 0.65s; }}
.section-head {{ animation: fadeUp 0.6s ease-out 0.8s both; }}
div[data-testid="stForm"] {{ animation: fadeUp 0.6s ease-out 0.95s both; }}
.footer {{ animation: fadeUp 0.6s ease-out 1.1s both; }}

/* hero snowfall (plain white dots, inside the hero only) */
.hero-text {{ position: relative; }}
.snow {{
    position: absolute;
    inset: 0;
    pointer-events: none;
    overflow: hidden;
    border-radius: inherit;
}}
.snow span {{
    position: absolute;
    top: -12px;
    border-radius: 50%;
    background: #fff;
    box-shadow: 0 0 3px rgba(160, 124, 95, 0.45);
    animation-name: snowFall;
    animation-timing-function: linear;
    animation-iteration-count: infinite;
}}

/* split-text title: letters rise in one by one */
.hero-title .word {{
    display: inline-block;
    white-space: nowrap;
}}
.hero-title .ltr {{
    display: inline-block;
    font-family: 'Fredoka', sans-serif !important;
    animation: letterRise 0.6s cubic-bezier(0.2, 0.8, 0.2, 1) both;
}}

/* "Gift": pops in, then a shiny sweep keeps running */
.hero-title .accent {{
    display: inline-block;
    background: linear-gradient(110deg, var(--red) 40%, #ff9a8a 50%, var(--red) 60%);
    background-size: 250% 100%;
    -webkit-background-clip: text;
    background-clip: text;
    -webkit-text-fill-color: transparent;
    animation:
        popIn 0.7s cubic-bezier(0.2, 0.8, 0.2, 1) 0.55s both,
        shine 3s linear 1.4s infinite;
}}

.kicker {{ animation: fadeUp 0.5s ease-out 0.15s both; }}
.hero-sub {{ animation: fadeUp 0.6s ease-out 1.0s both; }}
.hero-tag {{ animation: fadeUp 0.6s ease-out 1.15s both; }}

/* countdown badge: appears, then a soft heartbeat */
.countdown {{
    animation:
        popIn 0.6s ease-out 1.3s both,
        pulse 2.4s ease-in-out 2s infinite;
}}

/* Santa slides in, then keeps dancing */
.santa-img {{
    transform-origin: 50% 90%;
    animation:
        santaEnter 0.8s cubic-bezier(0.2, 0.8, 0.2, 1) 0.3s both,
        santaDance 2.2s ease-in-out 1.1s infinite;
}}

/* step progress bars fill up */
.step .bar span {{
    transform-origin: left center;
    animation: barFill 1s cubic-bezier(0.2, 0.8, 0.2, 1) both;
}}
.step:nth-child(1) .bar span {{ animation-delay: 0.8s; }}
.step:nth-child(2) .bar span {{ animation-delay: 1.0s; }}
.step:nth-child(3) .bar span {{ animation-delay: 1.2s; }}

/* shiny sweep across the red buttons */
div.stButton > button,
div[data-testid="stFormSubmitButton"] > button {{
    background-image: linear-gradient(110deg, transparent 35%, rgba(255, 255, 255, 0.35) 50%, transparent 65%);
    background-size: 250% 100%;
    background-repeat: no-repeat;
    animation: shine 3.2s linear infinite;
}}
div.stButton > button:active,
div[data-testid="stFormSubmitButton"] > button:active {{
    transform: scale(0.97);
}}

/* assignment reveal */
.assign-card {{ animation: cardPop 0.7s cubic-bezier(0.2, 0.8, 0.2, 1) both; }}
.avatar {{ animation: avatarSpin 0.8s cubic-bezier(0.2, 0.8, 0.2, 1) 0.2s both; }}
.assign-top .who {{ animation: fadeUp 0.6s ease-out 0.35s both; }}
.pill {{ animation: fadeUp 0.5s ease-out both; }}
.pill:nth-child(1) {{ animation-delay: 0.5s; }}
.pill:nth-child(2) {{ animation-delay: 0.6s; }}
.pill:nth-child(3) {{ animation-delay: 0.7s; }}
.pill:nth-child(4) {{ animation-delay: 0.8s; }}
.secret-note {{ animation: fadeUp 0.5s ease-out 0.95s both; }}

/* respect "reduce motion" settings */
@media (prefers-reduced-motion: reduce) {{
    .hero, .hero *, .step, .step *, .section-head, .footer,
    div[data-testid="stForm"], .assign-card, .assign-card *,
    div.stButton > button, div[data-testid="stFormSubmitButton"] > button {{
        animation: none !important;
    }}
    .snow {{ display: none; }}
}}

/* ---------- Responsive ---------- */
@media (max-width: 768px) {{
    .main .block-container,
    [data-testid="stMainBlockContainer"] {{
        padding-top: 1.5rem;
        padding-left: 1rem;
        padding-right: 1rem;
    }}
    .hero {{
        padding: 40px 26px 28px;
    }}
}}

@media (max-width: 640px) {{
    /* stack the hero: Santa on top, text centred underneath */
    .hero {{
        flex-direction: column-reverse;
        text-align: center;
        padding: 34px 18px 24px;
        gap: 8px;
        border-radius: 22px;
    }}
    .hero-text {{
        flex: 1 1 auto;
        min-width: 0;
        width: 100%;
    }}
    .santa-wrap {{
        width: clamp(140px, 48vw, 200px);
        margin: 0 auto;
    }}
    .hero-sub {{ font-size: 15px; }}
    .hero-tag {{ font-size: 13px; margin-bottom: 16px; }}

    .steps {{
        grid-template-columns: 1fr;
        gap: 10px;
    }}

    .section-head {{ padding: 12px 14px; gap: 12px; }}
    .section-head h3 {{ font-size: 20px; }}
    .section-head .icon {{
        width: 40px;
        height: 40px;
        font-size: 20px;
        flex: 0 0 auto;
    }}

    div[data-testid="stForm"] {{
        padding: 16px 14px 12px;
    }}

    .assign-card {{ padding: 16px; }}
    .avatar {{
        width: 46px;
        height: 46px;
        font-size: 22px;
        flex: 0 0 auto;
    }}
    .assign-top .who {{
        font-size: 24px;
        word-break: break-word;
    }}
    .pill {{
        font-size: 12px;
        padding: 5px 10px;
    }}
}}

@media (max-width: 380px) {{
    .kicker {{ font-size: 10px; letter-spacing: 1.5px; }}
    .countdown .num {{ font-size: 26px; }}
    .countdown .lbl {{ font-size: 12px; }}
    .footer span {{ font-size: 13px; padding: 8px 14px; }}
}}
</style>
""", unsafe_allow_html=True)


# ---------------- MAIN WEBSITE ----------------

_today = date.today()
_christmas = date(_today.year, 12, 25)
if _today > _christmas:
    _christmas = date(_today.year + 1, 12, 25)
_days_left = (_christmas - _today).days

if _days_left == 0:
    _countdown = (
        '<span class="num">🎄</span>'
        '<span class="lbl">It\'s<br>Christmas!</span>'
    )
else:
    _countdown = (
        f'<span class="num">{_days_left}</span>'
        f'<span class="lbl">{"day" if _days_left == 1 else "days"} until<br>Christmas</span>'
    )

# Split-text title: each letter gets its own staggered animation delay
def _split_word(word, start_index):
    letters = "".join(
        f'<span class="ltr" style="animation-delay:{0.2 + (start_index + i) * 0.045:.3f}s">{ch}</span>'
        for i, ch in enumerate(word)
    )
    return f'<span class="word">{letters}</span>'


_title_html = (
    _split_word("Christmas", 0)
    + ' <span class="accent">Gift</span> '
    + _split_word("Exchange", 13)
)

# Gentle snowfall inside the hero: fixed layout so it doesn't reset on reruns
_SNOWFLAKES = [
    # (left %, size px, fall seconds, delay seconds, opacity)
    (4, 5, 11, -2, 0.9), (11, 3, 9, -7, 0.7), (18, 6, 13, -4, 0.85),
    (26, 4, 10, -9, 0.75), (33, 3, 12, -1, 0.6), (41, 5, 14, -6, 0.9),
    (49, 4, 9, -3, 0.7), (56, 6, 12, -10, 0.8), (63, 3, 11, -5, 0.65),
    (70, 5, 13, -8, 0.85), (77, 4, 10, -2, 0.7), (84, 6, 14, -11, 0.9),
    (91, 3, 9, -4, 0.6), (96, 5, 12, -7, 0.8), (37, 4, 15, -12, 0.55),
    (60, 3, 16, -13, 0.55),
]
_snow_html = '<div class="snow" aria-hidden="true">' + "".join(
    f'<span style="left:{left}%;width:{size}px;height:{size}px;'
    f'animation-duration:{dur}s;animation-delay:{delay}s;opacity:{op}"></span>'
    for left, size, dur, delay, op in _SNOWFLAKES
) + '</div>'

st.markdown(
    '<div class="hero">'
    f'{_snow_html}'
    '<div class="hero-text">'
    '<p class="kicker">Family Christmas Exchange 2026</p>'
    f'<h1 class="hero-title">{_title_html}</h1>'
    '<p class="hero-sub">The Wilson-Ekaun Family Christmas Exchange 2026 </p>'
    '<p class="hero-tag">Christmas is about giving, sharing and making memories. ❤️</p>'
    f'<div class="countdown">{_countdown}</div>'
    '</div>'
    '<div class="santa-wrap">'
    f'{load_santa_image(_santa_image_version())}'
    '</div>'
    '</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="steps">'
    '<div class="step"><p class="step-label">Step 1</p>'
    '<p class="step-value">🔑 Enter code</p>'
    '<div class="bar"><span style="width:33%"></span></div></div>'
    '<div class="step"><p class="step-label">Step 2</p>'
    '<p class="step-value">🎁 Reveal</p>'
    '<div class="bar"><span style="width:66%"></span></div></div>'
    '<div class="step"><p class="step-label">Step 3</p>'
    '<p class="step-value">🤫 Keep it secret</p>'
    '<div class="bar"><span style="width:100%"></span></div></div>'
    '</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="section-head">'
    '<div class="icon">🎅</div>'
    '<div>'
    '<h3>Reveal your Christmas assignment</h3>'
    '<p>Enter your personal secret code below to discover '
    'the person you will be buying a gift for.</p>'
    '</div>'
    '</div>',
    unsafe_allow_html=True
)

with st.form("reveal_form"):
    code = st.text_input(
        "Your secret access code",
        type="password",
        placeholder="Enter your secret code"
    )

    submitted = st.form_submit_button(
        "Reveal My Person",
        use_container_width=True
    )

if submitted:

    if not code.strip():
        st.warning("Please enter your secret code.")

    else:
        try:
            result = (
                supabase.table("gift_exchange")
                .select("recipient")
                .eq("secret_code_hash", hash_code(code.strip()))
                .execute()
            )

            if result.data:
                st.session_state["my_recipient"] = (
                    result.data[0]["recipient"]
                )
            else:
                st.error(
                    "Invalid secret code. "
                    "Please check the code sent to you."
                )

        except Exception:
            st.error(
                "Something went wrong. Please try again."
            )


# ---------------- ASSIGNMENT DISPLAY ----------------

if "my_recipient" in st.session_state:

    st.success("Your assignment is ready! 🎉")

    _name = html.escape(str(st.session_state["my_recipient"]))
    _initial = _name[:1].upper() if _name else "🎁"

    st.markdown(
        '<div class="assign-card">'
        '<div class="assign-top">'
        f'<div class="avatar">{_initial}</div>'
        '<div>'
        '<p class="who-label">You are buying a Christmas gift for:</p>'
        f'<h2 class="who">🎁 {_name}</h2>'
        '</div>'
        '</div>'
        '<div class="pills">'
        '<span class="pill on">🎅 Assigned</span>'
        '<span class="pill">🛒 Buy</span>'
        '<span class="pill">🎀 Wrap</span>'
        '<span class="pill">🎄 Under tree</span>'
        '</div>'
        '<div class="secret-note">Keep your assignment a secret! 🤫</div>'
        '</div>',
        unsafe_allow_html=True
    )

    if st.button("Hide Assignment"):
        del st.session_state["my_recipient"]
        st.rerun()

st.markdown(
    '<div class="footer">'
    '<span>Merry Christmas &amp; Happy Gift Giving!</span>'
    '</div>',
    unsafe_allow_html=True
)
