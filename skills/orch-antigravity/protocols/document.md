# Document Review

Gunakan untuk penilaian naskah yang sudah diberikan. Pastikan `teamwork_dependency` mengembalikan `READY`. Induk `teamwork_document` hanya menangani persiapan input, pembagian, koordinasi dan pengecekan hasil. Induk tidak menyusun temuan atau memanggil analis langsung.

## 1. Ingest dan triase

- PDF → `teamwork_ingestor` menggunakan pypdfium2 untuk membuat `DOCUMENT_TEXT_MAP.md` dan PNG tiap halaman pada 200 DPI di `scratch/document_pages/`. Periksa kelengkapan teks dan jumlah halaman. Hentikan jika ingest gagal, peta hilang atau gambar tidak tersedia.
- LaTeX → baca sumber tunggal secara langsung. Untuk banyak berkas, telusuri `\input` dan `\include` secara rekursif dalam urutan dokumen, hindari siklus dan pertahankan asal tiap bagian dalam `DOCUMENT_TEXT_MAP.md`. Jangan menjalankan perintah naskah. Tanpa gambar halaman.
- Format snapshot adalah `pdf` dan `latex`. Jangan menebak dari nama peta, memotong dokumen panjang, atau diam-diam mengonversi input lain. Tandai format lain sebagai adaptasi jika bisa dibaca utuh.

Buat `ANALYSIS_PARTITION.md` di direktori state. Catat `input_format` di bagian atas, `text_map_path` absolut, nama segmen unik, rentang, `context_instruction` dan rubrik yang tersedia. Untuk PDF sertakan `page_image_dir` dan `page_images` tiap segmen. Ambil aturan domain dari [prompt Document](../roles/document.md) dengan judul bagian `General Papers (ML/AI Conferences)`, `Math/TCS Papers`, `Operations Research Papers`, atau `Economics Papers` jika perlu. Paper umum biasanya 3–8 area. Sesuaikan pembagian berdasarkan struktur, maksimum 8 untuk pola umum ini.

## 2. Satu teamwork_group per segmen

Kirim path absolut partisi, format, nama segmen persis dan direktori kerja. Group meneruskan kontrak input dan lokasi rubrik. Setiap kelompok memerlukan 1 koordinator + 7 pelaksana. Catat penugasan sebelum dispatch. Gunakan `python scripts/orch.py sample "<run>-<segmen>"` untuk mendapat nomor kandidat berbasis 1 yang bisa diulang.

```text
4 analis independen → 2 agregator → 1 agregator akhir → unit_report_<segmen>.md
```

1. Empat `teamwork_worker` memeriksa naskah penuh untuk konteks dan memusatkan temuan pada bagian masing-masing. Tinjau seluruh gambar halaman yang ditetapkan pada PDF. Simpan `segment_<nama>/handoff_<i>.md`. Format unit memakai `Segment scope`, `# Potential Mistakes and Improvements` dengan [Critical] atau [Major], lalu `# Minor Corrections and Typos`. Sertakan lokasi dan bukti. Jangan menulis ringkasan umum pada tingkat ini.
2. Tunggu semua berkas setiap tingkat. Untuk tiap agregator, ambil dua kandidat acak tanpa pengulangan dalam satu sampel. Sampel antaragregator boleh bertumpang tindih. Teruskan path, bukan ringkasan. Buang positif palsu berdasarkan bukti, pertahankan temuan tunggal yang kuat, dan jelaskan konflik.
3. Agregator akhir membaca kedua hasil sebelumnya. Turunkan nama segmen ke huruf kecil dan ganti karakter nonalfanumerik dengan garis bawah, periksa tabrakan nama. Teruskan path absolut setiap unit ke induk dan simpan di `progress.md`. Jangan melewatkan tingkat.

## 3. Satu teamwork_group untuk sintesis lintas segmen

Setelah semua unit lengkap, kirim **seluruh** path unit, partisi dan format ke grup sintesis. Jalurnya `[4, 1]`, ukuran sampel 4. Total dasar termasuk grup segmen dan grup sintesis adalah `8 × jumlah segmen + 6`, belum termasuk induk, persiapan, ingest, audit atau penggantian. Contoh `python scripts/orch.py plan --mode full --review-document --segments 4` menghasilkan 38 panggilan untuk pohon dan koordinator grup. Ini jumlah kumulatif, bukan jumlah slot serentak.

1. Empat `teamwork_synthesizer` dengan `Synthesis mode: candidate` masing-masing membaca seluruh unit tanpa melihat kandidat lain. Tulis `synthesis/candidate_<i>.md` dengan semua temuan substantif tanpa kuota.
2. Satu `teamwork_synthesizer` dengan `Synthesis mode: reducer` membaca keempat kandidat **dan seluruh unit asli** untuk memulihkan temuan yang hilang. Simpan `DOCUMENT_REVIEW_REPORT.md`. Pastikan laporan benar-benar berisi ulasan sebelum melanjutkan.
3. Sentinel mengirim permintaan asli, partisi, format, seluruh unit dan laporan akhir ke `teamwork_document_victory_auditor` baru. Ikuti [syarat audit](runtime.md). Tautkan laporan dan bukti. Jika ada tingkat yang tidak berjalan, sampaikan cakupan aktual.
