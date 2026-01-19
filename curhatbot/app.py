from __future__ import annotations

from pathlib import Path
import html
import time

import joblib
import pandas as pd
import streamlit as st

from safety import is_crisis, CRISIS_RESPONSE
from bootstrap_data import ensure_dataset
from dialog_manager import Memory, build_local_reply

# =========================
# Config
# =========================
APP_NAME = "Ruang Cerita"
TAGLINE = "Tempat aman untuk bercerita — aku dengerin, nemenin, dan bantu pelan-pelan."
MODEL_PATH = Path("models/curhat_intent.joblib")
DATA_PATH = Path("data/intents.csv")

st.set_page_config(page_title=APP_NAME, page_icon="💬", layout="wide")

# =========================
# Theme + CSS (lebih berwarna & rapi)
# =========================
st.markdown(
    """
    <style>
      /* Page width & spacing */
      .block-container { padding-top: 1.2rem; padding-bottom: 2.2rem; max-width: 1100px; }

      /* Header card */
      .rc-header {
        border-radius: 18px;
        padding: 18px 18px;
        background: linear-gradient(135deg, rgba(99,102,241,0.18), rgba(34,211,238,0.12), rgba(16,185,129,0.10));
        border: 1px solid rgba(99,102,241,0.22);
        box-shadow: 0 10px 25px rgba(0,0,0,0.06);
        margin-bottom: 14px;
      }
      .rc-title {
        display:flex; align-items:center; gap:12px;
        margin: 0;
      }
      .rc-emoji { font-size: 1.9rem; }
      .rc-h1 { font-size: 1.65rem; font-weight: 800; margin: 0; }
      .rc-sub { color: rgba(0,0,0,0.62); margin-top: 6px; font-size: 0.95rem; }

      /* Chips */
      .chip {
        display:inline-flex; align-items:center; gap:6px;
        padding: 3px 10px;
        border-radius: 999px;
        border: 1px solid rgba(0,0,0,0.12);
        font-size: 0.82rem;
        line-height: 1.3;
        background: rgba(255,255,255,0.65);
        margin-top: 2px;
        margin-bottom: 8px;
      }
      .dot { width: 8px; height: 8px; border-radius: 999px; display:inline-block; }

      /* Chat bubbles */
      .bubble {
        padding: 12px 12px;
        border-radius: 14px;
        border: 1px solid rgba(0,0,0,0.08);
        margin-top: 6px;
        margin-bottom: 6px;
        box-shadow: 0 8px 18px rgba(0,0,0,0.04);
        white-space: pre-wrap;
      }
      .bubble-user {
        background: linear-gradient(135deg, rgba(99,102,241,0.16), rgba(99,102,241,0.08));
        border-color: rgba(99,102,241,0.25);
      }
      .bubble-ai {
        background: linear-gradient(135deg, rgba(16,185,129,0.12), rgba(34,211,238,0.08));
        border-color: rgba(16,185,129,0.22);
      }
      .muted { color: rgba(0,0,0,0.55); font-size: 0.86rem; }

      /* Sidebar note */
      .side-note { color: rgba(0,0,0,0.62); font-size: 0.86rem; }

      /* Divider */
      .rc-divider { height: 1px; background: rgba(0,0,0,0.08); margin: 12px 0; }

      /* Buttons */
      .stButton > button {
        border-radius: 12px !important;
        padding: 0.55rem 0.8rem !important;
      }
    </style>
    """,
    unsafe_allow_html=True
)

# =========================
# Intent colors (chip)
# =========================
INTENT_STYLE = {
    "anxiety": ("#6366F1", "Cemas"),
    "sadness": ("#3B82F6", "Sedih"),
    "burnout": ("#F59E0B", "Burnout"),
    "overthinking": ("#8B5CF6", "Overthinking"),
    "conflict": ("#EF4444", "Konflik"),
    "lonely": ("#14B8A6", "Kesepian"),
    "anger": ("#F97316", "Marah"),
    "self_esteem": ("#10B981", "Percaya Diri"),
}

def chip_html(intent: str, conf: float) -> str:
    color, label = INTENT_STYLE.get(intent, ("#64748B", intent))
    return (
        f"<span class='chip'>"
        f"<span class='dot' style='background:{color}'></span>"
        f"<b>{html.escape(label)}</b>"
        f"<span class='muted'>conf {conf:.2f}</span>"
        f"</span>"
    )

