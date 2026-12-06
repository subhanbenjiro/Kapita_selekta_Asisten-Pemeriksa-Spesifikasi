# PROGRES: Asisten Datasheet IoT (Kapita Selekta, K = 8)

Terakhir diperbarui: 7 Des 2026. Isi dokumen ini hanya yang sudah terukur atau tercatat; bagian yang belum ada hasilnya diberi `[ISI]` beserta penyebabnya.

## Identitas

- Nama: Silluet Subhan Benjiro
- NIM: 04231081
- Username GitHub: `[ISI]`
- Tanggal unduh PDF: `[ISI]`

## Ringkasan status

| Bagian | Status | Bukti |
|---|---|---|
| Aplikasi Python/Streamlit berjalan | Selesai | Streamlit jalan di `localhost:8501`, 7 Des 2026 |
| Uji otomatis | Selesai (versi lama) | 28 tes lulus, 6 Des 2026, Python 3.12, pytest 9.2.0 |
| Indeks dokumen | Selesai | 1008 chunk dari 6 PDF, tanpa galat |
| Uji pencarian tanpa model | Sebagian | Lihat bagian "Hasil uji pencarian" |
| Jawaban dari model sungguhan | Belum | Belum ada API key; rencana memakai model gratis lewat OpenRouter |
| Evaluasi 15 kasus dan uji serangan | Belum | Menunggu model sungguhan |
| Tangkapan layar di `docs/bukti/` | Sebagian | `[ISI]` jumlah dan nomor gambar |

## Dokumen sumber (6)

| No | Dokumen | Berkas di `data/pdf/` | Catatan |
|---|---|---|---|
| 1 | ESP32 Series Datasheet v5.3 | `esp32_datasheet_en.pdf` | Versi PDF cocok dengan catatan repo |
| 2 | BME280, BST-BME280-DS001-24 rev 1.24 (Feb 2024) | `bst-bme280-ds002.pdf` | Manifest masih menulis rev 1.23 (Jan 2022) |
| 3 | ADS1113/4/5, SBAS444E | `ads1115.pdf` | `ads1115 (1).pdf` identik (duplikat), tidak dipakai |
| 4 | Bhavya & Sudharshan, ETASR 2025 | `ETASR_9640.pdf` | Daya ESP32 |
| 5 | Fereira dkk., Sensors 2023 | `sensors_2023_schwamback.pdf` | Isi Fereira, nama berkas dan manifest masih "Schwamback" |
| 6 | Bagdadee dkk., Sci. Rep. 2025, 15:41491 | `scirep_2025_raheja.pdf` | Isi Bagdadee, nama berkas dan manifest masih "Raheja"; DOI 10.1038/s41598-025-25328-2 |

Penamaan jurnal di manifest sengaja dibiarkan. Akibatnya, kutipan di aplikasi untuk dokumen 5 dan 6 menyebut nama yang salah. Perbaikannya cukup mengganti dua baris manifest lalu menjalankan ingest ulang.

## Hasil uji pencarian (tanpa model)

Versi yang dijalankan: folder lama (28 tes), tanpa pembatasan pencarian per komponen. Versi terbaru (29 tes, 892 chunk pada 5 PDF) belum dipakai di laptop ini.

| No | Pertanyaan | Filter | Nilai acuan | Hasil |
|---|---|---|---|---|
| 1 | Tegangan catu absolut maksimum BME280 | BME280 | 4,25 V | Dua chunk teratas dari ESP32, bukan BME280. Penyebab belum dipastikan: filter atau ambang skor |
| 2 | Rentang tegangan catu ADS1115 | ADS1115 | 2,0 V sampai 5,5 V | `[ISI]` |
| 3 | Arus puncak Wi-Fi ESP32 pada 240 MHz dan 3 V | jurnal-etasr-2025 | 280 mA | `[ISI]` |
| 4 | Penghematan biaya energi sistem hybrid IoT | jurnal-scirep-2025 | 61% | `[ISI]` |

## Temuan

1. **Daftar isi ikut terindeks.** Chunk c0037 hanya berisi judul "5.1 Absolute Maximum Ratings 51" (entri daftar isi), tetapi skornya tertinggi (0,373) sehingga mengambil jatah hasil.
2. **Tabel terpotong.** Chunk c0168 memuat tabel ESP32 yang terpotong di bagian bawah. Ini sejalan dengan dugaan sebelumnya soal tabel terpotong saat ekstraksi.
3. **Ambang skor.** Pada ambang 0,61 hasil kosong; pada 0,15 ada hasil tetapi tidak menolak kasus di luar topik (STM32F103C8). Ambang yang baik kemungkinan di antara keduanya, belum diukur. Penolakan kemungkinan harus datang dari prompt dan validasi kode.
4. **Pertanyaan berbahasa Indonesia terhadap dokumen berbahasa Inggris** menurunkan skor. Kamus Indonesia ke Inggris di `src/rag.py` dibuat untuk ini.
5. **Ingest butuh dua paket tambahan.** Satu PDF terenkripsi AES sehingga butuh `cryptography`; `fonttools` menghilangkan peringatan font. Keduanya perlu masuk `requirements.txt`: `[ISI]` sudah ditambahkan atau belum.

## Yang belum selesai dan penyebabnya

- **Model sungguhan:** belum ada API key. Rencana: model gratis lewat OpenRouter. Kode proyek mungkin perlu disesuaikan dengan format API-nya.
- **Evaluasi 15 kasus, uji enam serangan, biaya:** menunggu model sungguhan.
- **Nilai acuan uji:** `kasus_uji.csv` berisi 15 kasus; semua nilai acuan sudah dicek ke teks PDF (7 Des 2026). Hasil pencarian di Streamlit untuk kasus 2 sampai 15 belum dicatat.
- **Nomor dokumen BME280:** sampul PDF menulis BST-BME280-DS001-24 (rev 1.24, Feb 2024), tetapi footer 59 halaman lain masih DS001-23 (rev 1.23). Di daftar dokumen cukup tulis DS001-24 dan catat ketidakkonsistenan ini.
- **Dokumen lain yang masih menyebut nama lama:** `docs/DAFTAR-DOKUMEN.md` dan `docs/rancangan-sistem.md` baris 70 sampai 71 (Schwamback, Raheja; nomor BME280 DS001-23). Sengaja dilewati dulu.
- **Dua jurnal tidak membahas sensor tanah** (Fereira: node edge-fog-cloud; Bagdadee: tenaga surya, angin, dan baterai). Perlu dikonfirmasi ke dosen apakah dapat diterima untuk syarat minimal 6 dokumen.
- **Data diri dan DOI/halaman Sci. Rep.:** diisi pemilik proyek.

## Batasan dan ketidakpastian

- Semua hasil pencarian di atas berasal dari satu laptop, satu kali percobaan, dan versi kode lama.
- Hasil tanpa model hanya menunjukkan apakah chunk yang relevan terambil, bukan mutu jawaban model.
- Nilai acuan uji sebagian berasal dari catatan percakapan dan belum diverifikasi ulang ke halaman PDF.
- Jumlah chunk berubah antar versi (991, 892, 1008) karena PDF dan kode berbeda; angka 1008 adalah yang berlaku untuk keenam PDF sekarang.
