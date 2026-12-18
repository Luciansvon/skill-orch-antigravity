# Delegasi hemat di berbagai host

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

## Pilih pekerja sebelum mengirim tugas

1. Periksa alat delegasi native, daftar model aktif, opsi reasoning, izin data, biaya dan kuota lewat host. Tanpa subagen atau jika manfaatnya kecil, kerjakan langsung. Jangan membuka provider baru untuk mencari harga lebih murah.
2. Batasi kandidat pada model yang mampu menangani tugas. Untuk satu provider gunakan pilihan di sana saja. Untuk satu model pertahankan model itu dan sesuaikan reasoning jika tersedia. Jangan mewarisi model mahal tanpa izin. Jika ada beberapa provider yang diizinkan, utamakan gratis lalu perkiraan biaya total terendah termasuk konteks, reasoning dan pengulangan.
3. Gunakan `low` untuk pencarian fakta, `medium` untuk implementasi dan tes, `high` untuk audit atau bug hunt. Gunakan `xhigh` hanya untuk kasus kompleks yang buntu dan diizinkan. Jika perlu, naikkan reasoning pada model yang sama dalam batas panggilan. Jangan mengulang tugas gagal otomatis. Untuk model tanpa pengaturan reasoning, gunakan bawaan hanya jika memadai dan biaya diketahui. Jangan mengarang parameter atau menyamakan default dengan level tertentu.
4. Kirim melalui alat native sesuai kontrak sesi. Codex dapat memakai `model_reasoning_effort` pada konfigurasi agen. OpenCode dapat memakai varian model. Periksa opsi aktual sebelum menggunakannya. Jika model, izin atau biaya tidak jelas, kerjakan lokal dan jelaskan batasnya. Periksa hasil, diff, dan tes. Bedakan target yang direncanakan dari model dan reasoning yang benar-benar dijalankan.

Satu anak aktif pada satu waktu. Bawaan satu panggilan. Cadangkan satu lagi hanya jika perlu bukti independen, misalnya implementasi lintas modul yang memerlukan uji terpisah. Hitung juga kegagalan dan penggantian dalam anggaran yang sama, termasuk setelah pemulihan konteks. Jangan mengulang permintaan yang sama atau mendelegasikan ulang dari anak. Jika batas habis, koordinator menangani bagian yang diizinkan dan mencatat bukti yang belum ada.

## T3 opsional dan preset Bima

Di T3 cek `orchestrator_capabilities` sebelum `delegate_task` pertama sesuai aturan sesi. Periksa `canRunChildTask`, dukungan lintas provider dan opsi target. Untuk lintas provider kirim target eksplisit dan tugas mandiri dengan role yang sesuai. Ikuti `next` tanpa polling. Buat tugas baru untuk pemeriksaan independen tanpa transkrip pembuat.

Contoh [preset Bima](../references/bima.example.json) untuk simulasi setelah mengecek ketersediaan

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
- Khusus preset Bima, hanya setelah pengguna mengizinkan, alternatif pertama sesuai aturan proyek ialah `driverKind=antigravity`, `providerInstanceId=antigravity`, `model=gemini-4-hydrogen`, `options.thought_level=medium` (atau `high` untuk audit). Cek katalog. Gunakan Luna atau Astra hanya jika pengguna dan aturan proyek mengizinkannya. Tidak ada perpindahan otomatis.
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
- `--work implement` meminta medium. `--work review` meminta high. Tanpa informasi host, hasil `check_host` meminta koordinator mengecek kemampuan sebelum memilih target.
- `--capabilities host.json` membaca snapshot yang diberikan host atau pengguna. Urutkan kandidat yang memenuhi syarat dari biaya terendah. Contoh format ada di bagian "Satu provider tanpa T3" di README repo. Simulasi tidak menghubungi provider.
- `--work implement --independent --used 1` merencanakan penguji. Masukkan jumlah panggilan aktual karena helper tidak menyimpan penghitung. Gunakan `--effort high` untuk audit mendalam pada langkah yang sesuai.
- `--free-unavailable` menghentikan delegasi saat kuota habis. Mode full hanya untuk permintaan eksplisit dan memerlukan pemeriksaan biaya terpisah.
