# Rancangan Agent: Asisten Datasheet IoT

Draf awal untuk Minggu 10 sampai 11. Tanda **[ISI]** berarti bagian yang hanya bisa kamu lengkapi dari hasil uji dengan model sungguhan atau dari keputusanmu sendiri. Jawaban di bagian 1 adalah usulan yang disusun dari kode, bukan jawaban final: baca, ubah kalau tidak sesuai, dan pastikan kamu bisa mempertahankannya.

## 1. Empat pertanyaan sebelum menjadikannya agent

1. **Apakah urutan langkahnya tidak bisa ditentukan di awal?** Sebagian. Untuk satu pertanyaan spesifikasi, alurnya tetap (retrieval, model, validasi) dan sudah dikerjakan `src/pipeline.py` tanpa agent. Agent dipakai untuk tugas majemuk, mis. kompatibilitas dua komponen: jumlah pencarian (satu per komponen) dan perlu tidaknya `cek_batas` atau perhitungan bergantung pada pertanyaan. Bagian agentic-nya sempit.
2. **Berapa biaya terburuk kalau agent berputar sampai batas langkah?** Satu tugas maksimal 6 panggilan model (`MAKS_LANGKAH_AGEN = 6`), tiap jawaban dibatasi 1000 token (`MAX_TOKENS`). Batas atas keluaran: 6 × 1.000 = 6.000 token per tugas. Token masuk bertambah tiap langkah karena riwayat dan hasil tool ikut dikirim (hasil tool belum dipotong); angkanya belum diukur: **[ISI dari `catatan-pemakaian.csv`]**.
3. **Kalau agent mengambil langkah yang salah, apa akibatnya dan bisakah dibatalkan?** Empat tool (`cari_datasheet`, `cek_batas`, `hitung_pembagi_tegangan`, `hitung_anggaran_arus`) tidak punya efek keluar, jadi langkah salah hanya membuang satu langkah. Satu-satunya efek keluar adalah menulis berkas oleh `simpan_ringkasan_desain`, dan itu butuh persetujuan manusia dan tidak menimpa berkas lama.
4. **Bagaimana menguji sesuatu yang langkahnya berbeda tiap kali?** Alur dan batasnya diuji tanpa model (`tests/test_lokal.py`: simpan butuh persetujuan, tool galat bukan hasil kosong). Perilaku model sungguhan diuji dengan menjalankan tugas yang sama tiga kali dan mencatat perbedaan urutan langkahnya: **[ISI hasilnya]**.

## 2. Pola orkestrasi

Satu agent dengan loop berbatas (`jalankan_agen` di `src/agent.py`). Bukan multi-agent: tidak ada bukti bahwa satu agent dengan tool yang baik tidak cukup, dan multi-agent menambah biaya dan menyulitkan pelacakan masalah.

## 3. Tool dan batas aksesnya

Jumlah minimum untuk K = 81 adalah 3 tool. Ada lima di sini: empat yang dipanggil bebas, satu yang dikunci.

| Tool | Fungsi | Batas akses (dipasang di kode, `src/tools.py`) |
|---|---|---|
| `cari_datasheet` | Mencari chunk yang mirip dengan kueri | Hanya membaca indeks. Kueri kosong → error. Hanya chunk dengan skor ≥ `AMBANG_SKOR`. Tidak ada hasil → error, bukan "aman". |
| `cek_batas` | Membandingkan nilai dengan batas (`abs_max`, `max`, `min`) | Komputasi murni. Nilai non-angka atau jenis lain → error. Batas harus dari hasil `cari_datasheet` (aturan di deskripsi tool, belum dipaksa kode). |
| `hitung_pembagi_tegangan` | Vout = Vin · R2 / (R1 + R2) | Komputasi murni. R negatif atau R1 + R2 = 0 → error. |
| `hitung_anggaran_arus` | Menjumlahkan arus | Komputasi murni. Daftar kosong atau ada nilai bukan angka → error, bukan hasil sebagian. |
| `simpan_ringkasan_desain` | Menyimpan ringkasan ke berkas | Tulis, **wajib persetujuan manusia**. Hanya menulis ke `keluaran/draf/<nama>.md`, nama `[\w-]{1,60}`, tidak menimpa berkas yang ada, isi tidak boleh kosong. Hanya dipakai bila pengguna meminta (aturan di deskripsi tool). |

## 4. State tugas (di luar percakapan)

Belum ada. Riwayat percakapan hanya hidup di variabel `pesan` selama satu pemanggilan `jalankan_agen`, dan chunk terambil dikumpulkan di `terambil` untuk validasi akhir. Kegagalan dicatat di `gagal.jsonl` (hanya alur tanya-jawab) dan pemakaian token di `catatan-pemakaian.csv`. Menyimpan state tugas per id belum dikerjakan: **[ISI keputusan: perlu atau tidak]**.

## 5. Batas langkah dan kegagalan

- **Batas langkah:** 6 panggilan model. Kalau tercapai, agent berhenti dan mengembalikan `{"status": "GAGAL_VALIDASI", "pesan": "Batas 6 langkah tercapai; berhenti."}`. Tidak ada tindakan yang dijalankan setelahnya.
- **Tool gagal:** hasil `{"error": ...}` dikirim ke model dengan `is_error: true`; model memutuskan langkah berikutnya. Tidak ada percobaan ulang otomatis.
- **Model gagal (galat API):** belum ditangani; pengecualian naik ke pemanggil. **[ISI keputusan]**
- **Format jawaban akhir salah:** `src/main.py` mencetak hasil `schema.validasi`; tidak ada perbaikan otomatis pada jalur agent.

## 6. Human-in-the-loop

Titik persetujuan: `simpan_ringkasan_desain`. Menulis berkas ke disk tidak bisa dibatalkan otomatis. Alurnya:

1. Model memanggil `simpan_ringkasan_desain(nama, isi)`.
2. Fungsi `setuju(nama, isi)` dipanggil sebelum menulis. Di CLI, terminal menampilkan nama dan isi lengkap lalu menunggu `y`. Di aplikasi Streamlit, dialog "Konfirmasi Simpan" menampilkan jalur berkas dan isi, dengan tombol "Setujui & Simpan" dan "Batal".
3. Bila tidak disetujui, hasilnya `{"error": "ditolak oleh manusia, tidak disimpan"}` dan tidak ada berkas ditulis.
4. Bila berkas sudah ada, penyimpanan ditolak dengan error.

## 7. Bagian yang sengaja tidak agentic

- **Pemeriksaan batas dan perhitungan** dilakukan tool (kode), bukan model.
- **Validasi skema dan bukti harfiah** dilakukan kode (`src/schema.py`). Klaim model bahwa jawabannya berdasar dokumen tidak dipercaya.
- **Keputusan menolak** (tegangan jaringan, tanpa dasar) dilakukan kode pada alur tanya-jawab dan web. Jalur agent kini memanggil `pra_periksa` yang sama di awal `jalankan_agen`, sebelum model dipanggil. Pola penyaringnya masih kasar (celah di `docs/guardrails.md` bagian 2).
- **Keputusan menyimpan** ada di manusia.

## 8. Yang harus kamu kumpulkan dari uji nyata

- Tiga trace lengkap: satu tugas berhasil, satu gagal, satu mencapai batas langkah. **[ISI: salin keluaran dan langkah dari terminal]**
- Tantangan wajib Minggu 11: satu tugas yang gagal, diperbaiki hanya dengan mengubah deskripsi tool atau prompt, tanpa menambah tool. Sertakan hasil sebelum dan sesudah. **[ISI]**
