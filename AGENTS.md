# AGENTS.md — panduan untuk asisten AI dan peninjau repo

Proyek: Asisten Pemeriksa Spesifikasi dan Kompatibilitas Komponen dari Datasheet untuk Perancangan Sistem IoT
(Kapita Selekta: AI Engineering, Ganjil 2026/2027, K = 81).

## Prinsip
- Model mengusulkan, kode memeriksa, manusia menyetujui. Jangan memindahkan pemeriksaan batas, perhitungan, validasi skema, atau keputusan menolak ke model.
- Jawaban hanya dari dokumen terkurasi. Tanpa dasar → TIDAK_ADA_DI_SUMBER. Jangan jatuh ke pengetahuan umum model.
- Di luar lingkup: rangkaian tegangan jaringan atau keselamatan jiwa (DITOLAK), PCB, pengganti datasheet resmi.

## Peta repo
- `src/schema.py` validasi harfiah dan skema tertutup · `src/pipeline.py` alur satu langkah · `src/agent.py` agen berbatas langkah
- `src/tools.py` tool dan batas kewenangan · `src/rag.py`, `src/ingest.py` retrieval · `src/evaluate.py` evaluasi dan garis dasar
- `app.py` aplikasi web Streamlit · `src/web_core.py`, `src/web_skema.py` alur dan validator skema datar untuk web
- `prompts/` prompt berversi · `docs/` rancangan, progres, guardrails, set uji, risiko · `docs/bukti/` tangkapan layar uji · `data/` daftar dokumen (PDF tidak disertakan)

## Aturan untuk siapa pun yang mengubah repo
- Jangan menulis hasil uji, prediksi, tangkapan layar, token, atau biaya yang tidak berasal dari pengukuran nyata. Kolom bukti diisi pemilik proyek.
- Jangan commit `.env`, kunci API, atau PDF datasheet.
- Setelah mengubah kode: `python -m pytest -q` harus lolos. Sebelum mengumpulkan: `python alat/cek_kesiapan.py`.
