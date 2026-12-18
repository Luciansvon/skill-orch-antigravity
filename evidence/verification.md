# Orch Antigravity 44.9.1 • verifikasi lokal

17–18 Desember 2026 · Windows · Codex CLI 0.178.0

[Skill](../skills/orch-antigravity/SKILL.md) · [Paket lokal](../dist/orch-antigravity.zip) · [Indeks dan SHA-256](source-index.json) · [Laporan awal yang dipertahankan](../antigravity-orchestrator-prompt-report.md)

## Cara pakai

[Daftar 70 prompt yang bisa dibuka langsung](../skills/orch-antigravity/protocols/roles.md) · [Aturan hemat](../skills/orch-antigravity/protocols/hemat.md)

```text
$orch-antigravity Rencanakan refactor ini dan tentukan pekerjaan yang bisa didelegasikan.
```

```text
Mode hemat (bawaan)
Koordinator aktif
├── Tugas kecil → langsung
├── Tugas terpisah → 1 pekerja gratis → koordinator memeriksa hasil
│   └── Jika butuh pemeriksaan independen → 1 penguji terpisah
└── Kuota habis → hentikan delegasi → laporkan kondisi dan lanjutkan bagian lokal

Mode full (permintaan eksplisit)
Project Sentinel
├── General → SWE Team → Gate 1 dan Gate 2 bila diperlukan
├── Paper → Document Review → kelompok per segmen → sintesis → auditor
├── Matematika → Pipeline Sentinel → Conductor atau Swarm
├── Permintaan khusus → Lean, Large Team, Optimization
└── Mode lama atas permintaan → SWE Light atau SWE Project

Pipeline Sentinel
├── Satu tahap → Swarm → papan kerja → follower → synthesizer
└── Banyak tahap → Conductor → Swarm atau Critic per tahap → hasil
```

## Koreksi bukti awal

Laporan lampiran dan salinan proyek memiliki SHA-256 yang sama, `80136e4364400ced01b9f56cd7c9497f5bb5d5a8678dc3a406dbb61a4aebfd96`. Ekstraksi sebelumnya mencari potongan teks. [Pemulih sumber](../tools/bundle.py) membaca alamat dan panjang string Go dari file PE yang cocok dengan SHA-256 di [bukti awal](../extracted/00-evidence.json). Alamat dipetakan ke posisi file melalui tabel bagian PE. Tidak ada eksekusi language server.

| Nama file peran | Offset byte | Panjang byte | Perbedaan dari potongan awal |
| --- | ---: | ---: | --- |
| project-sentinel | 80801991 | 41394 | Memuat keputusan jalur di atas Pipeline Sentinel |
| sentinel | 78979732 | 13961 | Isi #07 cocok |
| conductor | 79114446 | 16405 | Awalan #08 kurang 12 byte |
| swarm | 79231852 | 17444 | Awalan #09 kurang 977 byte |
| critic | 78424816 | 8208 | Awalan #10 kurang 488 byte dan tiga tanda hubung terakhir berasal dari teks berikutnya |
| swe-light | 81060777 | 45028 | Isi #11 cocok |
| document-group | 81685058 | 71798 | #12 memuat peran ini utuh |
| document | 81756856 | 75750 | #12 juga memuat awal peran ini. Sisa teks telah dipulihkan dari binary |
| swe-team | 78241300 | 6771 | Awalan #13 kurang 325 byte |

Folder skill memuat 70 teks peran, 11 template dasar, satu deskripsi pure, satu fragmen proteksi dan satu pembungkus. Alias pendek memudahkan pencarian. Angka itu hanya menghitung entri yang disertakan. Pembungkus berukuran 33 byte pada offset 75273482. Daftar model adalah konfigurasi yang tertanam. Bukti ini tidak menentukan kombinasi final yang dipakai di server.

## Bukti uji

