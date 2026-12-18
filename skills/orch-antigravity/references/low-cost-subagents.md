# Subagen hemat lintas provider

**18 Desember 2026 · 26 pilihan hemat dan satu cadangan berbayar.** Pilih satu jalur sesuai izin dan kuota. Untuk tugas kecil, langsung kerjakan tanpa delegasi. [Aturan hemat](../protocols/hemat.md) tetap berlaku. [Katalog JSON](low-cost-subagents.json) berisi target rutin, opsi audit, dan sumber per model.

## Pilih cepat

| Kondisi | Saran | Reasoning |
| --- | --- | --- |
| Implementasi biasa sesuai pengaturan Bima | OpenCode HY4 Flash Free | `t3:default` |
| Pengguna meminta alternatif gratis untuk patch | DeepSeek V4.1 Flash Free | `low` |
| Kuota OpenCode habis, pengguna memilih OpenRouter gratis | GLM 5.3 Free lewat OpenRouter | `low` |
| Akses Codex masih ada dan sudah diizinkan | GPT-6 Luna lewat Codex | `low` rutin, `medium` untuk pengecekan |
| Perlu keluarga Claude dengan tarif API rendah dan ada izin | Haiku 5.5 lewat OpenRouter | `low` rutin, `medium` untuk pengecekan |

Jangan otomatis berpindah model saat kuota habis. Sampaikan batasnya sebelum memakai langganan atau saldo. Nama model di katalog tidak membuktikan kuota tersisa. Jangan kirim rahasia ke model mana pun. Pilih data publik atau sintetis untuk layanan uji coba.

## Mengisi target T3

| Jalur | `driverKind` dan `providerInstanceId` | Kunci di `target.options` |
| --- | --- | --- |
| OpenCode, termasuk OpenRouter dan Alibaba Token Plan | `opencode` | `variant` |
| Antigravity | `antigravity` | `thought_level` |
| Codex | `codex` | `reasoningEffort` |

Salin ID **model** persis dari tabel. Kolom rutin dan audit berisi rekomendasi. Performa tiap model belum dibandingkan langsung. `—` berarti tidak ada pilihan reasoning di katalog lokal. Kirim `options: {}` untuk baris itu. `none` adalah pilihan eksplisit, sedangkan `t3:default` mengikuti setelan provider. Gunakan kolom audit hanya untuk pemeriksaan yang membutuhkan penalaran lebih dalam. Batas opsi yang tampil di T3 selalu didahulukan.

Contoh target setelah pengguna memilih GLM gratis

```json
{
  "driverKind": "opencode",
  "providerInstanceId": "opencode",
  "model": "openrouter/z-ai/glm-5.3:free",
  "options": {"variant": "low"}
}
```

## Gratis dengan batas penggunaan

### OpenCode

