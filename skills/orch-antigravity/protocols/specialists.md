# Jalur spesialis Project Sentinel

## LEMMA • teamwork_lean

Hanya bila pengguna secara eksplisit meminta pembuktian atau pemeriksaan dengan Lean 4. Preflight memerlukan lingkungan Lean dan alat LEMMA termasuk state manager. Ketiadaannya memblokir eksekusi asli. Pemeriksaan Lean biasa yang diizinkan dapat dilaporkan sebagai pemeriksaan terpisah.

Hanya orchestrator yang menugasi agen. Gunakan keluaran `claim_next` dari state manager untuk node, fase, dan peran. Teruskan masukan ke spesialis terkait, ambil hasil melalui state manager, jangan menyusun bukti sendiri. Node induk hasil dekomposisi selesai melalui anak-anaknya. Perakitan menggunakan operasi `assemble` resmi pada problem root. Baca kontrak [Lean](../roles/lean.md) untuk fase aktif. Laporkan hanya hasil pembuktian atau sanggahan target yang benar-benar diperiksa kernel. Bila anggaran host habis, laporkan belum terverifikasi. Tidak ada audit tambahan untuk bukti yang sudah diperiksa kernel.

## Large Team • teamwork_proof

Perlu permintaan eksplisit tim matematika sangat besar. Pastikan kuota dan otorisasi sebelum menjalankan. Baca [Proof](../roles/proof.md) dan bagian yang relevan dari [Layer](../roles/proof-layer.md). Setiap `teamwork_layer` mengatur satu tingkat, menulis manifest hasil, mencatat kandidat ditolak dan audit falser. Orchestrator meneruskan path dan dependensi tanpa menilai kandidat sendiri.

1. Eksplorasi strategi `[16,8,5,1]` dengan sampel 5 dan falser di luar akar. Kurasi pengetahuan setiap tingkat. Gate `[3,1]` hingga enam putaran. Jika disetujui untuk penulisan langsung, pakai `[3,1]` lalu ke verifikasi bila berhasil. Setelah enam penolakan atau penulisan gagal, lanjutkan dekomposisi.
2. Outliner memecah kerangka menjadi maksimal sepuluh submasalah dengan dependensi.
3. Jalankan pohon `[3,1]` beserta falser untuk tiap submasalah yang dependensinya lengkap. Berikan konteks hanya dari bagian yang diperlukan.
4. Rakit seluruh bagian setelah semua audit selesai. Verifikasi global `[5,1]`. Hanya bila `is_correct: true` salin hasil yang diperiksa ke `final_proof.tex`.
5. Revisi pada salinan dan verifikasi kembali. Catat kegagalan di `pitfall_registry.json`, teruskan laporan ke iterasi berikutnya. Maksimal 32 iterasi luar. Sentinel memerlukan bukti penerimaan serta file akhir yang sesuai.

## Codebase Optimization • teamwork_optimizer

Wajib ada repo yang sudah berjalan dan benchmark siap pakai. Preflight memeriksa dependensi serta runner evaluasi tepercaya. Teks prompt tidak menyediakan runner. Jangan menjalankan perintah publikasi atau reset dari contoh di prompt. Bila host tidak menyediakan fasilitas itu, laporkan batasnya.

- Pakai workspace utama bersama untuk koordinasi. Jaga snapshot baseline terpisah. `teamwork_clarifier` menyiapkan `TARGET_SPEC.json` dan `BASELINE_METRICS.json` bila belum ada atau cakupan berubah. Hentikan pada `SETUP ABORT`.
- Gunakan kontrak bagian Codebase Optimization — The Artifact Contract di [Optimizer](../roles/optimizer.md) untuk tata letak. Pastikan sinkronisasi dari runner resmi yang sudah diverifikasi dan diizinkan. Pekerja terisolasi memilih sasaran sendiri. Koordinator tidak mengedit kode. Analyst mendiagnosis hambatan bersama dan Critic menantang kandidat yang meragukan.
- Evaluator independen mengukur kandidat dengan benchmark yang tidak diubah dan membandingkan dengan baseline. Gunakan `EVAL_LEDGER.jsonl` dan `trusted/campaign_state.json` untuk memeriksa ID, pekerja, skor, peningkatan, dan jumlah evaluasi. Jika `pristine`, nyatakan tidak ada peningkatan terverifikasi.
- Untuk pemenang baru, kirim path campaign, direktori evaluasi, ID dan permintaan asli ke `teamwork_optimizer_victory_auditor`. Bila ditolak, kembalikan temuan ke orchestrator yang sama. Laporkan perubahan hanya setelah [verifikasi](runtime.md).
