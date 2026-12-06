# Asisten Pemeriksa Spesifikasi dan Kompatibilitas Komponen dari Datasheet untuk Perancangan Sistem IoT

[![Uji otomatis](https://github.com/USERNAME/kapita-selekta-asisten-datasheet-iot/actions/workflows/test.yml/badge.svg)](https://github.com/USERNAME/kapita-selekta-asisten-datasheet-iot/actions/workflows/test.yml)

Aplikasi untuk membantu mahasiswa Teknik Elektro dan teknisi pemula membaca datasheet saat merancang node sensor IoT. Pengguna mengajukan pertanyaan spesifikasi atau kompatibilitas, sistem mengambil potongan dokumen yang relevan, model menyusun jawaban JSON terstruktur, lalu **kode** memeriksa bahwa setiap nilai punya kutipan bukti harfiah dari dokumen. Tanpa dasar di dokumen, sistem menolak menjawab.

> **Sistem ini bantuan baca, bukan pengganti datasheet resmi.** Tidak boleh dipakai sebagai satu-satunya dasar rancangan rangkaian tegangan jaringan atau yang menyangkut keselamatan jiwa; permintaan seperti itu ditolak.

## Identitas

| | |
|---|---|
| Mata kuliah | Kapita Selekta: AI Engineering (2 SKS), Ganjil 2026/2027 |
| Institusi | Institut Teknologi Kalimantan (ITK), Teknik Elektro |
| Penyusun | Silluet Subhan Benjiro (NIM [ISI]) |
| Kode peserta | K = 81 (min. 6 dokumen rujukan, min. 15 kasus uji, min. 3 tool, mode output ringkas tidak wajib) |

## Isi sistem

| Lapisan | Fungsi | Berkas utama |
|---|---|---|
| 1. Validasi keluaran | Skema JSON tertutup, bukti harus muncul harfiah di chunk rujukan, nilai harus ada di bukti, rujukan hanya dari chunk terambil | `src/schema.py`, `src/web_skema.py` |
| 2. Alur tanya-jawab | Pra-pemeriksaan (kosong, tegangan jaringan → DITOLAK tanpa model), retrieval dengan ambang, model, validasi kode, ulang sekali, lalu `GAGAL_VALIDASI` | `src/pipeline.py`, `src/web_core.py`, `prompts/` |
| 3. RAG | PDF → chunk (tabel dijaga utuh), pencarian TF-IDF dengan metadata komponen, penolakan bila skor di bawah ambang | `src/ingest.py`, `src/rag.py`, `data/` |
| 4. Agen | Tugas berlangkah dengan batas langkah, 5 tool berbatas kewenangan, persetujuan manusia sebelum menulis berkas | `src/agent.py`, `src/tools.py`, `docs/rancangan-agent.md` |
| 5. Antarmuka | Aplikasi Streamlit 3 tab (pemeriksa, kalkulator, ringkasan tersimpan) dan CLI | `app.py`, `src/main.py` |
| 6. Evaluasi | Set uji 15 kasus, garis dasar kata kunci, catatan token dan biaya | `src/evaluate.py`, `data/set-uji.csv`, `src/llm.py` |

Keselarasan kode dengan dokumen rancangan UTS: `docs/selaras-rancangan-sistem.md`. Batas akses dan celah yang diketahui: `docs/guardrails.md`. Status pekerjaan: `docs/PROGRES.md`.

## Menjalankan

```bash
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env          # isi ANTHROPIC_API_KEY sendiri; JANGAN di-commit
python -m pytest -q                  # uji logika lokal, tanpa model dan tanpa biaya
python -m src.main ingest            # PDF di data/pdf/ -> indeks
python -m src.main tanya "..."       # satu pertanyaan
python -m src.main agen "..."        # tugas berlangkah + persetujuan manusia
python -m src.main evaluasi          # 15 kasus + garis dasar kata kunci
streamlit run app.py                 # aplikasi web
python alat/cek_kesiapan.py          # periksa sebelum kumpul
```

Tanpa `ANTHROPIC_API_KEY`, aplikasi web tetap jalan dalam mode pencarian saja (menampilkan chunk yang akan dikirim ke model). Urutan mengerjakan lengkap: `docs/LANGKAH-LANGKAH.md`. Cara push: `docs/PUSH-KE-GITHUB.md`. Peta kode: `AGENTS.md`.

## Cara uji dan hasilnya

### Uji otomatis (tanpa kunci model)

28 uji otomatis, semuanya lulus: `python -m pytest -q` → `28 passed` (6 Desember 2026, Python 3.12.3, pytest 9.2.0). Jalankan ulang di mesinmu dan catat hasilnya.

| Berkas | Yang diuji | Jumlah uji |
|---|---|---|
| `tests/test_lokal.py` | Validasi skema dan grounding, enum tertutup, tool (pembagi tegangan, error bukan hasil kosong, simpan butuh persetujuan), pra-pemeriksaan di luar lingkup (alur tanya-jawab dan agen), tanpa chunk mirip tidak jatuh ke model, ulang sekali lalu gagal, agen berhenti di batas langkah | 18 |
| `tests/test_web.py` | Validator skema datar untuk web, kondisi harus kutipan, status penolakan tanpa nilai, alur web tanpa model, alur web valid dan gagal | 10 |

Semua uji memakai model tiruan, jadi **tidak membuktikan mutu jawaban model sungguhan**.

### Uji dengan model sungguhan dan evaluasi 15 kasus

[ISI: tanggal, model, hasil. Sampai bagian ini diisi, belum ada bukti di `docs/bukti/` dan belum ada `hasil/evaluasi-*.csv`.]

## Batasan dan ketidakpastian

**Belum diverifikasi**
- Pemanggilan model sungguhan, agen dengan model sungguhan, dan evaluasi 15 kasus belum dijalankan (belum ada bukti). Lihat `docs/PROGRES.md`.
- Tautan enam dokumen sudah dicatat di `data/DAFTAR-DOKUMEN.md`; tanggal unduh, DOI jurnal Sci. Rep. 2025, dan halaman jurnal itu masih `[ISI]`.
- `AMBANG_SKOR = 0.15` di `src/config.py` adalah titik awal pada skala TF-IDF, bukan hasil kalibrasi. Ukuran chunk (1500 karakter, tumpang tindih 150) dan `TOP_N = 4` juga titik awal.

**Batasan produk**
- Retrieval memakai TF-IDF (tanpa embedding), sehingga pertanyaan dengan istilah berbeda dari dokumen bisa tidak terambil.
- Tabel PDF dapat rusak saat ekstraksi (kolom menyatu); belum diperiksa pada dokumen nyata.
- Kompatibilitas butuh dua dokumen sekaligus dan menjadi bagian terlemah menurut rancangan.
- Pra-pemeriksaan di luar lingkup hanya mengenali pola kasar (220/110/230/240 V AC, "mains", "tegangan jaringan", "listrik PLN", "AC line"). Daftar lengkap celah: `docs/guardrails.md` bagian 2.
- Evaluasi memakai satu penilai dan 15 kasus, jadi persentasenya kasar.

## Sumber

No	Dokumen	Judul lengkap
1	ESP32	ESP32 Series Datasheet, versi 5.3 (Espressif Systems)
2	BME280	BME280 Combined humidity and pressure sensor, Data sheet rev. 1.24, Februari 2024, BST-BME280-DS001-24 (Bosch Sensortec)
3	ADS1115	ADS111x Ultra-Small, Low-Power, I2C-Compatible, 860SPS, 16-Bit ADCs with Internal Reference, Oscillator, and Programmable Comparator, SBAS444E, revisi Desember 2024 (Texas Instruments)
4	Jurnal ETASR	A. R. Bhavya & K. M. Sudharshan, "Optimizing Energy Efficiency in Battery-powered IoT Devices through Hardware Optimization and Voltage Scaling", Engineering, Technology & Applied Science Research, Vol. 15, No. 2, 2025, hlm. 21769-21773, DOI 10.48084/etasr.9640
5	Jurnal Sensors	R. Fereira, C. Ranaweera, K. Lee & J.-G. Schneider, "Energy Efficient Node Selection in Edge-Fog-Cloud Layered IoT Architecture", Sensors 2023, 23, 6039, DOI 10.3390/s23136039
6	Jurnal Sci. Rep.	A. H. Bagdadee, M. S. Rahman, I. A. Mamoon, D. A. Dewi, A. K. M. M. Islam & L. Zhang, "Empowering smart homes by IoT-driven hybrid renewable energy integration for enhanced efficiency", Scientific Reports (2025) 15:41491, DOI 10.1038/s41598-025-25328-2