[OpenCode mencantumkan masa gratis dan ketentuan data tiap model](https://opencode.ai/docs/console/models/#free-models). Jangan berasumsi mengganti model akan memulihkan kuota provider. Lihat juga [cara memilih variant](https://opencode.ai/docs/models/).

| Model | Rutin | Audit | Opsi tersedia | Kegunaan atau batas |
| --- | --- | --- | --- | --- |
| [`opencode/hy4-flash-free`](https://opencode.ai/docs/console/models/#free-models) | `t3:default` | `high` | t3:default, none, high | Implementasi rutin. Target bawaan proyek. |
| [`opencode/deepseek-v4.1-flash-free`](https://opencode.ai/docs/console/models/#free-models) | `low` | `high` | t3:default, low, high, max | Patch kecil, tes, periksa diff. |
| [`opencode/subq-savant-1.4-free`](https://opencode.ai/docs/console/models/#free-models) | `low` | `high` | low, high, max | Cari hubungan antarfile. Beta, kuota harian sendiri. |
| [`opencode/muse-ember-1.1-free`](https://opencode.ai/docs/console/models/#free-models) | `low` | `medium` | minimal, low, medium, high, xhigh, max | Klasifikasi dan ringkasan. Tergantung wilayah. |
| [`opencode/tidepool-alpha-free`](https://opencode.ai/docs/console/models/#free-models) | `low` | `medium` | minimal, low, medium, high, xhigh, max | Eksperimen pada input publik. |

### OpenCode tanpa pemilih reasoning

| Model | Rutin | Audit | Opsi tersedia | Kegunaan atau batas |
| --- | --- | --- | --- | --- |
| [`opencode/mimo-v2.6-flash-free`](https://opencode.ai/docs/console/models/#free-models) | — | — | — | Ringkas hasil tes publik. |
| [`opencode/flint-v1.1-free`](https://opencode.ai/docs/console/models/#free-models) | — | — | — | Ekstraksi terstruktur. |
| [`opencode/big-pickle`](https://opencode.ai/docs/console/models/#free-models) | — | — | — | Prototipe kecil. |
| [`opencode/iceman-free`](https://opencode.ai/docs/console/models/#free-models) | — | — | — | Pilah laporan sintetis. |
| [`opencode/nemotron-3.5-lightning-free`](https://opencode.ai/docs/console/models/#free-models) | — | — | — | Pilah input publik. |

### OpenCode untuk gambar

| Model | Rutin | Audit | Opsi tersedia | Kegunaan atau batas |
| --- | --- | --- | --- | --- |
| [`opencode/nemotron-3.5-super-vl-free`](https://opencode.ai/docs/console/models/#free-models) | `low` | `medium` | none, minimal, low, medium, high, xhigh | Tinjau screenshot publik. |

### OpenRouter melalui OpenCode

Gunakan akhiran `:free`. Model tanpa akhiran itu dapat ditagih terpisah. [Batas OpenRouter](https://openrouter.ai/docs/api_reference/limits) mengikuti akun dan kunci API.

| Model | Rutin | Audit | Opsi tersedia | Kegunaan atau batas |
| --- | --- | --- | --- | --- |
| [`openrouter/z-ai/glm-5.3:free`](https://openrouter.ai/z-ai/glm-5.3:free) | `low` | `high` | low, high, max | Audit kode. Pilih `low` secara eksplisit untuk tugas rutin. |
| [`openrouter/google/gemma-4-31b-it:free`](https://openrouter.ai/google/gemma-4-31b-it:free) | `none` | `thinking` | none, thinking | Telaah spesifikasi dan gambar. |
| [`openrouter/google/gemma-4-26b-a4b-it:free`](https://openrouter.ai/google/gemma-4-26b-a4b-it:free) | `none` | `thinking` | none, thinking | Ekstraksi dan pengecekan UI. |

## Kuota paket atau langganan

Hydrogen memakai Antigravity, Luna memakai Codex, dan kedua ID berawalan `alibaba-token-plan/` memakai OpenCode.

| Model | Rutin | Audit | Opsi tersedia | Kegunaan atau batas |
| --- | --- | --- | --- | --- |
| [`gemini-4-hydrogen`](https://antigravity.google/docs/plans/) | `medium` | `high` | low, medium, high, xhigh | Implementasi dan audit sesuai aturan proyek. |
| [`gpt-6-luna`](https://help.openai.com/en/articles/12642688-chatgpt-rate-card-for-plus-pro-and-business) | `low` | `medium` | low, medium, high, xhigh, max | Pemetaan repo dan tes. Gunakan Standard. |
| [`alibaba-token-plan/qwen3.8-flash`](https://www.alibabacloud.com/help/en/model-studio/token-plan-faq) | `low` | `medium` | none, low, medium, xhigh | Ekstraksi dan perubahan terlokalisasi. |
| [`alibaba-token-plan/deepseek-v4.1-flash`](https://www.alibabacloud.com/help/en/model-studio/token-plan-faq) | `low` | `high` | none, low, high, max | Implementasi disertai tes. |

- [Codex Standard](https://help.openai.com/en/articles/12642688-chatgpt-rate-card-for-plus-pro-and-business) mencantumkan GPT-6 Luna seharga 2,5 kredit input dan 12,5 kredit output per sejuta token saat tagihan kredit berlaku. Harga OpenRouter di bawah memakai dolar.
- [Antigravity](https://antigravity.google/docs/plans/) mengatur akses Gemini berdasarkan paket. Setel `thought_level` secara eksplisit. T3 lokal menampilkan bawaan `high` untuk Hydrogen. Aturan proyek memilih `medium` untuk tugas rutin.
- [Alibaba Token Plan](https://www.alibabacloud.com/help/en/model-studio/token-plan-faq) memakai kuota paket. Angka nol untuk harga lokal tidak menjadikan model ini gratis.

## API berbayar melalui OpenRouter

Harga publik dalam dolar AS per sejuta token input dan output. Tautan pada ID membuka halaman tarif. Harga aktual dapat berubah sesuai endpoint, cache dan penggunaan reasoning. Pastikan saldo dan izin sebelum mengirim permintaan.

### Tugas ringan

| Model | Rutin | Audit | Opsi tersedia | USD masuk / keluar |
| --- | --- | --- | --- | --- |
| [`openrouter/openai/gpt-oss-20b`](https://openrouter.ai/openai/gpt-oss-20b) | `low` | `medium` | low, medium, high | 0.017 / 0.085 |
| [`openrouter/qwen/qwen4-35b-a3b`](https://openrouter.ai/qwen/qwen4-35b-a3b) | `low` | `high` | none, low, high, xhigh | 0.02 / 0.15 |
| [`openrouter/amazon/nova-micro-v1`](https://openrouter.ai/amazon/nova-micro-v1) | — | — | — | 0.035 / 0.14 |
| [`openrouter/minimax/minimax-m3.1-flash`](https://openrouter.ai/minimax/minimax-m3.1-flash) | `low` | `medium` | low, medium, high, xhigh, max | 0.075 / 0.30 |

### Implementasi dan pemeriksaan

| Model | Rutin | Audit | Opsi tersedia | USD masuk / keluar |
| --- | --- | --- | --- | --- |
| [`openrouter/deepseek/deepseek-v4.1-flash`](https://openrouter.ai/deepseek/deepseek-v4.1-flash) | `low` | `high` | none, low, high, max | 0.05 / 0.48 |
| [`openrouter/google/gemini-2.5-flash-lite`](https://openrouter.ai/google/gemini-2.5-flash-lite) | `none` | `thinking` | none, thinking | 0.10 / 0.40 |
| [`openrouter/anthropic/claude-haiku-5.5`](https://openrouter.ai/anthropic/claude-haiku-5.5) | `low` | `medium` | none, low, medium, high, xhigh, max | 0.10 / 0.50 |
| [`openrouter/openai/gpt-6-luna`](https://openrouter.ai/openai/gpt-6-luna) | `low` | `medium` | none, low, medium, high, xhigh, max | 0.10 / 0.50 |

Untuk GPT-OSS 20B, katalog OpenCode lokal menampilkan USD 0.03 / 0.13. Tabel memakai harga publik di [OpenRouter](https://openrouter.ai/openai/gpt-oss-20b). Cek ulang endpoint sebelum menghitung anggaran.

## Cadangan berbayar atas permintaan

Sonnet memakai Antigravity dan dipisahkan dari rekomendasi hemat. Biaya aktual lewat Antigravity belum terukur. Izin uji satu kali tidak berlaku untuk tugas lain.

| Model | Rutin | Audit | Opsi tersedia | Kegunaan atau batas |
| --- | --- | --- | --- | --- |
| [`claude-sonnet-5-5`](https://antigravity.google/docs/models/) | `low` | `medium` | low, medium, high | Opsi berbayar atas permintaan. Uji T3 medium berhasil. |

## Pemeriksaan sebelum dipakai

1. Konfirmasi ID dan opsi di katalog host sesuai aturan sesi. Untuk jalur OpenCode, `opencode models` memeriksa ID dan `opencode api model.list --param types=chat` menyediakan `variants`. Jangan menyalin konfigurasi provider atau header autentikasi ke laporan.
2. Periksa model menyediakan alat yang dibutuhkan, kuota tersedia dan provider diizinkan. Jika opsi tidak tersedia, jangan menebak atau mengirim nilai dari provider lain. Paket gratis dan akun berlangganan tetap dapat memiliki batas.
3. Gunakan `target` pada JSON untuk tugas rutin. Untuk audit, ganti hanya `target.options` dengan `review_options` dari entri yang sama. Hasil `plan` tetap mengikuti kebijakan bawaan. Katalog ini tidak mengaktifkan perpindahan model atau membuat panggilan API.
