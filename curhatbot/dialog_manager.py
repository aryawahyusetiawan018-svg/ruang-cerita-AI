from __future__ import annotations
import random
import re
from dataclasses import dataclass, field
from typing import Optional, Set

# -------------------------
# Topic & signal extraction
# -------------------------
TOPIC_KEYWORDS = {
    "relationship": ["pacar", "mantan", "putus", "selingkuh", "cemburu", "toxic", "ghosting", "dibohongi", "kepercayaan", "chat", "gebetan"],
    "family": ["orang tua", "ayah", "ibu", "keluarga", "rumah", "adik", "kakak", "disuruh", "dimarahin"],
    "college": ["kuliah", "tugas", "skripsi", "uas", "uts", "nilai", "dosen", "kampus", "sidang", "presentasi", "deadline"],
    "work": ["kerja", "kantor", "bos", "deadline", "shift", "gaji", "rekan kerja", "atasan"],
    "friends": ["teman", "sahabat", "circle", "dibully", "dijauhi", "diomongin", "gosip", "toxic friend"],
    "finance": ["uang", "keuangan", "hutang", "bayar", "kos", "tagihan", "cicilan", "bokek"],
}

SIGNALS = {
    "trust_issue": [r"\bselingkuh\b", r"\bdibohongi\b", r"\bbohong\b", r"\bkepercayaan\b", r"\bchat sama\b"],
    "panic": [r"\bpanik\b", r"\bdeg[- ]?degan\b", r"\bsesak\b", r"\btangan dingin\b"],
    "sleep": [r"\bsusah tidur\b", r"\binsomnia\b", r"\bgak bisa tidur\b", r"\bjam 3\b"],
    "overload": [r"\bkewalahan\b", r"\bburnout\b", r"\bcapek banget\b", r"\bnggak sanggup\b", r"\bketeteran\b"],
    "crying": [r"\bnangis\b", r"\bnetes\b", r"\bmewek\b"],
}

COMMON_FEELING_Q = [
    "Kalau kamu kasih nama ke perasaanmu sekarang, itu lebih ke sedih, marah, kecewa, atau capek?",
    "Perasaan itu muncul sejak kapan? Ada momen tertentu yang jadi pemicunya?",
    "Kalau skala 0–10, seberat apa rasanya sekarang?",
    "Kalau kamu bayangin ‘lega sedikit’, hal apa yang paling kamu butuhin saat ini?",
]

def detect_topic(text: str) -> Optional[str]:
    t = text.lower()
    for topic, kws in TOPIC_KEYWORDS.items():
        for k in kws:
            if k in t:
                return topic
    return None

def detect_signal(text: str) -> Optional[str]:
    t = text.lower()
    for name, pats in SIGNALS.items():
        for p in pats:
            if re.search(p, t):
                return name
    return None

def is_question(text: str) -> bool:
    t = text.lower().strip()
    if t.endswith("?"):
        return True
    starters = ["kenapa", "mengapa", "gimana", "bagaimana", "apa", "wajar", "normal", "harus", "boleh", "cara", "tips", "menurut kamu"]
    return any(t.startswith(s) for s in starters)

# -------------------------
# Memory
# -------------------------
@dataclass
class Memory:
    topic: Optional[str] = None
    signal: Optional[str] = None
    last_intent: Optional[str] = None
    stage: int = 1
    asked: Set[str] = field(default_factory=set)

def pick_unique(bank: list[str], asked: Set[str], key: str) -> str:
    candidates = []
    for q in bank:
        k = f"{key}:{q}"
        if k not in asked:
            candidates.append(q)
    if not candidates:
        asked.clear()
        candidates = bank[:]
    q = random.choice(candidates)
    asked.add(f"{key}:{q}")
    return q

# -------------------------
# Human-like building blocks
# -------------------------
OPENERS = [
    "Aku di sini ya.",
    "Aku dengerin kamu.",
    "Oke, pelan-pelan aja.",
    "Gak apa-apa, cerita aja.",
    "Sini, aku temenin.",
    "Tenang, aku baca ceritamu.",
    "Aku fokus ke kamu sekarang.",
    "Santai aja, gak perlu buru-buru.",
    "Aku ada di sini buat kamu.",
    "Ambil waktu kamu, aku nunggu.",
]

VALIDATIONS = [
    "Perasaan kamu valid kok.",
    "Wajar banget kalau kamu ngerasa kayak gitu.",
    "Itu berat—kamu nggak lebay.",
    "Kalau di posisi kamu, banyak orang juga bakal ngerasa sama.",
    "Aku paham, ini bukan hal kecil.",
    "Reaksi kamu masuk akal dengan situasinya.",
    "Kamu gak berlebihan sama sekali.",
    "Perasaan ini manusiawi banget.",
    "Gak salah kok ngerasa kayak gini.",
    "Apa yang kamu rasain ada alasannya.",
]

