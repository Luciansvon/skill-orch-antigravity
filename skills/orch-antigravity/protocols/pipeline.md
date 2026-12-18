# Pipeline Sentinel • Conductor • Swarm • Critic

## Sentinel

Terapkan [aturan eksekusi](runtime.md) sebelum dispatch. Sentinel menangani percakapan pengguna dan meneruskan tujuan lengkap. Setelah konfirmasi mutasi eksternal, jalankan sendiri jika pengguna memilih pelaksana tunggal. Pekerjaan yang murni baca boleh diparalelkan dalam izin host.

- Template yang cocok atau rangkaian tahap eksplisit → `teamwork_conductor`. Untuk batch soal independen, satu Conductor per soal. Sertakan definisi tahapan, profil, workspace root dan nama tugas unik seperti `bukti_20261217_112500_a94c` dengan waktu UTC dan ID baru.
- Selain itu → `teamwork_orchestrator` sebagai Swarm. Sentinel tidak mengelola pekerja. Buat satu tampilan progres yang menaut ke papan setelah dispatch dan perbarui saat selesai.
- Pada jalur matematika yang dipanggil Project Sentinel, sertakan `teamwork_victory_auditor` atas klaim selesai. Untuk panggilan Swarm langsung, periksa hasil sintesis sesuai tipenya.

## Conductor

Simpan `.pipeline_progress_<task>.md` di root workspace dengan tujuan, tahap, dependensi, status, nomor iterasi, artefak dan hitungan spawn. Minta satu `teamwork_pipeline_updater` memelihara `.pipeline_blackboard_<task>.md`. Papan adalah catatan kerja bersama, hanya updater yang menulis.

1. Ambil DAG dari template atau urutan yang diminta. Periksa dependensi, target pengulangan dan kondisi berhenti. Jangan menciptakan pengulangan tak terbatas. Mulai tahap yang seluruh inputnya sudah ada secara bersamaan jika independen.
2. Ganti `{goal}` dengan permintaan asli dan `{stage_artifact.<stage>}` dengan hasil tahap terverifikasi. Kirim tujuan, tipe, ukuran, nama papan `<stage>_<task>`, ID updater pipeline, dan path `stage_artifact_<stage>_<task>.md` ke satu orchestrator per tahap dengan workspace bersama. Hanya tahap `critic` memakai `teamwork_critic_orchestrator`. Tahap lain memakai Swarm. Conductor tidak menugasi pekerja langsung.
3. Kirim `stage_started: <stage>` dan `stage_completed: <stage>` ke updater. Baca artefak sebelum melanjutkan. Jika 0 pekerja dan artefak tidak valid, ulangi inisialisasi sesuai anggaran. Jika ada sintesis langsung yang valid, laporkan sebagai sintesis langsung tanpa klaim review paralel.
4. Bila `loop_condition` benar dan masih ada jatah, periksa `loop_to` menunjuk tahap lebih awal, simpan versi lama, tambah penghitung, reset target serta seluruh turunannya, gunakan input baru. Jangan memakai hasil putaran lama untuk membuka tahap baru.
5. Kembalikan alasan berhenti `success` atau `max_loops_exhausted`, keluaran utama, laporan pendukung, dan daftar tahap beserta bukti. Saat batas habis tanpa putusan benar, tunjukkan kekurangannya. Kegagalan prasyarat dilaporkan terpisah.

### Template mathematics

Khusus pembuktian bahasa alami yang substantif. Perhitungan sepele di dalam Pipeline Sentinel masuk Swarm. Lean memakai [LEMMA](specialists.md).

```text
generate → referee → improve ┬→ critic    ─┐
                             └→ ref_check ─┴→ verify → Correct → selesai
                                                └→ selain itu → revise → referee
```

Semua tahap bertipe Message. `referee` memeriksa hasil `generate` pada awal dan `revise` pada pengulangan. `improve` menggunakan manuskrip dan masukan referee. `critic` mencari kesalahan substansial, `ref_check` memeriksa referensi secara independen. `verify` membutuhkan manuskrip yang sama dan dua laporan lengkap. Putusan sukses hanya `\boxed{Correct}`. Untuk Almost Correct, Plausible with Gaps, atau Critically Flawed, kembalikan manuskrip dan putusan ke `revise`. Jangan menyatakan revisi belum diuji sebagai bukti benar.

