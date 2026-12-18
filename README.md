# Orch Antigravity

Skill orkestrasi ala **Antigravity Teamwork 44.9.1**. Skill ini membantu agen utama memutuskan kapan sebuah tugas dikerjakan sendiri dan kapan dibagi ke sub-agen, dengan biaya sekecil mungkin.

Bahan analisisnya diambil dari `language_server.exe` milik Antigravity 44.9.1 yang terpasang di komputer pemilik repo. Hasil analisis lengkap ada di [antigravity-orchestrator-prompt-report.md](antigravity-orchestrator-prompt-report.md).

## Dua mode kerja

| Mode | Kapan dipakai | Cara kerja |
|---|---|---|
| **Hemat** (bawaan) | Hampir semua tugas | Tugas kecil dikerjakan langsung. Tugas yang bisa dipisah diberikan ke satu pekerja paling hemat yang memenuhi kebutuhan tugas dan izin pengguna. Koordinator memeriksa hasilnya. Pemeriksa independen dipakai maksimal 1 kali. Kalau kuota habis, delegasi berhenti dan kondisinya dilaporkan. |
| **Full** | Hanya jika diminta eksplisit | Memakai hierarki asli: Project Sentinel, SWE Team, Document Review, Pipeline, Swarm, dan seterusnya. |

Skill ini tidak pindah ke provider berbayar secara otomatis.

## Satu provider tanpa T3

Gunakan skill langsung di host yang mendukungnya. Koordinator memeriksa model dan alat subagen yang tersedia. Jika hanya ada satu model, koordinator bisa memakai model yang sama dengan reasoning sesuai tugas. Jika delegasi tidak tersedia, biaya tidak jelas, atau tugas cukup kecil, koordinator bekerja sendiri.

| Tugas | Reasoning yang diminta |
|---|---|
| Pencarian dan pemetaan kode | `low` |
| Implementasi dan tes | `medium` |
| Audit dan pencarian bug | `high` |
| Masalah kompleks yang buntu | `xhigh` jika diizinkan dan tersedia |

Contoh permintaan untuk satu provider

```text
$orch-antigravity Pakai provider aktif saja. Petakan alur login dengan low,
lalu periksa temuan penting. Jangan memakai saldo tambahan.
```

### Simulasi opsional

Skrip Python hanya menghitung rencana. Tanpa snapshot, hasil `check_host` meminta pengecekan di host. Untuk simulasi, simpan contoh berikut sebagai `host.json` di direktori kerja. Ganti ID dan opsi sesuai host. Jangan masukkan token.

```json
{
  "delegation": true,
  "models": [
    {
      "provider": "local",
      "model": "example-small",
      "available": true,
      "cost": "approved",
      "option": "model_reasoning_effort",
      "levels": {"low": "low", "medium": "medium", "high": "high"}
    }
  ]
}
```

Masukkan hanya model yang diizinkan dan mampu menjalankan tugas, termurah dahulu. `free` diprioritaskan. `approved` berarti pengguna sudah menyetujui biaya untuk tugas ini. Jangan menandainya berdasarkan nama model. Jika kuota gratis habis, gunakan `--free-unavailable` untuk menghentikan delegasi.

Kunci `levels` adalah kebutuhan tugas. Nilainya adalah opsi aktual dari host. Gunakan `null` hanya jika bawaan model sudah memadai tanpa mengirim opsi. Hilangkan level yang tidak didukung. Jika tidak ada kandidat yang cocok, hasilnya `dispatch: false`.

```powershell
python skills/orch-antigravity/scripts/orch.py plan --work review --capabilities host.json
```

Untuk T3, lihat [preset Bima](skills/orch-antigravity/references/bima.example.json) dan [aturan biaya](skills/orch-antigravity/protocols/hemat.md). Preset ini hanya contoh. Periksa kembali kuota dan pilihan model sebelum delegasi.

## Isi repo

| Folder / berkas | Fungsi |
|---|---|
| [skills/orch-antigravity](skills/orch-antigravity/SKILL.md) | Skill utamanya: `SKILL.md`, 70 peran (`roles/`), protokol (`protocols/`), template, referensi, dan skrip `orch.py`. |
| [tools/bundle.py](tools/bundle.py) | Ekstraksi sumber dari binary versi 44.9.1. |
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
