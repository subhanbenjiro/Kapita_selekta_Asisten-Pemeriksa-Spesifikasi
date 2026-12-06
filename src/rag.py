"""Retrieval TF-IDF (tanpa unduhan model). Metadata (komponen, bagian) ikut di-index agar chunk komponen salah tidak terambil.
Untuk embedding semantik, ganti kelas Retriever; antarmuka cari() tetap."""
import pickle
import re

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from . import config


# Dokumen rujukan berbahasa Inggris, pertanyaan pengguna sering berbahasa Indonesia. TF-IDF hanya mencocokkan kata,
# jadi kueri retrieval diperluas dengan padanan istilah teknis. Teks yang dikirim ke model TIDAK diubah.
KAMUS_ID_EN = {
    "tegangan": "voltage", "catu": "supply", "daya": "power", "maksimum": "maximum", "minimum": "minimum",
    "absolut": "absolute", "mutlak": "absolute", "arus": "current", "masukan": "input", "keluaran": "output",
    "tinggi": "high", "rendah": "low", "suhu": "temperature", "kelembapan": "humidity", "kelembaban": "humidity",
    "frekuensi": "frequency", "baterai": "battery", "konsumsi": "consumption", "tidur": "sleep",
    "pembacaan": "reading", "akurasi": "accuracy", "ketelitian": "accuracy", "resolusi": "resolution",
    "tanah": "soil", "sensor": "sensor", "pin": "pin", "digital": "digital", "kecepatan": "speed", "waktu": "time",
    "batas": "limit rating", "rentang": "range", "operasi": "operating", "pengukuran": "measurement",
    "hambatan": "resistance", "kapasitas": "capacity", "ukur": "measured", "aman": "safe",
}


def perluas_kueri(kueri: str) -> str:
    """Tambahkan padanan Inggris untuk kata Indonesia yang ada di kamus. Kueri asli tetap dipertahankan."""
    tambahan = [KAMUS_ID_EN[k] for k in re.findall(r"[^\W\d_]+", kueri.lower()) if k in KAMUS_ID_EN]
    return f"{kueri} {' '.join(tambahan)}" if tambahan else kueri


def _dokumen_index(c: dict) -> str:
    return f"{c['komponen']} {c['dokumen']} {c['bagian']} {c['teks']}"


class Retriever:
    def __init__(self, chunks: list):
        self.chunks = chunks
        self.vec = TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True, token_pattern=r"(?u)\b[\w.µΩ°%-]+\b")
        self.mat = self.vec.fit_transform([_dokumen_index(c) for c in chunks])

    def cari(self, kueri: str, top_n: int = config.TOP_N):
        sk = cosine_similarity(self.vec.transform([perluas_kueri(kueri)]), self.mat)[0]
        urut = sk.argsort()[::-1][:top_n]
        return [(self.chunks[i], float(sk[i])) for i in urut]

    def simpan(self, path=config.INDEX_PATH):
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "wb") as f:
            pickle.dump(self.chunks, f)

    @classmethod
    def muat(cls, path=config.INDEX_PATH):
        with open(path, "rb") as f:
            return cls(pickle.load(f))


def baseline_kata_kunci(chunks: list, kueri: str, top_n: int = 3):
    """GARIS DASAR pembanding: pencarian kata kunci murni (jumlah kata kueri yang muncul), tanpa model dan tanpa penolakan."""
    kata = {k for k in re.findall(r"\w+", kueri.lower()) if len(k) > 2}
    skor = [(sum(k in c["teks"].lower() for k in kata), c) for c in chunks]
    skor.sort(key=lambda x: x[0], reverse=True)
    return [(c, s) for s, c in skor[:top_n] if s > 0]
