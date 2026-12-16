<div align="center">

# 🎄 Christmas Gift Exchange 🎁

**A private Secret Santa web app for the family.**

Everyone gets a personal secret code, enters it on the site,
and finds out who they are buying a gift for. Nobody else can see it.

![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-app-FF4B4B?logo=streamlit&logoColor=white)
![Supabase](https://img.shields.io/badge/Supabase-database-3ECF8E?logo=supabase&logoColor=white)

</div>

---

## 📖 Table of contents

- [Features](#-features)
- [How it works](#-how-it-works)
- [Project structure](#-project-structure)
- [Setup](#-setup)
- [Running locally](#-running-locally)
- [Deploying to Streamlit Cloud](#-deploying-to-streamlit-cloud)
- [Customising](#-customising)
- [Starting a new draw](#-starting-a-new-draw)
- [Troubleshooting](#-troubleshooting)
- [Notes](#-notes)

---

## ✨ Features

| Feature                 | Description                                                           |
| :---------------------- | :-------------------------------------------------------------------- |
| 🎲 **Fair random draw** | Everyone is assigned one person, and nobody can draw themselves.      |
| 🔐 **Secret codes**     | Each person gets their own code. Only a hashed version is stored.     |
| 🎅 **Reveal page**      | Enter a code to see your assignment, then hide it again.              |
| 🍪 **Festive design**   | Cream and red theme, gingerbread-style wallpaper, Santa illustration. |
| 🎞️ **Animations**        | Letter-by-letter title, snowfall, dancing Santa, pop-in reveal card.  |
| 🎵 **Background music** | Loops on the page, with a round mute / unmute button.                 |
| ⏳ **Countdown**        | Shows how many days are left until Christmas.                         |
| 📱 **Responsive**       | Works on phones, tablets and desktops.                                |

---

## 🔄 How it works

```text
 ┌──────────────────────┐      ┌──────────────────────┐      ┌──────────────────────┐
 │  1. generate_draw.py │ ───▶ │  2. Send the codes   │ ───▶ │  3. app.py (website) │
 │  Shuffles the names, │      │  Send each person    │      │  Each person enters  │
 │  saves the pairs,    │      │  their own code,     │      │  their code and sees │
 │  prints the codes    │      │  privately           │      │  who they're buying  │
 └──────────────────────┘      └──────────────────────┘      └──────────────────────┘
```

1. **`generate_draw.py`** runs **once**. It pairs everyone up, stores the pairs in Supabase,
   and prints a secret code for each person.
2. You **send each person their code privately** (text, WhatsApp, etc.).
3. Each person opens the **website**, enters their code, and sees their assignment.

> **Note:** the codes are only shown once, when the draw is created.
> The database stores a hash, not the code itself, so codes cannot be looked up later.

---

## 📁 Project structure

```text
secret-santa-family/
├── app.py                   # The website (Streamlit)
├── generate_draw.py         # One-time script that creates the draw
├── requirements.txt         # Python packages
├── images/
│   ├── santa.png            # Santa illustration in the hero card
│   └── decor/               # Small icons used for the background pattern
│       ├── tree.png
│       ├── holly.png
│       ├── candy-cane.png
│       └── gingerbread.png
├── music/
│   └── *.mp3                # Background music (loops on the site)
└── .streamlit/
    └── secrets.toml         # Supabase URL + key (you create this, never commit it)
```

---

## 🛠️ Setup

### 1. Requirements

| Tool             | Version       | Notes                                   |
| :--------------- | :------------ | :-------------------------------------- |
| Python           | 3.11 or newer | Needed for `tomllib` in the draw script |
| Supabase account | Free plan     | [supabase.com](https://supabase.com)    |

### 2. Install the packages

```bash
pip install -r requirements.txt
```

### 3. Create the database table

In your Supabase project, open **SQL Editor**, paste this and click **Run**:

```sql
create table gift_exchange (
  id               bigint generated always as identity primary key,
  participant      text not null,
  recipient        text not null,
  secret_code_hash text not null unique
);
```

### 4. Add your secrets

Create a folder called `.streamlit` in the project, and inside it a file called `secrets.toml`:

```toml
SUPABASE_URL = "https://your-project-id.supabase.co"
SUPABASE_KEY = "your-service-role-key"
```

You can find both values in Supabase under **Project Settings → API**.

> **Warning:** never commit `secrets.toml` to GitHub. It contains the key to your database.
> Add `.streamlit/secrets.toml` to a `.gitignore` file.

---

## ▶️ Running locally

**Step 1: create the draw (only once)**

```bash
python generate_draw.py
```

Copy the codes it prints and keep them somewhere safe.

**Step 2: start the website**

```bash
streamlit run app.py
```

Then open **<http://localhost:8501>** in your browser. Press **Ctrl + C** in the terminal to stop it.

---

## 🚀 Deploying to Streamlit Cloud

1. Push the project to GitHub, **including** the `images/` and `music/` folders.
2. Go to [share.streamlit.io](https://share.streamlit.io) and create a new app from your repository.
3. Set the main file to **`app.py`**.
4. Open **Advanced settings → Secrets** and paste the same two lines from your `secrets.toml`.
5. Click **Deploy** and share the link with the family. 🎉

---

## 🎨 Customising

| What to change      | Where                                                                        |
| :------------------ | :--------------------------------------------------------------------------- |
| Family members      | `NAMES` list at the top of `generate_draw.py`                                |
| Page title and text | The **MAIN WEBSITE** section of `app.py`                                     |
| Colours             | The `:root` variables at the top of the `<style>` block in `app.py`          |
| Santa picture       | Replace `images/santa.png` (transparent PNG)                                 |
| Background icons    | Replace the PNGs in `images/decor/`, layout is in `DECOR_LAYOUT` in `app.py` |
| Music               | Put an MP3 in `music/` and update `MUSIC_PATH` in `app.py`                   |

---

## 🔁 Starting a new draw

`generate_draw.py` will **not** run if a draw already exists, to protect the current assignments.

To start over:

1. In Supabase, open **Table Editor → `gift_exchange`** and delete all rows.
2. Run `python generate_draw.py` again.
3. Send everyone their **new** codes (the old ones will no longer work).

---

## 🧰 Troubleshooting

| Problem                                          | Fix                                                                                 |
| :----------------------------------------------- | :---------------------------------------------------------------------------------- |
| **"Unable to connect. Please try again later."** | `.streamlit/secrets.toml` is missing or the URL / key is wrong.                     |
| **"Invalid secret code."**                       | Check the code for typos, or the draw may have been reset.                          |
| **"A gift exchange draw already exists."**       | A draw is already saved. See [Starting a new draw](#-starting-a-new-draw).          |
| **Music doesn't start straight away**            | Browsers block sound until you tap the page. Tap anywhere or the 🔊 button.         |
| **Images or music missing after deploying**      | Make sure `images/` and `music/` were committed and pushed to GitHub.               |
| **Changes not showing**                          | Stop the app (**Ctrl + C**), run it again, and hard refresh (**Ctrl + Shift + R**). |

---

## 📝 Notes

- **Privacy:** codes are hashed with SHA-256 before they are saved, so the codes can't be
  recovered from the database. The pairings themselves (`participant` → `recipient`) are
  stored as plain text, so whoever runs the draw should avoid opening that table.
- **Music:** the included track is a copyrighted song. That's fine for private family use,
  but for a public link consider swapping it for a royalty-free Christmas track.
- **Accessibility:** if someone's device is set to *reduce motion*, the animations switch off.

<div align="center">

---

**✨ Merry Christmas & Happy Gift Giving! ✨**

</div>