def bubble_text(text: str, who: str) -> str:
    """Bubble untuk teks biasa (di-escape agar aman)."""
    safe = html.escape(text)
    cls = "bubble-user" if who == "user" else "bubble-ai"
    return f"<div class='bubble {cls}'>{safe}</div>"

def split_chip_and_text(reply: str):
    """
    Reply assistant disimpan dalam format:
    chip_html + "\\n\\n" + text
    Kalau tidak ada chip, return (None, reply).
    """
    s = reply.strip()
    if s.startswith("<span class='chip'>") and "\n\n" in reply:
        chip, text = reply.split("\n\n", 1)
        return chip, text
    return None, reply

# =========================
# Header
# =========================
st.markdown(
    f"""
    <div class="rc-header">
      <div class="rc-title">
        <div class="rc-emoji">💬</div>
        <div>
          <div class="rc-h1">{APP_NAME}</div>
          <div class="rc-sub">{html.escape(TAGLINE)}</div>
        </div>
      </div>
    </div>
    """,
    unsafe_allow_html=True
)

# =========================
# Sidebar
# =========================
with st.sidebar:
    st.subheader("⚙️ Pengaturan")
    mode = st.selectbox("Mode respons", ["Didengerin dulu", "Minta saran ringan"])
    show_intent = st.checkbox("Tampilkan intent & confidence", value=True)
    min_conf = st.slider("Ambang confidence", 0.10, 0.80, 0.30, 0.05)

    st.markdown(
        "<div class='side-note'>Tips: kalau bot sering ragu, turunkan ke 0.20–0.25 atau tambah data intents.csv.</div>",
        unsafe_allow_html=True
    )
    st.markdown("<div class='rc-divider'></div>", unsafe_allow_html=True)

    c1, c2 = st.columns(2)
    with c1:
        if st.button("🔄 Reset", use_container_width=True):
            st.session_state.chat = [("assistant", "Selamat datang di Ruang Cerita. Kamu boleh cerita pelan-pelan—aku dengerin ya.")]
            st.session_state.mem = Memory()
            st.rerun()
    with c2:
        export = st.button("⬇️ Export", use_container_width=True)

    st.markdown("<div class='rc-divider'></div>", unsafe_allow_html=True)
    with st.expander("📌 Catatan"):
        st.write(
            "- Ini versi **ML lokal** (tanpa API).\n"
            "- Respons lebih natural karena ada **memori singkat + stage dialog + pertanyaan follow-up**.\n"
            "- Bot ini bukan psikolog. Jika kamu merasa tidak aman, cari bantuan darurat setempat."
        )

# Export chat as txt
if export:
    lines = []
    for role, msg in st.session_state.get("chat", []):
        prefix = "USER" if role == "user" else "RUANG CERITA"
        lines.append(f"{prefix}: {msg}")
    text_out = "\n\n".join(lines) if lines else ""
    st.download_button(
        "Download riwayat chat (.txt)",
        data=text_out.encode("utf-8"),
        file_name="ruang_cerita_chat.txt",
        mime="text/plain",
        use_container_width=True
    )

# =========================
# Ensure dataset + model
# =========================
ensure_dataset()

if not MODEL_PATH.exists():
    st.error("Model belum ada. Jalankan dulu: `python train.py`")
    st.stop()

model = joblib.load(MODEL_PATH)

def predict_intent_with_conf(text: str):
    proba = model.predict_proba([text])[0]
    labels = model.classes_
    best = int(proba.argmax())
    return labels[best], float(proba[best])

# =========================
# Tabs
# =========================
tab_chat, tab_insight, tab_about = st.tabs(["💬 Chat", "📊 Insight", "ℹ️ Tentang"])

# =========================
# Session State
# =========================
if "chat" not in st.session_state:
    st.session_state.chat = [("assistant", "Selamat datang di Ruang Cerita. Kamu boleh cerita pelan-pelan—aku dengerin ya.")]

if "mem" not in st.session_state:
    st.session_state.mem = Memory()

