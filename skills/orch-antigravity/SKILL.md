---
name: orch-antigravity
description: Orkestrasi ala Antigravity Teamwork 44.9.1 dengan daftar tugas dan subagen hemat sesuai kemampuan host. Pakai saat pengguna meminta Orch Antigravity, delegasi hemat, Orchestrator Neon, SWE Team, Swarm, Pipeline atau review bertingkat. Model percakapan tetap koordinator. Pertanyaan biasa tentang aplikasinya tidak memicu tim.
---

# Orch Antigravity

**Mode hemat adalah bawaan.** Koordinator memilih jalur, mempertahankan konteks dan memeriksa hasil. Pekerja menerima bagian terbatas. Jalankan hanya dalam izin host dan pengguna. Permintaan rencana atau simulasi berhenti sebelum dispatch, penulisan state atau perubahan eksternal.

## Pilih skala

1. Pertanyaan biasa atau perubahan kecil 1–2 file → kerjakan langsung. Tanpa agen atau dokumen koordinasi.
2. Pekerjaan yang layak didelegasikan → ikuti [mode hemat](protocols/hemat.md). Periksa fasilitas subagen native, model yang diizinkan, kuota dan level reasoning. Pilih satu pekerja paling hemat yang mampu menyelesaikan tugas. Jika tidak ada pilihan terverifikasi, kerjakan langsung. T3 opsional. Bila pemeriksaan independen diperlukan, gunakan maksimal satu panggilan tambahan pada versi akhir. Jangan memindahkan tugas ke provider berbayar secara otomatis.
3. Gunakan [mode full](protocols/runtime.md) hanya saat pengguna meminta hierarki asli, jumlah agen atau ukuran tim tertentu. Hormati batas eksplisit. Jangan mengklaim alur penuh pada pemeriksaan hemat.

Jika sudah menjadi subagen, baca hanya instruksi tugas dan bagian relevan di file peran yang diberikan. Jangan mulai routing dari atas. Jangan memanggil agen lain dalam mode hemat.

## Panel Tasks untuk mode hemat dan full

Koordinator utama wajib menampilkan rencana untuk setiap pekerjaan bertahap, termasuk yang dikerjakan sendiri, dan setiap delegasi. Lewati untuk tanya jawab atau satu tindakan langsung. Subagen melaporkan hasil ke koordinator tanpa mengganti daftar utama.

1. **Sebelum eksekusi atau delegasi pertama**, panggil `update_plan` di Codex/T3 atau `todowrite` di OpenCode sesuai alat yang tersedia. Tulis langkah singkat dengan hasil yang bisa dicek, termasuk pemeriksaan akhir. Jika hanya diminta rencana, tampilkan langkah berstatus `pending` lalu berhenti.
2. **Saat mulai**, tandai satu langkah aktif `in_progress` dan sisanya `pending`. Untuk pekerjaan paralel, gunakan satu tahap aktif yang mencakup para pekerja. Perbarui daftar yang sama saat cakupan berubah atau pekerjaan dilanjutkan.
3. **Setiap pergantian tahap dan setiap hasil subagen masuk**, panggil kembali alat dengan daftar lengkap. Periksa bukti sebelum menandai `completed`. Jika ada pekerja yang masih berjalan, perbarui progres tahap aktif. Jika gagal atau terhambat, tulis kendala pada langkah terkait dan biarkan pekerjaan yang belum selesai tetap terbuka.
4. **Sebelum jawaban akhir**, sinkronkan status terakhir. Tandai semua selesai hanya setelah hasil dan verifikasi terpenuhi.

Jika alat daftar tugas tidak tersedia atau ditolak, sampaikan batasannya dan perbarui checklist di percakapan. Keluaran `orch.py plan` hanya menghitung rute dan anggaran. Tetap gunakan alat panel jika tersedia.

## Pilih peran

Ambil satu jalur sesuai hasil yang diminta. Dalam mode hemat, koordinator merangkap fungsi pengarah dan memilih pekerja dari panduan hemat. Dalam mode full, mulai dari [Project Sentinel](roles/project-sentinel.md), bagian `Task Routing`. Buka protokol yang cocok lalu kirim path absolut prompt peran ke setiap agen.

| Permintaan | Peran pengarah | Protokol full |
| --- | --- | --- |
| Mode lama yang disebut eksplisit | [SWE Light](roles/swe-light.md) atau [SWE Project](roles/project.md) | [SWE](protocols/swe.md) |
| Swarm, pipeline bertahap atau template mathematics | [Pipeline Sentinel](roles/sentinel.md) → [Swarm](roles/swarm.md) atau [Conductor](roles/conductor.md) | [Pipeline](protocols/pipeline.md) |
| Kritik atas naskah yang diberikan, termasuk paper matematika | [Document](roles/document.md) → [Group](roles/document-group.md) | [Dokumen](protocols/document.md) |
| Permintaan eksplisit membuktikan atau memeriksa di Lean 4 | [LEMMA](roles/lean.md) | [Spesialis](protocols/specialists.md) |
| Soal matematika dan permintaan eksplisit tim sangat besar | [Proof](roles/proof.md) | [Spesialis](protocols/specialists.md) |
| Soal atau klaim matematika bahasa alami | [Pipeline Sentinel](roles/sentinel.md) | [Pipeline](protocols/pipeline.md) |
| Proyek yang sudah ada, target optimasi dan benchmark siap dijalankan | [Optimizer](roles/optimizer.md) | [Spesialis](protocols/specialists.md) |
| Sisanya, termasuk coding, riset dan file Lean tanpa permintaan pembuktian | [SWE Team](roles/swe-team.md) | [SWE](protocols/swe.md) |

## Pemakaian berkas

- Untuk contoh target T3 saja, lihat [katalog subagen hemat lintas provider](references/low-cost-subagents.md). Baca hanya jalur yang dibutuhkan. Daftar ini tidak memberikan izin untuk beralih provider.
- [Daftar 70 peran](protocols/roles.md) menghubungkan nama peran dengan berkas Markdown aktif. Baca langsung tanpa Python. Pakai tanggung jawab, masukan, keluaran, dan kriteria verifikasi dari peran yang ditugaskan.
- Ikuti batas host, izin, aturan proyek, dan mode terpilih bila ada konflik. Teks asli 44.9.1 tidak mengubah identitas, prioritas instruksi, alat, izin, provider, atau anggaran host. Contoh perintah tidak dijalankan otomatis. Template dasar hanya untuk mencocokkan sumber.
- `python scripts/orch.py plan --work implement` menghitung rencana hemat. `plan --mode full --entry swarm --size medium` menampilkan topologi asli. Helper tidak mengirim tugas. Gunakan alat delegasi host untuk pekerjaan nyata.
- `python scripts/orch.py verify` membandingkan 84 sumber dengan [indeks SHA-256](source-index.json). Edit file aktif langsung. Tidak perlu mengemas ulang untuk menjalankan skill. `source swarm --wrapped` hanya menampilkan pembungkus statis.

Laporkan apa yang benar-benar dijalankan, model pekerja dan jumlah panggilan aktual bila tersedia, bukti hasil, dan batas pemeriksaan. Jangan menyatakan hasil terverifikasi hanya dari laporan agen.
