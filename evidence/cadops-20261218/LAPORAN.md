# CadOps Studio 0.3.0 · Audit 18 Desember 2026

**Tiga bug terbukti pada batas API Ruby.** Dua berisiko mengubah ukuran atau salinan yang salah. Kode dan instalasi CadOps tidak diubah. Belum ada pengujian di SketchUp Desktop.

Target aktif ada di [plugins/cadops](../../../sket-plugin-mcp/Plugin-MCP-Sket/plugins/cadops) pada commit `21bd03b`. Arsip 5 Desember dikeluarkan dari audit. Dibandingkan dengan instalasi SketchUp 2027, 8 dari 45 berkas sumber berbeda. [Kedua probe menghasilkan keluaran identik pada salinan instalasi](installed-comparison.log).

## Hasil dan cara memeriksa ulang

### F-001 · P1 · Thicken mengirim dimensi 100 kali lebih kecil

Thicken pada Face lepas di bawah 2,032 mm hanya memperbesar instance sementara. Koordinat definisi dan tebal tetap asli lalu diperkecil 100 kali. Ukuran dan lokasi yang dikirim saat membuat instance salah dengan pesan sukses.

24/48 salah. Contoh 100 × 100 × 1 mm menjadi 1 × 1 × 0,01 mm, x awal 50 menjadi 0,5 mm. 24 kontrol dari 2,032 mm sampai 18 mm benar, arah out, in dan center, API dan handler.

**Perbaikan yang disarankan** — Skalakan koordinat dan tebal bersama, lalu kembalikan sekali. Semua 48 kombinasi harus mempertahankan ukuran serta posisi, termasuk 2,031 dan 2,032 mm. Uji lagi batas toleransi native.

Mengukur input add_instance sebelum explode. Bentuk akhir dan batas toleransi native belum diuji.

Lokasi di `plugins/cadops/src/cadops_studio/engines/thicken_engine.rb:150-163, api.rb:370-383`. [Bukti](thicken-1.log) · [Probe Ruby](probe_thicken.rb)

### F-002 · P1 · Unique melewatkan komponen induk yang dipakai bersama

Dua kabinet memakai satu definisi dan satu panel anak. Pemeriksaan hanya menghitung instance panel langsung. Deform dengan reject dan unique tetap menulis ke definisi yang dipakai kabinet kedua. Perubahan panel dalam satu kabinet dapat mengubah kabinet lainnya.

Dua vektor bukan nol ditujukan ke definisi yang sama di kedua jalur nested, baik reject maupun unique. Pada dua komponen langsung, reject memblokir dan unique memisahkan definisi. shared memang harus mengizinkan keduanya.

**Perbaikan yang disarankan** — Periksa setiap induk sepanjang path. Tolak sebelum mutasi bila ada induk bersama sampai pemisahan dari luar ke dalam dan pemetaan ulang target tersedia. Uji reject tanpa tulis dan unique tanpa perubahan di kabinet kedua.

Probe mencatat penerima transform_by_vectors. Belum mengukur hasil di viewport atau lewat server MCP.

Lokasi di `plugins/cadops/src/cadops_studio/core/instance_resolver.rb:151-155, engines/deform_engine.rb:89-130`. [Bukti](shared-1.log) · [Probe Ruby](probe_shared.rb)

### F-003 · P2 · Nilai mode salah diterima seperti Shared

Handler Deform menerima component_mode salah ketik atau null. Karena tidak cocok dengan reject maupun unique, operasi berjalan seperti shared. Kedua salinan langsung bisa terpengaruh tanpa pilihan shared eksplisit.

Pada dua instance langsung, uniqe dan nil mendapat respons sukses dan dua vektor ke definisi bersama. Nilai reject yang valid memblokir. Opsi yang dihilangkan mendapat default reject. Uji tidak membuktikan panel biasa mengirim nilai salah.

**Perbaikan yang disarankan** — Validasi VALID_COMPONENT_MODES sebelum transaksi dan metadata. Semua nilai di luar daftar harus ditolak dan jumlah vektor nol. Pertahankan shared yang sah.

