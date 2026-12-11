
import streamlit as st
import hashlib
from supabase import create_client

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


# ---------------- CHRISTMAS DESIGN ----------------

st.markdown("""
<style>
.stApp {
    background: linear-gradient(145deg, #10251c, #17432d);
}

h1, h2, h3, p, label {
    color: white !important;
}

.main .block-container {
    max-width: 650px;
    padding-top: 3rem;
}

div.stButton > button {
    background: #bd293b;
    color: white;
    border: none;
    border-radius: 12px;
    padding: 12px;
    font-weight: bold;
}

div.stButton > button:hover {
    background: #e13b4e;
    color: white;
}

div[data-testid="stTextInput"] input {
    border-radius: 10px;
}

</style>
""", unsafe_allow_html=True)


# ---------------- MAIN WEBSITE ----------------

st.markdown(
    "<h1 style='text-align:center;'>🎄 Christmas Gift Exchange 🎁</h1>",
    unsafe_allow_html=True
)

st.markdown(
    "<p style='text-align:center;'>"
    "The Wilson-Ekaun Family Christmas Exchange 2026"
    "</p>",
    unsafe_allow_html=True
)

st.write(" ")
st.markdown(
    "<p style='text-align:center;'>"
    "Christmas is about giving, sharing and making memories. ❤️"
    "</p>",
    unsafe_allow_html=True
)

st.divider()

st.subheader("🎅 Reveal your Christmas assignment")

st.write(
    "Enter your personal secret code below to discover "
    "the person you will be buying a gift for."
)

with st.form("reveal_form"):
    code = st.text_input(
        "Your secret access code",
        type="password",
        placeholder="Enter your secret code"
    )

    submitted = st.form_submit_button(
        "Reveal My Person 🎁",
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

    st.markdown(
        f"""
        <div style="
            background:#fff4e5;
            padding:35px 20px;
            border-radius:20px;
            text-align:center;
            margin-top:20px;
            margin-bottom:20px;
        ">
            <p style="color:#17432d !important;
                      font-size:18px;">
                You are buying a Christmas gift for:
            </p>

            <h1 style="color:#bd293b !important;
                       font-size:35px;">
                🎁 {st.session_state["my_recipient"]}
            </h1>

            <p style="color:#17432d !important;">
                Keep your assignment a secret! 🤫
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    if st.button("Hide Assignment"):
        del st.session_state["my_recipient"]
        st.rerun()

st.divider()

st.markdown(
    "<p style='text-align:center;'>"
    "✨ Merry Christmas & Happy Gift Giving! ✨"
    "</p>",
    unsafe_allow_html=True
)
