import random

# 8 intent: anxiety, sadness, burnout, overthinking, conflict, lonely, anger, self_esteem
TEMPLATES = {
    "anxiety": {
        "validate": [
            "Wajar banget kalau kamu merasa cemas.",
            "Aku dengar kamu lagi tegang dan kepikiran.",
            "Kecemasan itu melelahkan—makasih udah cerita."
        ],
        "ask": [
            "Kalau dipikir-pikir, pemicu terbesarnya apa?",
            "Biasanya cemasnya muncul pas kapan?",
            "Hal paling kamu takutkan terjadi apa?"
        ],
        "tips": [
            "Kalau kamu mau, kita pisahkan: mana yang bisa kamu kontrol vs yang belum bisa.",
            "Boleh tulis 1–2 langkah kecil yang bisa kamu lakukan hari ini.",
            "Coba cek: ini fakta kuat atau lebih ke skenario buruk?"
        ],
    },

    "sadness": {
        "validate": [
            "Aku ikut sedih dengernya.",
            "Perasaan kamu valid banget.",
            "Kedengerannya ini berat untuk kamu."
        ],
        "ask": [
            "Bagian mana yang paling nyesek sekarang?",
            "Kamu lebih butuh didengerin atau pengin cari langkah kecil dulu?",
            "Kalau kamu cerita sedikit, yang terjadi apa?"
        ],
        "tips": [
            "Kalau memungkinkan, rawat diri dulu: makan, minum, mandi, istirahat—hal kecil tapi penting.",
            "Boleh tulis satu kalimat: 'Hari ini berat karena…' supaya perasaan lebih rapi.",
            "Kalau kamu mau, kita cari 1 aktivitas kecil yang biasanya bikin kamu agak mendingan."
        ],
    },

    "burnout": {
        "validate": [
            "Capek banget ya—kamu udah berjuang sejauh ini.",
            "Burnout itu nyata, dan kamu nggak lebay.",
            "Wajar kalau kamu kewalahan."
        ],
        "ask": [
            "Yang paling nguras energi kamu belakangan ini apa?",
            "Kalau harus pilih, mana yang paling mendesak dibereskan dulu?",
            "Kamu merasa capek fisik, mental, atau dua-duanya?"
        ],
        "tips": [
            "Coba aturan 10 menit: kerjain 10 menit dulu, lalu evaluasi.",
            "Bikin daftar: must do / should do / bisa ditunda.",
            "Kalau bisa, istirahat beneran 5–10 menit (tanpa scroll) biar otak reset."
        ],
    },

    "overthinking": {
        "validate": [
            "Overthinking itu bikin kepala berisik, ya.",
            "Aku paham, pikiran yang muter terus itu melelahkan.",
            "Makasih udah cerita—ini nggak gampang."
        ],
        "ask": [
            "Pikiran apa yang paling sering muter belakangan ini?",
            "Kalau ditarik garis, kekhawatiran terbesarnya apa?",
            "Ini lebih tentang masa lalu, atau masa depan?"
        ],
        "tips": [
            "Coba tulis: fakta vs asumsi. Ini sering bantu menurunkan intensitas overthinking.",
            "Kalau pikiran 'pasti buruk', coba ganti jadi 'kemungkinan' lalu cari alternatifnya.",
            "Boleh coba grounding 5-4-3-2-1 biar balik ke 'saat ini'."
        ],
    },

    "conflict": {
        "validate": [
            "Konflik itu bikin sesak, aku paham.",
            "Wajar kalau kamu merasa emosi dan campur aduk.",
            "Kedengerannya kamu lagi disalahpahami atau nggak dianggap."
        ],
        "ask": [
            "Kamu pengin hasil akhirnya seperti apa dari masalah ini?",
            "Masalahnya mulai dari kejadian apa?",
            "Kamu lebih merasa marah, kecewa, atau sedih?"
        ],
        "tips": [
            "Coba fokus ke kebutuhan: kamu butuh didengar, dihargai, atau kejelasan?",
            "Kalau mau ngobrol, bisa pakai pola: 'Aku merasa… ketika… aku butuh…'.",
            "Boleh tentukan batas: hal apa yang kamu nggak mau terjadi lagi?"
        ],
    },

    "lonely": {
        "validate": [
            "Kesepian itu berat, apalagi kalau dipendam.",
            "Aku dengar kamu merasa sendirian.",
            "Makasih udah jujur—itu butuh keberanian."
        ],
        "ask": [
            "Kamu paling sering ngerasa sepi di situasi apa?",
            "Ada satu orang yang relatif aman buat diajak ngobrol nggak?",
            "Kamu lebih butuh teman ngobrol atau butuh merasa dimengerti?"
        ],
        "tips": [
            "Mulai kecil: chat satu orang yang kamu percaya, meski cuma bilang 'lagi butuh temen ngobrol'.",
            "Aktivitas komunitas/kelas/UKM bisa jadi pintu awal ketemu orang baru.",
            "Kalau kamu mau, kita susun langkah kecil buat memperluas support kamu."
        ],
    },

    "anger": {
        "validate": [
            "Marah itu wajar—ada sesuatu yang kamu anggap nggak adil.",
            "Aku paham kamu lagi kesal banget.",
            "Emosi kamu valid."
        ],
        "ask": [
            "Apa yang paling memicu marah kamu?",
            "Kalau kamu ceritain kronologinya, bagian mana yang paling nyebelin?",
            "Kamu pengin meluapkan dulu atau langsung cari solusi?"
        ],
        "tips": [
            "Boleh jeda 60 detik: tarik napas pelan sebelum ambil keputusan.",
            "Kalau mau ngomong, fokus ke perilaku (bukan menyerang orangnya).",
            "Kadang membantu kalau kamu tulis dulu poin yang mau disampaikan."
        ],
    },

    "self_esteem": {
        "validate": [
            "Aku dengar kamu lagi keras sama diri sendiri.",
            "Insecure itu berat—kamu nggak sendirian.",
            "Kedengerannya kamu lagi meragukan diri sendiri."
        ],
        "ask": [
            "Bagian mana dari diri kamu yang paling sering kamu kritik?",
            "Kapan kamu mulai merasa 'nggak cukup'?",
            "Kalau kamu nilai diri kamu 0–10 hari ini, kamu ada di angka berapa?"
        ],
        "tips": [
            "Latihan kecil: sebut 1 hal yang kamu lakukan baik minggu ini (sekecil apa pun).",
            "Kalau kamu membandingkan diri, coba tanya: standar ini realistis nggak?",
            "Boleh bikin daftar 3 kekuatan kamu (skill/sifat), pelan-pelan aja."
        ],
    },
}