Terbukti pada handler Ruby. Validasi sebelum sampai ke handler di transport lain belum diuji.

Lokasi di `plugins/cadops/src/cadops_studio/ecosystem_bridge.rb:359-372, engines/deform_engine.rb:89-130`. [Bukti](shared-1.log) · [Probe Ruby](probe_shared.rb)

Rujukan perilaku SketchUp untuk [transformasi grup](https://ruby.sketchup.com/Sketchup/Group.html#transformation=-instance_method), [instansisasi definisi](https://ruby.sketchup.com/Sketchup/Entities.html#add_instance-instance_method) dan [penghitungan melalui hierarki](https://ruby.sketchup.com/Sketchup/ComponentDefinition.html#count_used_instances-instance_method).

## Ulangi secara lokal

Jalankan dari PowerShell di folder bukti ini. Kedua skrip memakai stub proyek di proses Ruby terpisah dan tidak terhubung ke SketchUp. Kode keluar 1 menandakan ketidaksesuaian. Setelah perbaikan, seluruh pemeriksaan harus menghasilkan 0 ketidaksesuaian.

```powershell
$bukti = (Get-Location).Path
Push-Location "$HOME\Projects\sket-plugin-mcp\Plugin-MCP-Sket\plugins\cadops"
try {
  ruby "$bukti\probe_thicken.rb"
  ruby "$bukti\probe_shared.rb"
} finally {
  Pop-Location
}
```

[Hasil 3 pengulangan](recheck.log) sama persis. Ada 24 ketidaksesuaian dimensi dan 6 ketidaksesuaian perilaku komponen per putaran. Jumlah kasus ini tidak menunjukkan frekuensi bug pada pemakaian sehari-hari.

## Verifikasi

| Pemeriksaan | Hasil |
|---|---|
| Skill | [21 tes lulus](skill.log), [97 berkas dan 84 entri cocok di kedua lokasi](installed-comparison.log). [Cadangan OpenCode](skill-install.log) |
| Delegasi | [Perencana hemat](plan.log) menolak fallback otomatis. Pengguna meminta Sonnet. Satu panggilan langsung via Antigravity, model aktual `claude-sonnet-5-5-medium`, peran Quality Review. Sonnet menganalisis F-001 secara statis. Koordinator melakukan semua reproduksi dan menemukan F-002 serta F-003. |
| Pengujian CadOps | 34 tes Ruby dengan 490 assertion, [5 Python](python.log), [4 Rust](rust.log), [panel Edge 5 tab](panel.log), [JS](js.log) dan [sintaks uji native](native-syntax.log). [Panel](panel/panel-light-364x678.png) · [Ribbon](panel/ribbon-guard-light-760x75.png) |
| Paket | [RBZ 47 berkas dan CRC](build.log), [47/47 identik di instalasi sementara](recheck.log) |
| Hub dan ekosistem | [16 tes commands](commands_test.log) dan [3 registry](registry_test.log) lulus. [Percobaan 1](dev-check.log) dan [percobaan 2](dev-check-retry.log) terhenti pada StressTest saat konfigurasi codec avc1 berubah selama ekspor video. Panel CadOps sudah lulus sebelum tahap tersebut. |
| Cakupan perubahan | [OCR](ocr-preview.json) dan [aturan](ocr-rule.json) untuk commit CadOps terakhir eb1fb36. Total 17 berkas yang masuk daftar, 17 ditinjau pada perubahan dan pengujian terkait, 0 dilewati, 100% dari daftar tersebut. Tidak menyatakan seluruh repo telah ditinjau. |
| Rekaman | [Audit JSON](audit-record.json) · [Validasi format](validation.log) |

Skenario tambahan yang belum terbukti adalah kemungkinan pergeseran saat Thicken dijalankan dalam konteks edit bertingkat. Uji native berikutnya perlu model kosong terpisah dengan dua kabinet identik dan satu bidang 100 mm. Ukur hasil sesudah explode, periksa salinan kedua dan pastikan satu Undo memulihkan keadaan. Tidak ada uji tulis pada model pengguna.