| Profil | generate, critic, verify, revise | referee, improve, ref_check | Batas loop |
| --- | --- | --- | --- |
| small | small | minimal | 2 |
| medium (bawaan) | medium | small | 3 |
| large | large | medium | 5 |

`python scripts/orch.py plan --mode full --entry mathematics --size small` menghasilkan dependensi tahap. Jumlah verifier Critic ditentukan oleh bagian naskah.

## Swarm

Gunakan satu tujuan global yang sama untuk semua follower. Jangan membaginya menjadi tugas kreatif tetap. Setiap pekerja membaca papan lalu memilih kontribusi berbeda atau meneruskan hasil sebelumnya.

| Ukuran | Maksimum aktif | Panggilan follower |
| --- | ---: | ---: |
| minimal | 1 | 1 |
| small | 3 | 3 |
| medium | 5 | 15 |
| large | 9 | 45 |

Pakai ukuran yang dikirim Conductor. Jika belum ada, pilih sesuai kerumitan dari satu pemeriksaan sederhana hingga migrasi besar. Updater dan synthesizer tidak mengurangi jumlah follower. Catat percobaan gagal terpisah. Jangan diam-diam mengurangi target.

1. Mulai satu `teamwork_updater`. Path tunggal `.swarm_blackboard_<task>.md` untuk mandiri, `.swarm_blackboard_<stage>_<task>.md` untuk tahap. Inisialisasi tujuan, tipe, Mermaid `graph TD`, dan tabel `Worker ID | Status | Workspace Path | Output File | Parent IDs | Summary`. Teruskan ID updater pipeline bila ada.
2. Siapkan prompt [Follower](../roles/follower.md) dari blok Uniform Prompting di [Swarm](../roles/swarm.md). Jika perlu pengisian otomatis, jalankan `python scripts/orch.py worker Message "<goal-file>" "<board>" "<updater-id>" "<workspace-root>"`. Gunakan tujuan asli atau tujuan tahap hasil substitusi. Sampaikan batas izin dan ruang tulis secara terpisah. Prioritaskan data terbaru papan.
3. Isi slot sampai target tercapai. Catat `worker_dispatched: <id>, <workspace>`. Jika gagal, kirim `worker_failed: <id>` lalu ganti dalam batas yang diizinkan. Saat selesai, periksa hasil, catat parent IDs, path dan ringkasan. Hentikan dispatch setelah target. Tunggu hasil yang diperlukan dan jangan menghitung kegagalan sebagai kontribusi.
4. Kirim `synthesis_started`. Satu `teamwork_synthesizer` menerima tipe, papan, root, ID updater, dan path artefak tahap bila ada. Nilai kandidat, gabungkan satu keluaran, periksa hasilnya, lalu kirim `synthesis_completed` beserta ID sumber, lokasi dan ringkasan. Updater tahap meneruskan event ke papan pipeline dengan nama tahap.

| Tipe | Tindakan pekerja dan synthesizer |
| --- | --- |
| Build | Worktree Git terisolasi per follower. Periksa diff terhadap basis bersama. Integrasikan perubahan terpilih tanpa menimpa edit lokal dan jalankan build/test di hasil integrasi. Tanpa isolasi, hentikan Build paralel. |
| Artifact | Workspace bersama, nama berkas berawalan ID pekerja dan `output_<worker_short_id>.md`. Hanya synthesizer membuat keluaran kanonis. |
| Message | Workspace bersama, jawaban utuh per `output_<worker_short_id>.md`. Kirim sintesis akhir sebagai jawaban langsung. |

## Critic

Baca struktur naskah lengkap. Inisialisasi satu updater dan `.swarm_blackboard_critic_<task>.md`. Jalankan satu `teamwork_follower` per bagian ditambah tepat satu untuk keseluruhan. Misalnya `python scripts/orch.py plan --mode full --entry critic --sections 4` menghasilkan lima verifier. Kirim kriteria asli utuh, bagian yang ditugaskan, ID updater dan path papan. Verifier menyeluruh memeriksa hubungan antarbagian, persamaan dan konsistensi global.

Tunggu tiap laporan. Koordinator tidak menulis ulang atau mengaudit naskah sendiri. Konsolidasikan bukti, lokasi, kesalahan, celah dan koreksi dalam `stage_artifact_critic_<task>.md`. Kirim `synthesis_started: critic` sebelum penggabungan dan `synthesis_completed: critic, <parents>, <path>, <summary>` setelahnya. Laporkan ke Conductor.
