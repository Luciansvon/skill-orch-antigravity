# Delegasi hemat di T3

Tujuannya menjaga pekerjaan rutin di model murah dan keputusan penting di percakapan utama. Nama Orchestrator (Neon) adalah contoh pola kerja. Skill tidak mengganti model percakapan atau menambah pilihan di menu model.

## Keputusan per tugas

| Kebutuhan | Panggilan | Peran yang dibaca anak |
| --- | ---: | --- |
| Tanya jawab, satu pengecekan sederhana, edit kecil 1–2 file | 0 | Koordinator langsung |
| Implementasi yang dapat dibatasi | 1 | [Implementer](../roles/implementer.md) bagian Code Modification |
| Pemetaan kode atau pengumpulan bukti | 1 | [Explorer](../roles/project-explorer.md) bagian Investigation |
| Pengujian | 1 | [Tester](../roles/test-writer.md) bagian Test Enhancement |
| Audit atau review | 1 | [Reviewer](../roles/reviewer.md) bagian Quality Review, atau [analis dokumen](../roles/document-worker.md) untuk naskah |

Pilih satu baris. Mulai dari pekerjaan yang paling banyak menghemat pembacaan atau pengerjaan ulang koordinator. Koordinator cukup membaca kontrak, diff relevan dan hasil tes. Tidak perlu membuat Sentinel, updater, reviewer dan synthesizer terpisah.

## Saat mengirim tugas

1. Periksa izin, kemampuan delegasi dan apakah target yang diminta tersedia. Di T3 gunakan `orchestrator_capabilities` sesuai aturan sesi sebelum `delegate_task` pertama. Periksa `canRunChildTask`, dukungan lintas provider dan opsi target. Jangan mengandalkan nama tampilan atau nama yang mirip. Jika T3 tidak tersedia, jangan menjalankan agen dengan tarif yang belum diketahui.
2. Gunakan `delegate_task` untuk pekerja lintas provider. Berikan `target` secara eksplisit. Gunakan `role` yang sesuai seperti `implementation`, `research`, `test` atau `review`. Kirim tugas yang mandiri karena anak tidak mewarisi percakapan. Untuk pemeriksaan independen, buat tugas baru dengan bukti dan kriteria asli tanpa transkrip pembuat.
3. Ikuti `next`. Jangan polling atau membuat timer. Saat selesai, periksa artefak nyata dan uji relevan. Jika tersedia, cocokkan model yang dieksekusi dengan target. Jika datanya tidak ada, sebutkan model sebagai target saja.
4. Satu anak aktif pada satu waktu. Bawaan satu panggilan. Cadangkan satu lagi hanya jika perlu bukti independen, misalnya implementasi lintas modul yang memerlukan uji terpisah. Hitung juga kegagalan dan penggantian dalam anggaran yang sama, termasuk setelah pemulihan konteks. Jangan mengulang permintaan yang sama atau mendelegasikan ulang dari anak. Jika batas habis, koordinator menangani bagian yang diizinkan dan mencatat bukti yang belum ada.

Target rutin untuk operasi di T3

```json
{
  "driverKind": "opencode",
  "providerInstanceId": "opencode",
  "model": "opencode/hy4-flash-free",
  "options": {"variant": "t3:default"}
}
```

Pakai `variant: high` untuk audit atau bug hunt. Suffix `free` menunjukkan target pilihan pengguna. Ketersediaan, kuota dan tagihan aktual mengikuti provider. Jangan menganggap biaya seluruh sesi nol.

## Batas biaya

Gunakan [referensi model dan reasoning](../references/low-cost-subagents.md) bila pengguna meminta alternatif. [Data target JSON](../references/low-cost-subagents.json) mencantumkan opsi rutin dan audit per jalur. Pertahankan izin serta batas panggilan yang sudah berlaku.

- Jika target gratis kehabisan kuota, hilang, atau menolak tugas, hentikan delegasi. Laporkan sebabnya. Untuk sisa tugas ini tandai `--free-unavailable` tanpa mengulang permintaan yang gagal. Jangan diam-diam mewariskan model utama atau mencoba provider lain. Kerjakan bagian lokal yang masih diizinkan.
- Hanya setelah pengguna mengizinkan, alternatif pertama sesuai aturan proyek ialah `driverKind=antigravity`, `providerInstanceId=antigravity`, `model=gemini-4-hydrogen`, `options.thought_level=medium` (atau `high` untuk audit). Cek katalog. Gunakan Luna atau Astra hanya jika pengguna dan aturan proyek mengizinkannya. Tidak ada perpindahan otomatis.
- Jika pengguna meminta subagen tertentu, gunakan target persis yang tersedia dan diizinkan. Kebutuhan verifikasi wajib tetap berlaku. Jangan menutup pemeriksaan independen yang belum dilakukan atau mengklaim penyelesaian semua gate dari sampel tunggal.

## Paket ringkas untuk anak

```text
Baca [path absolut roles/<nama>.md], hanya bagian [bagian] untuk tanggung jawabmu.
Tujuan dan bukti penerimaan: [tujuan terukur dan pemeriksaan]
Ruang kerja: [lokasi, file milikmu, batas baca/tulis, file yang harus dipertahankan]
Input minimum: [path dan versi, temuan yang bisa direproduksi]
Jangan buat subagen. Pertahankan pekerjaan orang lain. Kembalikan hasil, bukti dan hambatan.
```

Berikan hanya path yang benar-benar dapat dibaca anak. `prompt_file` relatif terhadap folder skill. `section` menunjukkan bagian yang relevan. Jika anak terisolasi, ambil potongan operasional saja, misalnya `python scripts/orch.py source implementer --section "Code Modification"`. Jangan kirim rahasia, seluruh riwayat, atau semua prompt. Gunakan workspace dan [aturan izin](runtime.md) yang berlaku. Tindakan keluar seperti unggah ditangani sekali oleh pemilik yang berwenang.

## Simulasi opsional

Jalankan dari direktori skill. Gunakan `python scripts/orch.py plan` dengan opsi berikut.

- `--work small` memberi 0 panggilan.
- `--work implement` memberi target rutin. Untuk audit gunakan `--work review`.
- `--work implement --independent --used 1` memberi pemeriksa baru setelah panggilan implementasi. Masukkan jumlah panggilan aktual dari catatan run. Helper tidak menyimpan penghitung.
- `--free-unavailable` menahan dispatch. Jika perlu alur penuh yang diminta pengguna, gunakan `--mode full` dan periksa biaya sebelum dispatch.