FALLBACKS = [
    "Aku dengerin kamu. Boleh ceritain lebih detail: yang paling berat bagian mana?",
    "Oke, aku di sini. Emosi yang paling dominan kamu rasain sekarang apa?",
    "Makasih udah cerita. Kalau diurut, kejadian ini mulai dari kapan?",
    "Kamu pengin aku lebih banyak dengerin atau bantu cari langkah kecil dulu?",
    "Aku paham. Bagian mana yang paling bikin kamu kepikiran terus?"
]

COPING = [
    "Latihan napas: tarik 4 detik, tahan 2 detik, hembus 6 detik (ulang 3x).",
    "Grounding 5-4-3-2-1: 5 yang kamu lihat, 4 yang kamu rasakan, 3 yang kamu dengar, 2 yang kamu cium, 1 yang kamu kecap.",
    "Journaling 3 kalimat: 'Aku merasa…', 'Pemicu utamanya…', 'Langkah kecil yang bisa kucoba…'."
]

def build_response(intent: str, mode: str) -> str:
    data = TEMPLATES.get(intent)
    if not data:
        base = random.choice(FALLBACKS)
    else:
        v = random.choice(data["validate"])
        a = random.choice(data["ask"])
        base = f"{v} {a}"

    if mode == "Minta saran ringan":
        extras = []
        if data and random.random() < 0.7:
            extras.append(random.choice(data["tips"]))
        if random.random() < 0.7:
            extras.append(random.choice(COPING))
        if extras:
            base += "\n\n" + "\n\n".join(extras)

    return base

def pick_fallback(mode: str) -> str:
    base = random.choice(FALLBACKS)
    if mode == "Minta saran ringan" and random.random() < 0.7:
        base += "\n\n" + random.choice(COPING)
    return base
