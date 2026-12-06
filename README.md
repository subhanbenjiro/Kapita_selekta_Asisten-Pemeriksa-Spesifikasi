# Asisten Pemeriksa Spesifikasi dan Kompatibilitas Komponen dari Datasheet untuk Perancangan Sistem IoT

Proyek Kapita Selekta: AI Engineering (Ganjil 2026/2027), ITK. Nama: Silluet Subhan Benjiro | NIM: [ISI] | K = 81.

Menjawab pertanyaan spesifikasi dan kompatibilitas komponen IoT hanya dari dokumen terkurasi, dengan keluaran JSON terstruktur, kutipan bukti harfiah, dan penolakan bila tidak ada dasar.

## Status
Ubah menjadi [x] hanya bila benar-benar selesai.
- [ ] Rancangan sistem (docs/rancangan-sistem.md)
- [ ] Prompt v1 dan v1.1 diuji (bukti/)
- [ ] Skema JSON tertutup dan validasi harfiah (`src/schema.py`, 13 uji lokal di `tests/`)
- [ ] 6 dokumen rujukan dicatat (data/DAFTAR-DOKUMEN.md)
- [ ] RAG dan penolakan tanpa dasar
- [ ] Aplikasi web Streamlit (`app.py`): pemeriksa, kalkulator, dialog persetujuan simpan, daftar ringkasan
- [ ] Tool: cari_datasheet, cek_batas, simpan_ringkasan_desain (persetujuan manusia)
- [ ] Set uji 15 kasus dan laporan evaluasi (docs/set-uji-dan-evaluasi.md)
- [ ] Biaya, kajian risiko, pernyataan etis (docs/kajian-risiko-etika.md)

## Cara membuat dan menjalankan AI-nya
Urutan lengkap ada di [LANGKAH-LANGKAH.md](LANGKAH-LANGKAH.md). Peta kode dan aturan kerja ada di [AGENTS.md](AGENTS.md).

## Menjalankan
```
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # isi kunci API sendiri; JANGAN di-commit
python -m pytest -q                 # uji logika lokal tanpa model
python -m src.main ingest           # PDF -> indeks
python -m src.main tanya "..."       # satu pertanyaan
python -m src.main agen "..."        # tugas berlangkah + persetujuan manusia
python -m src.main evaluasi         # 15 kasus + garis dasar kata kunci
streamlit run app.py                # aplikasi web (3 tab)
python alat/cek_kesiapan.py         # periksa sebelum kumpul
```

## Batasan saat ini
[ISI: jujur, mis. pengujian semi-manual, tabel PDF dapat rusak, kompatibilitas dua dokumen lemah, satu penilai]

## Sumber
Daftar di data/DAFTAR-DOKUMEN.md. Berkas PDF tidak disertakan di repo.

## Catatan
Sistem ini bantuan baca, bukan pengganti datasheet resmi, dan tidak untuk rangkaian tegangan jaringan atau keselamatan jiwa.
Hubungan dengan tugas akhir: [ISI pernyataan pemberitahuan sesuai aturan mata kuliah].