1. [21 tes lokal](tests.log) memeriksa 84 sumber terhadap binary, pemisahan #12, integritas pembungkus, perubahan prompt tanpa mengemas ulang, pilihan model, batas panggilan dan rute penuh. Jalankan [tes](../tests/test_orch.py) dari root proyek dengan `python -B -m unittest discover -s tests -v`. Pembandingan PE memerlukan binary yang sama.
2. [Paket](package.json) berisi 97 berkas dan tidak memuat ZIP lain. Semua 84 berkas asli identik dengan isi arsip terdahulu. Pemulihan dari PE ke direktori sementara menghasilkan isi yang sama dan menolak menimpa prompt yang sudah diedit. Validator menerima sumber, paket yang dibuka dan instalasi aktif. [Registry Codex](discovery.json) mengembalikan satu hasil berstatus `scope=user` dan `enabled=true` dengan prompt mode hemat. Seluruh 97 hash pemasangan cocok.
3. [12 simulasi terpasang](plans.json) memeriksa mode hemat dan full. Bagian prompt yang dipilih untuk implementasi berukuran 1.312 byte, pemeriksaan terpisah 1.570 byte dan review kode 889 byte. Ukuran byte ini tidak mengukur token atau biaya aktual.
4. [Catatan uji T3](delegation.json) merekam satu permintaan penguji OpenCode. Provider mengembalikan `Free usage limit reached` sebelum tugas selesai. Tidak ada klaim hasil dari anak. Simulator lokal juga menghasilkan `dispatch=false` tanpa target pengganti ketika diberi sinyal kuota habis.

## Uji Sonnet pada 18 Desember 2026

T3 menyelesaikan [satu panggilan penguji melalui Antigravity](sonnet.json) dengan model aktual `claude-sonnet-5-5-medium` dalam 25,98 detik. Pilihan Sonnet berlaku untuk uji ini saja. Penguji menjalankan simulasi lokal tanpa memanggil subagen lanjutan. Biaya dan persentase kuota tidak terukur.

Koordinator mencocokkan delapan hasil simulasi di folder proyek dan instalasi aktif. Untuk typo, rencana memberi nol panggilan. Untuk refactor dengan pemeriksaan independen, urutannya implementer → tester → berhenti. Saat kuota gratis ditandai habis, tidak ada target pengganti.

Sonnet juga menemukan cara pemanggilan yang mudah tertukar. `--work` menyatakan tugas awal. Untuk memeriksa hasil implementasi, pertahankan `--work implement --independent` dan naikkan `--used` dari 0 ke 1. Mengubahnya menjadi `--work test --independent --used 1` meminta pemeriksaan atas pekerjaan pengujian, sehingga helper memilih reviewer. Kedua hasil sudah direproduksi.

## Katalog model dan reasoning • 18 Desember 2026

[Referensi Markdown](../skills/orch-antigravity/references/low-cost-subagents.md) dan [target JSON](../skills/orch-antigravity/references/low-cost-subagents.json) memuat 14 jalur gratis terbatas, 4 jalur kuota, 8 API berbayar dan 1 cadangan Sonnet. [Hasil pencocokan katalog](model-catalog.json) merekam 27 target unik serta 54 pilihan rutin dan audit, termasuk pengosongan parameter pada model tanpa variant. Opsi lokal berasal dari T3 dan metadata OpenCode. Semua ID OpenCode cocok dengan daftar model lokal dan mendukung tools menurut katalog. Pilihan reasoning tidak menyatakan performa yang telah diukur.

Tidak ada panggilan inferensi dalam pembaruan katalog. Tarif API ditautkan per model. Akses, sisa kuota, tarif akhir, dan keberhasilan menjalankan tiap rute tidak diuji. Target bawaan skill serta larangan perpindahan tanpa izin tetap berlaku.

## Batas pembuktian

Mode hemat adalah kebijakan skill untuk koordinator di T3, bukan batas tagihan dari penyedia. Perintah `plan` menghitung saran dan tidak memanggil model. Status kuota, izin, jumlah panggilan sebelumnya dan jenis tugas berasal dari sesi. Tidak ada penggantian model utama atau pemasangan menu Orchestrator (Neon). Kemampuan membaca file sumber tetap tersedia tanpa Python atau ZIP.

Ini pemasangan lokal untuk Codex. Aplikasi Antigravity, pengaturan provider, dan prompt sistem host tidak diubah. Tidak ada penangkapan trafik, verifikasi runtime server, peluncuran armada penuh, eksekusi Lean, atau benchmark optimasi. Ketika host tidak mendukung hierarki atau alat tertentu, panduan mewajibkan pelaporan adaptasi dan batas pengecekan.

Struktur mengikuti [format skill Codex](https://learn.chatgpt.com/docs/build-skills). [Kontrak identitas artefak DEV-INFRA](https://github.com/Luciansvon/B.I.M.A-DEV-INFRA/blob/main/docs/standards/ARTIFACT-IDENTITY.md) membutuhkan identitas commit dan kebijakan tepercaya. Workspace ini tidak memiliki Git. Bukti di sini berasal dari verifikasi lokal tanpa klaim hasil CI atau gate DEV-INFRA. Paket berisi teks dari instalasi lokal dan belum dipublikasikan.
