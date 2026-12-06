# Keselarasan kode dengan rancangan-sistem.md

Acuan: `docs/rancangan-sistem.md` (revisi terbaru; masih memuat bagian `[ISI]`). Kolom kanan menunjukkan di mana bagian itu sekarang ada di kode.

| Rancangan | Di kode |
|---|---|
| Bagian 3: pra-pemeriksaan aturan kaku (kosong, di luar lingkup → tanpa model) | `pra_periksa` dan `POLA_DILUAR_LINGKUP` di `src/pipeline.py`; dipakai juga oleh `src/web_core.py` |
| Bagian 3 dan 6: RAG, skor di bawah ambang → `TIDAK_ADA_DI_SUMBER` | `Retriever.cari` di `src/rag.py`; ambang `AMBANG_SKOR` di `src/config.py`; penolakan di `pipeline.jawab` dan `web_core.jawab_web` |
| Bagian 3 dan 4: validasi kode, ulang sekali, lalu gagal | `RETRY_VALIDASI = 1` di `src/config.py`; loop di `pipeline.jawab` dan `web_core.jawab_web`; kegagalan dicatat ke `gagal.jsonl` |
| Bagian 4: medan `status`, `komponen`, `parameter`, `jenis_nilai`, `nilai`, `satuan`, `kondisi`, `bukti`, `rujukan` | `STATUS`, `JENIS_NILAI`, `SATUAN`, `KUNCI_HASIL` di `src/schema.py`; versi datar untuk web di `src/web_skema.py` (`KUNCI`, `JSON_SCHEMA`) |
| Bagian 4: bukti harus muncul harfiah di chunk rujukan, nilai harus ada di bukti, rujukan hanya dari chunk terambil | `src/schema.py` (`validasi`, `norm`, `angka_ada_di_teks`); diuji di `tests/test_lokal.py` dan `tests/test_web.py` |
| Bagian 4: `terukur` memisahkan hasil ukur jurnal dari spesifikasi produsen | `JENIS_NILAI` di `src/schema.py`; aturan 4 di `prompts/sistem-v1.md` |
| Bagian 4: temperature 0 | `TEMPERATURE = 0` di `src/config.py`, dipakai `src/llm.py` |
| Bagian 5: tool `cari_datasheet`, `cek_batas`, `simpan_ringkasan_desain` (+ dua tool hitung opsional) | `src/tools.py`; skema tool untuk model di `SKEMA_TOOL` di `src/agent.py` |
| Bagian 3 dan 5: pra-pemeriksaan sebelum agen | `agent.jalankan_agen` memanggil `pipeline.pra_periksa` di awal; diuji `test_agen_pra_periksa_tanpa_panggil_model` |
| Bagian 5: batas langkah agen | `MAKS_LANGKAH_AGEN = 6` di `src/config.py`, dipakai `src/agent.py` |
| Bagian 5: tool gagal → error, hasil kosong juga error | `src/tools.py` (diuji `test_tool_error_bukan_hasil_kosong`) |
| Bagian 5: `simpan_ringkasan_desain` hanya menulis ke `keluaran/draf/`, tidak menimpa, persetujuan manusia | `tools.simpan_ringkasan_desain`, `setuju_lewat_terminal`, dialog di `app.py` |
| Bagian 6: chunking per struktur datasheet, tabel dijaga utuh | `HEADING` dan pemisahan di `src/ingest.py`; `CHUNK_MAKS = 1500`, `CHUNK_OVERLAP = 150`, `TOP_N = 4` di `src/config.py` |
| Bagian 6: metadata chunk (komponen, halaman, bagian) | `src/ingest.py`, diindeks bersama teks di `src/rag.py` |
| Bagian 6: daftar enam dokumen | `data/manifest.json`, `data/DAFTAR-DOKUMEN.md` (tiga datasheet masih `[ISI]`) |

## Yang sengaja tidak diubah, tetapi berbeda dari rancangan

1. **Ambang.** Rancangan menyebut 0,75 hanya sebagai titik awal; kode memakai `AMBANG_SKOR = 0.15` karena retrieval TF-IDF memakai skala berbeda dari embedding. Nilai akhir belum dikalibrasi (`[ISI]` di rancangan bagian 4 dan 6).
2. **Dua bentuk keluaran.** Alur CLI (`src/pipeline.py`, `src/schema.py`) memakai objek `{"status", "pesan", "hasil": [...]}`. Alur web (`src/web_core.py`, `src/web_skema.py`) memakai daftar objek datar, satu per nilai, dan `rujukan` berupa teks ("c0007 hal. 12"). Rancangan bagian 4 menggambarkan satu bentuk; sebutkan dua bentuk ini di laporan akhir.
3. **Status `GAGAL_VALIDASI`.** Dipakai kode setelah validasi gagal dan batas langkah tercapai, tetapi tidak ada di daftar empat status pada rancangan bagian 4.
4. **Penolakan di jalur agent.** Dulu `jalankan_agen` tidak memanggil `pra_periksa`; kini dipasang, sehingga selaras dengan rancangan bagian 3. Pola penyaringnya tetap kasar (`docs/guardrails.md` bagian 2).
5. **Mode keluaran ringkas** tidak wajib untuk K ganjil dan tidak diimplementasikan.
6. **Rancangan bagian 7 (bukti)** masih kosong sampai ada uji nyata.

## Keputusan yang perlu kamu tegaskan

Rancangan diam tentang hal-hal ini, jadi diputuskan sementara. Ubah kalau tidak cocok.

1. **Bentuk penolakan di jalur agen.** `jalankan_agen` mengembalikan teks JSON `{"status", "pesan", "hasil": []}` dari `pra_periksa` dan chunk terambil kosong. Pilihan lain adalah melempar galat, tetapi `src/main.py` mencetak hasil agen apa adanya, jadi bentuk JSON paling konsisten dengan alur tanya-jawab.
2. **Status `GAGAL_VALIDASI`.** Dibiarkan sebagai status kelima di kode. Rancangan bagian 4 tidak diubah karena berisi dokumen UTS. Di laporan akhir, tulis bahwa status ini ditambahkan setelah rancangan Minggu 8.
3. **Dua bentuk keluaran (CLI objek bersarang, web daftar datar).** Dibiarkan. Menyatukannya berarti mengubah `src/web_skema.py` dan uji web, dan itu keputusan desain milikmu.
4. **Pola penyaring tegangan jaringan.** Tidak diperluas. Menambah pola (mis. "stop kontak rumah") berisiko menolak pertanyaan sah; putuskan setelah serangan nomor 2 di `docs/guardrails.md` dijalankan.

## Bukan bagian dari perubahan ini

- Ambang `AMBANG_SKOR = 0.15` belum dikalibrasi; tunggu indeks dari enam dokumen nyata.
- Tiga datasheet di `data/manifest.json` masih `[ISI]`, jadi `python -m src.main ingest` belum bisa dijalankan.
- Semua angka hasil uji, biaya, dan tangkapan layar tetap `[ISI]` sampai kamu menjalankannya dengan model sungguhan.

