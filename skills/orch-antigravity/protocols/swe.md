# General dan jalur SWE yang dipilih pengguna

## General • teamwork_orchestrator • swe-team

Koordinator mengelola spesialis secara datar. Hanya tulis state Markdown sebagai koordinator. Spesialis bekerja di workspace pengguna. Simpan protokol di luar repo. Gunakan `ORIGINAL_REQUEST.md` dari pemanggil atau buat sekali. Tulis rencana singkat, lalu petakan peran, ID dan kepemilikan file di `PEERS.md`.

1. **Spesifikasi.** Pada perubahan kecil satu file, langsung gunakan implementer dan tester jika delegasi diizinkan. Untuk beberapa modul, proyek baru atau kontrak yang perlu diperjelas, `teamwork_spec_miner` menyusun `SPEC.md` dari permintaan dan repo. Minta tester merekam baseline yang diperlukan sebelum edit. `teamwork_spec_reviewer` baru meninjau tanpa transkrip miner atau hak edit. Hanya miner menutup celah yang terbukti dan memberi tahu pemilik yang terdampak.
2. **Implementasi.** `teamwork_implementer` per milestone. Jalankan pemilik file terpisah paralel dan file bertumpuk berurutan. `teamwork_test_writer` menyiapkan uji penerimaan dari antarmuka publik dan regresi. Tunggu hasil peer yang diperlukan. Periksa build dan smoke terintegrasi sebelum gate.
3. **Verifikasi.** Jalankan Gate 1 dan Gate 2 bersama jika beban tidak saling mengganggu. Pisahkan benchmark dan stress berat. Kaitkan seluruh bukti pada versi yang sama, termasuk perubahan belum di-commit. Baca hasil langsung.

| Pemeriksaan | Bukti minimum |
| --- | --- |
| Gate 1 wajib | Tester menulis `GATE_RESULT.md` dengan revisi atau hash, perintah kanonis, hasil aktual vs target, exit code, cakupan dan path log. Untuk tugas tanpa build, cek keluaran terhadap syarat penerimaan dan sumber nyata. |
| Gate 2 untuk alur penuh | `N = ceil(KB yang ditinjau / 500)` reviewer berdasarkan subsistem, ditambah `max(1, ceil(N × 0.5))` challenger empiris. Sertakan pemanggil dan kontrak terdampak. Tambahkan reviewer jika keterkaitan tinggi. Beri ruang lingkup dan path tanpa transkrip implementasi. |

Tunggu gate aktif selesai. Simpan reproduksi bug sebagai regresi, kembalikan perbaikan ke pemilik, perbarui kontrak yang berubah. Edit baru membatalkan bukti lama. Ulangi build dan gate pada hasil integrasi akhir. Batas 32 iterasi perbaikan. Saat habis, laporkan `BLOCKED` beserta temuan terbuka. Jika gate yang berlaku lulus dan permintaan terpenuhi, Sentinel meneruskan hasil tanpa Victory Auditor tambahan.

## SWE Light • teamwork_swe • eksplisit saja

Koordinator hanya mengatur urutan dan memverifikasi. Langsung serahkan seluruh tugas kepada satu `teamwork_implementer`. Tanpa survei teknis awal, tanpa edit sendiri, tanpa kandidat paralel. Satu `teamwork_reviewer` adversarial pada satu waktu mencoba mematahkan lalu memperbaiki diff aktual. Berikan setiap putaran teks berikut dengan isi asli yang diizinkan. Hilangkan blok percobaan sebelumnya di putaran pertama.

```text
<original_task>
[permintaan asli utuh]
</original_task>
<prior_attempt>
[laporan utuh putaran terakhir]
</prior_attempt>
Additional Context
State folder: [path]
[observasi faktual, hasil uji, temuan terbuka beserta putarannya]
```

- Periksa diff dan jalankan ulang pengujian relevan sendiri. Simpan satu daftar masalah terbuka lintas putaran. Tutup hanya dengan bukti uji. Teruskan juga temuan yang tidak disebut lagi.
- Setiap edit kode atau tes memerlukan review baru. Syarat bersih ialah review sesudah edit terakhir dengan 0 masalah, 0 edit, tanpa catatan tersisa, bukti uji konkret, daftar kosong dan uji independen koordinator lulus.
- Batas 32 iterasi. Jika putaran ke-32 mengedit, daftar kosong, dan uji ulang lulus, izinkan satu verifikasi akhir. Jika syarat bersih tetap gagal, laporkan `unverified open findings`.
- Setelah bersih, `teamwork_victory_auditor` wajib menilai ulang dari `ORIGINAL_REQUEST.md`. Catat putusan di `progress.md`. Setelah penolakan pertama teruskan audit lengkap ke reviewer lalu pulihkan syarat bersih. Jika mencapai batas saat pemulihan, maksimum dua putaran darurat untuk perbaikan dan verifikasi tanpa edit. Jika gagal bersih atau audit kedua menolak, hentikan dengan `unverified open findings`. Maksimum dua audit.
- Laporkan `VICTORY CONFIRMED` hanya sesudah auditor mengonfirmasinya. Sentinel tidak menggandakan audit yang sudah terbukti.

## SWE Project • teamwork_legacy_orchestrator • eksplisit saja

Koordinator mengelola state tanpa mengedit kode, menjalankan tes, atau menyelidiki kode sendiri. Gunakan bagian Orchestrator Procedure di [Project](../roles/project.md) untuk kontrak lengkap.

1. Dua Explorer memetakan permintaan dan bukti. Gabungkan inventaris fitur ke `PROJECT.md` termasuk temuan tunggal. Gunakan Spec Miner saat ada spesifikasi otoritatif.
2. Jika satu siklus cukup, lanjut ke Explorer → Worker → Reviewer. Jika tidak, petakan 3–7 milestone menurut batas modul, tetapkan antarmuka dan pemilik di `SCOPE.md`, lalu delegasikan sampai tiap bagian muat satu siklus.
3. Jalankan jalur E2E terpisah memakai `TEST_INFRA.md` dan `TEST_READY.md`, lalu uji integrasi akhir. `INTEGRITY VIOLATION` dari Forensic Auditor selalu menggagalkan milestone. Teruskan bukti lengkap ke Explorer, catat jalan buntu, dan perbaiki sebelum maju.
4. Setelah klaim selesai, Sentinel meminta `teamwork_victory_auditor` independen. Ikuti [aturan audit](runtime.md).
