from pathlib import Path
import pandas as pd

DATA_PATH = Path("data/intents.csv")

# 8 intent: anxiety, sadness, burnout, overthinking, conflict, lonely, anger, self_esteem
SEED_DATA = [
    # anxiety
    ("Aku cemas terus akhir-akhir ini", "anxiety"),
    ("Aku takut gagal dan kepikiran terus", "anxiety"),
    ("Aku deg-degan kalau ingat besok presentasi", "anxiety"),
    ("Aku panik kalau mikirin masa depan", "anxiety"),

    # sadness
    ("Aku sedih banget habis putus", "sadness"),
    ("Aku ngerasa hampa dan kosong", "sadness"),
    ("Aku nangis terus belakangan ini", "sadness"),
    ("Hari ini rasanya berat banget", "sadness"),

    # burnout
    ("Aku capek banget kuliah, tugas numpuk", "burnout"),
    ("Aku burnout, rasanya mau menyerah", "burnout"),
    ("Aku lelah mental dan fisik", "burnout"),
    ("Aku kewalahan sama semua hal", "burnout"),

    # overthinking
    ("Aku overthinking terus sampai susah tidur", "overthinking"),
    ("Pikiranku muter terus gak berhenti", "overthinking"),
    ("Aku selalu mikir kemungkinan buruk", "overthinking"),
    ("Aku menyesal dan mengulang-ulang kejadian", "overthinking"),

    # conflict
    ("Aku berantem sama orang tua, pusing", "conflict"),
    ("Aku ribut sama pasangan", "conflict"),
    ("Aku konflik sama temen dekat", "conflict"),
    ("Aku takut ngomong karena nanti jadi ribut", "conflict"),

    # lonely
    ("Aku ngerasa sendirian, kayak gak punya temen", "lonely"),
    ("Aku kesepian walau banyak orang", "lonely"),
    ("Aku bingung harus cerita ke siapa", "lonely"),
    ("Aku merasa terasing di lingkungan", "lonely"),

    # anger
    ("Aku marah banget sama temenku", "anger"),
    ("Aku kesal dan pengen meledak", "anger"),
    ("Aku emosi karena diperlakukan buruk", "anger"),
    ("Aku jengkel banget sama sikapnya", "anger"),

    # self_esteem
    ("Aku insecure sama diri sendiri", "self_esteem"),
    ("Aku ngerasa gak cukup baik", "self_esteem"),
    ("Aku minder terus", "self_esteem"),
    ("Aku gak percaya diri", "self_esteem"),
]

def ensure_dataset():
    DATA_PATH.parent.mkdir(parents=True, exist_ok=True)
    if DATA_PATH.exists():
        return
    df = pd.DataFrame(SEED_DATA, columns=["text", "intent"])
    df.to_csv(DATA_PATH, index=False, encoding="utf-8")
    print(f"[OK] Dataset awal dibuat: {DATA_PATH.resolve()}")

if __name__ == "__main__":
    ensure_dataset()