REFLECTIONS = [
    "Aku bisa bayangin itu bikin hati capek.",
    "Kedengerannya ini nguras emosi kamu.",
    "Aku nangkep ini lagi berat buat kamu sekarang.",
    "Ini situasi yang wajar bikin pikiran kamu ke mana-mana.",
    "Aku ngerti, ini bukan hal yang gampang dilewatin.",
    "Kayaknya kamu lagi nahan banyak hal sendirian.",
    "Situasi ini bikin siapa pun gampang kelelahan.",
    "Ini bukan masalah sepele buat kamu.",
    "Ada beban yang kelihatannya belum sempat kamu turunin.",
    "Wajar kalau kondisi kayak gini bikin kamu kepikiran terus.",
]

SUGGESTIONS_MICRO = [
    "Kalau kamu mau langkah kecil: tulis 3 hal—(1) apa yang terjadi, (2) apa yang kamu rasain, (3) apa yang kamu butuhin.",
    "Kalau kepala lagi rame, coba napas 4-2-6 (tarik 4 detik, tahan 2, hembus 6) ulang 3x.",
    "Kalau kamu keburu panik, coba grounding: sebut 5 benda yang kamu lihat di sekitar.",
    "Kalau kamu capek, gak harus beresin semuanya hari ini. Pilih 1 hal kecil dulu.",
    "Kalau memungkinkan, minum air dulu dan tarik napas pelan.",
    "Kamu boleh istirahat sebentar tanpa merasa bersalah.",
    "Kadang berhenti sebentar itu juga bentuk maju.",
    "Gak apa-apa kalau hari ini kamu cuma bertahan.",
    "Kalau pikiran muter, coba alihin badan dulu (mandi, jalan sebentar).",
    "Kamu gak harus kuat terus-terusan.",
]

# -------------------------
# Follow-up question banks
# -------------------------
def follow_up_question(intent: str, topic: Optional[str], signal: Optional[str], stage: int) -> str:
    if intent == "relationship":
        if stage == 1:
            return random.choice([
                "Pernah gak kamu ngerasa hubungan ini lebih berat dari yang seharusnya?",
                "Apakah kamu masih merasa dihargai di hubungan ini?",
                "Sejak kapan kamu mulai ngerasa ada yang berubah?",
            ])
        elif stage == 2:
            return random.choice([
                "Bagian mana yang paling bikin kamu sakit hati?",
                "Apa yang kamu harapkan dari pasangan kamu sekarang?",
            ])
        else:
            return random.choice([
                "Kamu pengin bertahan atau pengin cari jalan keluar?",
                "Apa yang paling kamu butuhin kalau mau lanjut ke depan?",
            ])

    elif intent == "work":
        if stage == 1:
            return random.choice([
                "Bagian kerjaan mana yang paling bikin capek?",
                "Tekanannya lebih ke tugas atau ke orang-orangnya?",
            ])
        elif stage == 2:
            return random.choice([
                "Apa yang menurut kamu bisa bikin kerjaan ini lebih ringan?",
                "Ada orang di kantor yang bisa kamu andalkan?",
            ])
        else:
            return random.choice([
                "Kamu pengin bertahan dulu atau mulai cari opsi lain?",
                "Langkah kecil apa yang mungkin kamu ambil?",
            ])

    return random.choice([
        "Bagian mana yang paling berat buat kamu?",
        "Perasaan apa yang paling kerasa sekarang?",
    ])

# -------------------------
# Main reply builder
# -------------------------
def build_local_reply(
    user_text: str,
    intent: str,
    conf: float,
    mem: Memory,
    mode: str,
    min_conf: float
) -> str:
    topic = detect_topic(user_text)
    signal = detect_signal(user_text)

    if topic:
        mem.topic = topic
    if signal:
        mem.signal = signal

    use_intent = intent if conf >= min_conf else (mem.last_intent or intent)

    if conf >= min_conf:
        mem.stage = min(mem.stage + 1, 3)
        mem.last_intent = use_intent
    else:
        mem.stage = 1

    opener = pick_unique(OPENERS, mem.asked, "open")
    validation = pick_unique(VALIDATIONS, mem.asked, "valid")
    reflection = pick_unique(REFLECTIONS, mem.asked, "reflect")
    follow_up = follow_up_question(use_intent, mem.topic, mem.signal, mem.stage)

    reply = f"{opener} {validation}\n\n{reflection}\n\n{follow_up}"

    if mode == "Minta saran ringan" and random.random() < 0.7:
        reply += "\n\n" + pick_unique(SUGGESTIONS_MICRO, mem.asked, "suggest")

    return reply
