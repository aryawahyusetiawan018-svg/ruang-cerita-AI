import re

TOPIC_KEYWORDS = {
    "relationship": ["putus", "pacar", "mantan", "selingkuh", "cemburu", "toxic", "ghosting"],
    "family": ["orang tua", "ayah", "ibu", "keluarga", "rumah", "adik", "kakak"],
    "college": ["kuliah", "tugas", "skripsi", "uas", "uts", "nilai", "dosen", "kampus"],
    "work": ["kerja", "kantor", "bos", "deadline", "shift"],
    "friends": ["teman", "sahabat", "circle", "dijauhi", "dibully"],
    "finance": ["uang", "keuangan", "hutang", "bayar", "kos"],
}

def detect_topic(text: str) -> str | None:
    t = text.lower()
    for topic, kws in TOPIC_KEYWORDS.items():
        for k in kws:
            if k in t:
                return topic
    return None

def detect_signal(text: str) -> str | None:
    t = text.lower()
    if re.search(r"\bselingkuh\b|\bbohong\b|\bkepercayaan\b", t):
        return "trust_issue"
    if re.search(r"\bcapek\b|\bkewalahan\b|\bburnout\b", t):
        return "overload"
    if re.search(r"\bpanik\b|\bdeg[- ]?degan\b|\bcemas\b", t):
        return "anxious"
    return None