# =========================
# Chat tab
# =========================
with tab_chat:
    st.markdown("<div class='muted'>Quick start:</div>", unsafe_allow_html=True)
    q1, q2, q3, q4 = st.columns(4)
    quick = None
    with q1:
        if st.button("😔 Habis putus", use_container_width=True):
            quick = "Aku habis putus dan rasanya berat banget."
    with q2:
        if st.button("😟 Cemas", use_container_width=True):
            quick = "Aku cemas terus akhir-akhir ini."
    with q3:
        if st.button("🔥 Berantem", use_container_width=True):
            quick = "Aku berantem sama orang yang aku sayang."
    with q4:
        if st.button("🧠 Overthinking", use_container_width=True):
            quick = "Aku overthinking sampai susah tidur."

    # Render chat history (FIX: chip render sebagai HTML, teks tetap bubble)
    for role, msg in st.session_state.chat:
        with st.chat_message(role):
            if role == "user":
                st.markdown(bubble_text(msg, "user"), unsafe_allow_html=True)
            else:
                chip, text = split_chip_and_text(msg)
                if chip:
                    st.markdown(chip, unsafe_allow_html=True)
                    st.markdown(bubble_text(text, "ai"), unsafe_allow_html=True)
                else:
                    st.markdown(bubble_text(msg, "ai"), unsafe_allow_html=True)

    user_text = st.chat_input("Tulis ceritamu di sini...")

    # allow quick prompt to act like user input
    if quick and not user_text:
        user_text = quick

    if user_text:
        st.session_state.chat.append(("user", user_text))

        # Safety response
        if is_crisis(user_text):
            st.session_state.chat.append(("assistant", CRISIS_RESPONSE))
            st.rerun()

        intent, conf = predict_intent_with_conf(user_text)

        # Build more human reply (local)
        reply_text = build_local_reply(
            user_text=user_text,
            intent=intent,
            conf=conf,
            mem=st.session_state.mem,
            mode=mode,
            min_conf=min_conf
        )

        # prepend chip (disimpan sebagai HTML + teks)
        if show_intent:
            reply = chip_html(intent, conf) + "\n\n" + reply_text
        else:
            reply = reply_text

        time.sleep(0.15)
        st.session_state.chat.append(("assistant", reply))
        st.rerun()

# =========================
# Insight tab
# =========================
with tab_insight:
    st.subheader("📊 Insight (untuk laporan tugas)")
    colA, colB, colC = st.columns(3)

    total_rows = 0
    intent_counts = None
    try:
        df = pd.read_csv(DATA_PATH)
        total_rows = len(df)
        if "intent" in df.columns:
            intent_counts = df["intent"].value_counts()
    except Exception:
        df = None

    with colA:
        st.metric("Dataset (baris)", f"{total_rows}")
    with colB:
        st.metric("Ambang confidence", f"{min_conf:.2f}")
    with colC:
        st.metric("Mode", mode)

    st.markdown("<div class='rc-divider'></div>", unsafe_allow_html=True)

    if df is None or intent_counts is None:
        st.warning("Dataset tidak bisa dibaca. Pastikan `data/intents.csv` ada dan kolomnya: text,intent")
    else:
        st.write("Distribusi data per intent (semakin seimbang, model makin stabil):")
        st.bar_chart(intent_counts)

        st.info(
            "Rekomendasi biar respons makin bagus:\n"
            "- Minimal **30–50 contoh per intent** (8 intent → 240–400 baris)\n"
            "- Variasi bahasa (gaul/typo ringan): 'gk', 'cape', 'bgt', 'kepikiran'\n"
            "- Tambah contoh spesifik: putus/selingkuh, konflik keluarga, tugas kuliah, insecure"
        )

    st.markdown("<div class='rc-divider'></div>", unsafe_allow_html=True)
    st.write("✅ Model yang dipakai:")
    st.code(str(MODEL_PATH.resolve()))

# =========================
# About tab
# =========================
with tab_about:
    st.subheader("ℹ️ Tentang Ruang Cerita")
    st.write(
        "Ruang Cerita adalah chatbot curhat yang di buat sebagai teman cerita dikala tidak ada yang mau mendengar atau memberi saran kepada kamu.\n\n"
        "**Komponen utama:**\n"
        "- Intent classifier: TF-IDF + Logistic Regression (train.py)\n"
        "- Dialog Manager: memori singkat + stage percakapan + follow-up spesifik (dialog_manager.py)\n"
        "- Safety rules: deteksi kata-kata krisis (safety.py)\n\n"
        "**Kenapa terasa lebih manusiawi?**\n"
        "- Tidak mengulang satu kalimat fallback\n"
        "- Mengingat konteks (topik/intent terakhir)\n"
        "- Follow-up lebih relevan dengan cerita user"
    )
    st.markdown("<div class='rc-divider'></div>", unsafe_allow_html=True)
    st.caption("Catatan: Ini bukan pengganti bantuan profesional. Jika kamu merasa tidak aman, hubungi layanan darurat setempat.")
