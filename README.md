# Orch Antigravity

Skill orkestrasi ala **Antigravity Teamwork 44.9.1**. Skill ini membantu agen utama memutuskan kapan sebuah tugas dikerjakan sendiri dan kapan dibagi ke sub-agen, dengan biaya sekecil mungkin.

Bahan analisisnya diambil dari `language_server.exe` milik Antigravity 44.9.1 yang terpasang di komputer pemilik repo. Hasil analisis lengkap ada di [antigravity-orchestrator-prompt-report.md](antigravity-orchestrator-prompt-report.md).

## Dua mode kerja

| Mode | Kapan dipakai | Cara kerja |
|---|---|---|
| **Hemat** (bawaan) | Hampir semua tugas | Tugas kecil dikerjakan langsung. Tugas yang bisa dipisah diberikan ke 1 pekerja gratis (`opencode/hy4-flash-free`). Koordinator memeriksa hasilnya. Pemeriksa independen dipakai maksimal 1 kali. Kalau kuota habis, delegasi berhenti dan kondisinya dilaporkan. |
| **Full** | Hanya jika diminta eksplisit | Memakai hierarki asli: Project Sentinel, SWE Team, Document Review, Pipeline, Swarm, dan seterusnya. |

Skill ini tidak pindah ke provider berbayar secara otomatis.

## Isi repo

| Folder / berkas | Fungsi |
|---|---|
| [skills/orch-antigravity](skills/orch-antigravity/SKILL.md) | Skill utamanya: `SKILL.md`, 70 peran (`roles/`), protokol (`protocols/`), template, referensi, dan skrip `orch.py`. |
| [tools/bundle.py](tools/bundle.py) | Pembuat paket zip skill. |
| [tests/test_orch.py](tests/test_orch.py) | Pengujian skrip skill. |
| [dist/orch-antigravity.zip](dist/orch-antigravity.zip) | Paket siap pasang. |
| [extracted](extracted) | Template prompt yang diekstrak dari Antigravity, sebagai bukti sumber. |
| [evidence](evidence) | Log pengujian, hasil verifikasi, dan indeks SHA-256 sumber. Ringkasannya ada di [verification.md](evidence/verification.md). |

## Cara pasang

1. Ekstrak [dist/orch-antigravity.zip](dist/orch-antigravity.zip), atau salin folder `skills/orch-antigravity`.
2. Taruh di folder skill agen Anda, misalnya folder `skills` milik Codex atau Antigravity.

## Cara pakai

Tulis permintaan seperti ini di agen:

```text
$orch-antigravity Rencanakan refactor ini dan tentukan pekerjaan yang bisa didelegasikan.
```

Kalau Anda hanya meminta rencana atau simulasi, skill berhenti sebelum mengirim tugas ke agen lain, menulis state, atau mengubah hal di luar.

## Menjalankan pengujian

```powershell
python tests/test_orch.py
```

Butuh Python 3.

## Catatan

- Verifikasi lokal dilakukan 17-18 Desember 2026 di Windows dengan Codex CLI 0.178.0.
- Isi folder `extracted` berasal dari perangkat lunak pihak ketiga dan dipakai sebagai bukti riset. Periksa hak pakainya sebelum menyebarkan lebih jauh.
