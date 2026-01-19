import re

CRISIS_PATTERNS = [
    r"\bbunuh diri\b",
    r"\bpengen mati\b",
    r"\bpingin mati\b",
    r"\bmengakhiri hidup\b",
    r"\bnyakitin diri\b",
    r"\bmelukai diri\b",
    r"\bself[\s-]?harm\b",
]

def is_crisis(text: str) -> bool:
    t = text.lower()
    return any(re.search(pat, t) for pat in CRISIS_PATTERNS)

CRISIS_RESPONSE = (
    "Aku prihatin kamu ngerasa seberat itu. Kamu nggak sendirian.\n\n"
    "Aku bukan tenaga profesional. Kalau kamu merasa *tidak aman* atau ada dorongan menyakiti diri, "
    "tolong segera cari bantuan:\n"
    "- Darurat Indonesia: 112\n"
    "- Layanan medis: 119\n"
    "- Atau hubungi orang terdekat untuk menemani\n\n"
    "Boleh jawab: **kamu lagi aman sekarang nggak?**"
)
