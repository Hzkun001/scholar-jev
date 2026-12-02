# scholar-jev

[English](README.md) · **Bahasa Indonesia**

**Sistem Riset Akademik Hibrida System-1 (`Jev`) + System-2 (`Professor Research Mind`), Validator Deterministik Anti-Halusinasi, dan Installer Satu Perintah Lintas Agen.**

`scholar-jev` mengubah agen AI Anda (**Antigravity**, **OMP**, **Claude Code**, **Codex**, dan **Hermes Agent**) menjadi rekan riset sekelas profesor yang terstruktur, kritis, dan anti-halusinasi dalam satu perintah—dibangun murni dengan **Python 3.10+ standard library** tanpa paket `pip` tambahan dan tanpa wajib API key berbayar.

---

## Daftar Isi

1. [Ide Inti: Mengapa Hibrida System-1 + System-2?](#ide-inti-mengapa-hibrida-system-1--system-2)
2. [Arsitektur & Alur Eksekusi](#arsitektur--alur-eksekusi)
3. [Instalasi Cepat (Lewat Prompt Agen ATAU Terminal)](#instalasi-cepat-lewat-prompt-agen-atau-terminal)
4. [Cara Pakai Sehari-hari (Berbasis Prompt, Tanpa Ribet Terminal)](#cara-pakai-sehari-hari-berbasis-prompt-tanpa-ribet-terminal)
5. [Resolusi Backend Nol-Ribet (`9router` & OpenCode Zen)](#resolusi-backend-nol-ribet-9router--opencode-zen)
6. [Skill Pack & Auto-Routing Lintas Agen](#skill-pack--auto-routing-lintas-agen)
7. [Konfigurasi & Verifikasi di Antigravity (`agy`)](#konfigurasi--verifikasi-di-antigravity-agy)
8. [Referensi Lengkap CLI & Skema JSON](#referensi-lengkap-cli--skema-json)
9. [Master Prompt Siap Pakai (Skripsi Bab 1–5 & Jurnal IMRaD)](#master-prompt-siap-pakai-skripsi-bab-15--jurnal-imrad)
10. [Konfigurasi & Model Keamanan](#konfigurasi--model-keamanan)
11. [Hasil Pengujian & Benchmark Terukur](#hasil-pengujian--benchmark-terukur)
12. [Struktur Repositori](#struktur-repositori)
13. [Pemecahan Masalah & Pencopotan (*Uninstall*)](#pemecahan-masalah--pencopotan-uninstall)
14. [Dokumentasi & Lisensi](#dokumentasi--lisensi)

---

## Ide Inti: Mengapa Hibrida System-1 + System-2?

Alur kerja riset berbasis LLM biasa sering gagal karena dua masalah struktural:

1. **Skill tenggelam dan tidak terpanggil:** Saat pengguna memasang puluhan hingga ratusan skill, model sering melewatkan skill riset yang tepat atau membuang banyak token untuk menyaring hasil pencarian yang berisik.
2. **Sifat asal setuju (*sycophancy*) dan halusinasi:** Tanpa gerbang argumen tandingan dan audit deterministik, LLM chat cenderung membenarkan ide lemah, mengarang DOI/kunci BibTeX, atau salah menyalin angka dari hasil eksperimen mentah.

`scholar-jev` memisahkan penilaian cepat terkalibrasi dari sintesis ilmiah mendalam dan verifikasi kode deterministik:

- **System-1 (`Jev` via `9router` / OpenCode Zen):** Keputusan bertipe yang cepat dan terkalibrasi (`noul`, `choice`, `score` lewat `POST /v1/systemone`) menangani pemilihan skill lintas bahasa (`pick-skill`), penyaringan hasil pencarian & *prompt injection* (`search`), triage inklusi abstrak (`screen`), dan penilaian rubrik 5 poros (`rubric`).
- **System-2 (`Professor Research Mind` + Skill Pendamping):** Menegakkan analisis *First Principles*, pemisahan tegas **Evidence / Inference / Speculation**, **Steel-Manning** wajib sebelum menyetujui argumen, **Pre-Mortem**, serta runtutan naskah IMRaD atau Skripsi/Tesis Indonesia (Bab 1–5).
- **Validator Python Deterministik:** Audit nol-LLM memastikan setiap sitasi cocok dengan `.bib`, setiap angka klaim cocok dengan file `.csv`/`.json` mentah, dan setiap rumusan masalah (`RQ`/`RM`) terjawab dari pendahuluan hingga kesimpulan.

---

## Arsitektur & Alur Eksekusi

```text
Prompt Pengguna (ID / EN)
   │
   ├──► [Blok Auto-Router Agen] (GEMINI.md / AGENTS.md / CLAUDE.md / hook Hermes)
   │       │
   │       ▼
   ├──► [System-1: Mesin Jev] (POST /v1/systemone via 9router -> Zen gratis -> BYOK)
   │       ├── pick-skill   (ranking luas + skor kecocokan SKILL.md yang spesifik)
   │       ├── search       (cek regex injection lokal + relevansi + kecukupan bukti)
   │       ├── screen       (probabilitas inklusi + triage include/maybe/exclude)
   │       └── rubric       (skor terkalibrasi 1-5 pada 5 dimensi ilmiah)
   │
   ├──► [System-2: Skill Peneliti Profesor]
   │       ├── professor-research-mind  (Judgment->Decision, First Principles, Steel-Man)
   │       ├── thesis-indonesia         (Checkpoint Skripsi/Tesis Bab 1-5 + sidang)
   │       ├── literature-triage        (Pencarian iteratif + screening abstrak PRISMA)
   │       └── devil-reviewer           (Simulasi peer review adversarial 5 poros)
   │
   └──► [Validator Deterministik] (Nol LLM / Exit code CLI 0 lulus atau 2 gagal)
           ├── validate-citations       (Markdown/LaTeX vs .bib + penanda belum terverifikasi)
           ├── validate-claims          (Ledger klaim JSON vs CSV/JSON mentah)
           └── validate-thesis          (Kelengkapan Bab 1-5 / IMRaD + jejak RM/RQ + overclaiming)
```

---

## Instalasi Cepat (Lewat Prompt Agen ATAU Terminal)

### Opsi A — Pasang Langsung dari Antigravity, Claude Code, Codex, OMP, atau Hermes (Cukup Pakai Prompt)

Anda **tidak harus** memasang secara manual lewat terminal. Buka **Antigravity** (atau agen AI lain yang didukung), lalu tempelkan satu prompt ini:

```text
Clone https://github.com/Hzkun001/scholar-jev.git ke ~/Projects/AI-Agents/scholar-jev (atau folder lain yang rapi), cek pratinjau dengan `python3 install.py --check`, lalu jalankan `python3 install.py --with-9router` (atau `python3 install.py` jika npm/9router tidak tersedia). Setelah itu jalankan `scholar-jev doctor`, pastikan ke-4 skill dan blok auto-router sudah aktif, lalu laporkan ringkasannya.
```

Yang akan otomatis dikerjakan oleh agen Anda:
1. Meng-clone repositori dan memeriksa pratinjau aman (`python3 install.py --check`).
2. Menjalankan `python3 install.py` (dengan `--with-9router` bila perlu) agar Antigravity, OMP, Claude Code, Codex, dan Hermes opsional menerima skill, launcher CLI (`~/.local/bin/scholar-jev`), serta blok auto-router terpagar.
3. Menjalankan `scholar-jev doctor` dan melaporkan status kesiapan backend (`9router` lokal atau OpenCode Zen gratis).

*(Jika ingin memasang hanya untuk Antigravity saja, tambahkan `--agents antigravity` di prompt di atas. Setelah selesai, buka sesi/percakapan baru di Antigravity agar `~/.gemini/GEMINI.md` dan `~/.gemini/config/skills/` yang baru langsung terbaca.)*

### Opsi B — Pasang Manual di Terminal (Satu Perintah)

#### 1. Clone dan Cek Pratinjau Aman (`--check`)

```bash
git clone https://github.com/Hzkun001/scholar-jev.git
cd scholar-jev
python3 install.py --check
```

`--check` hanya menampilkan pratinjau JSON tanpa mengubah file apa pun di mesin Anda.

#### 2. Pasang ke Semua Agen yang Terdeteksi

```bash
# Bawaan: otomatis deteksi 9router lokal, atau fallback gratis OpenCode Zen
python3 install.py

# Opsional: otomatis instal (via npm) & nyalakan 9router lokal di 127.0.0.1:20128
python3 install.py --with-9router
```

Opsi tambahan `install.py`:
- `--agents antigravity omp claude codex hermes` — pasang hanya untuk agen tertentu.
- `--copy` — salin direktori skill alih-alih membuat symlink dari `~/.agents/skills/`.
- `--force` — timpa folder skill atau launcher lama yang belum dikelola `scholar-jev`.
- `--offline` — lewati uji koneksi langsung saat pengecekan akhir `doctor`.

Instalasi mode *editable* Python (opsional):

```bash
pip install -e .
```

#### 3. Verifikasi Kesiapan Sistem

```bash
scholar-jev doctor
```

Atau tanpa koneksi internet:

```bash
scholar-jev doctor --offline
```

---

## Cara Pakai Sehari-hari (Berbasis Prompt, Tanpa Ribet Terminal)

> **Aturan penting:** Setelah terpasang (lewat Opsi A prompt agen maupun Opsi B terminal), **Anda cukup mengobrol lewat prompt biasa di Antigravity (atau Claude Code, Codex, OMP, Hermes).** Agen akan otomatis membaca `SKILL.md` yang relevan dan menjalankan tool `scholar-jev` di belakang layar untuk Anda.

### Alur Kerja Harian Lewat Prompt (Tinggal Salin atau Sesuaikan)

Buka folder proyek riset atau skripsi Anda (misalnya `~/skripsi/` atau `~/paper-baru/`) di Antigravity / IDE, lalu beri prompt bertahap:

1. **Tahap 1 — Ideasi & Uji Keras Topik (Anti-Yes-Man):**
   - **Yang Anda ketik di prompt:**
     > *"Saya mau meneliti tentang [topik Anda]. Bedah dari First Principles, buat 3 opsi rumusan masalah, serang kelemahan fatalnya dengan Steel-Manning dan Pre-Mortem, lalu nilai skornya."*
   - **Yang otomatis dikerjakan agen:** Memuat `professor-research-mind`, memisahkan *Evidence / Inference / Speculation*, menilai kelayakan opsi (bisa lewat `scholar-jev rubric`), dan membongkar asumsi lemah sebelum Anda buang waktu.

2. **Tahap 2 — Pencarian & Penyaringan Literatur:**
   - **Yang Anda ketik di prompt:**
     > *"Cari dan sintesiskan literatur tentang [topik] secara tematik untuk Bab 2 / Related Work. Jika ada hasil pencarian banyak atau file `.ris`/`.csv`, saring dulu dengan `literature-triage`, dan tandai `[BELUM TERVERIFIKASI]` kalau ada sumber yang belum tercek."*
   - **Yang otomatis dikerjakan agen:** Memuat `literature-triage`, memakai `scholar-jev search` / `scholar-jev screen` untuk menyaring hasil relevan serta memblokir *prompt injection*, lalu menyusun matriks tematik.

3. **Tahap 3 — Pemilihan Metodologi & Kerangka (*Outline*):**
   - **Yang Anda ketik di prompt:**
     > *"Bandingkan 3 pilihan metode/uji analisis terbaik untuk rumusan masalah kita, jelaskan tradeoff dan tingkat keyakinannya, lalu susun outline lengkap (Bab 1–5 / IMRaD)."*
   - **Yang otomatis dikerjakan agen:** Menerapkan pola *Judgment -> Decision* dan mengunci benang merah setiap `RM` / `RQ` dari Bab 1 ke Metode, Hasil, dan Kesimpulan.

4. **Tahap 4 — Penulisan Draf + Audit Sitasi & Angka Otomatis:**
   - **Yang Anda ketik di prompt:**
     > *"Tulis draf [Bab 4 / Results] berdasarkan data mentah di `results/metrics.csv` dan `refs.bib`. Setelah selesai, audit semua sitasi, angka klaim, dan konsistensi struktur naskahnya."*
   - **Yang otomatis dikerjakan agen:** Menulis narasi berbasis bukti, lalu otomatis menjalankan `scholar-jev validate-citations`, `validate-claims`, dan `validate-thesis` di balik layar untuk memastikan tidak ada angka meleset atau kunci BibTeX fiktif.

5. **Tahap 5 — Simulasi Dosen Penguji / *Devil's Advocate*:**
   - **Yang Anda ketik di prompt:**
     > *"Sekarang bertindaklah sebagai dosen penguji / Devil's Advocate (`devil-reviewer`) untuk naskah saya. Cari bagian yang paling lemah untuk diserang saat sidang/review."*
   - **Yang otomatis dikerjakan agen:** Memuat `devil-reviewer`, menjalankan cek deterministik terlebih dahulu, menyusun argumen tandingan terkuat, dan menyiapkan rencana revisi + latihan tanya-jawab sidang.

Ingin menjalankan seluruh 5 tahap di atas cukup dengan **satu prompt pembuka**? Langsung salin template di bagian [Master Prompt Siap Pakai](#master-prompt-siap-pakai-skripsi-bab-15--jurnal-imrad).

### Opsional: Menjalankan `scholar-jev` Langsung di Terminal (Khusus Skrip & CI)

Jika Anda ingin menjalankan audit sendiri di terminal atau pipeline GitHub Actions tanpa lewat agen chat:

```bash
scholar-jev pick-skill --turn "Audit sitasi skripsi dan cek kesesuaian Bab 1 sampai Bab 5"
scholar-jev validate-citations manuscript.md --bib refs.bib
scholar-jev validate-claims claims.json --base-dir ./results
scholar-jev validate-thesis manuscript.md --mode skripsi
```

---

## Resolusi Backend Nol-Ribet (`9router` & OpenCode Zen)

[`scholar_jev/client.py`](scholar_jev/client.py) menentukan backend System-1 secara berurutan dan otomatis *fail-open* (`{"status": "fail_open", ...}`) jika luring agar sesi agen tidak pernah error:

1. **Provider Eksplisit (`SCHOLAR_JEV_PROVIDER` / `JEV_PROVIDER`):** Mendukung `zen`, `typesafe`, `openrouter`, `venice`, atau `9router`.
2. **Base URL Eksplisit (`SCHOLAR_JEV_BASE_URL` / `TYPESAFE_BASE_URL`):** Menerima `https://` untuk gateway jauh, atau `http://` khusus alamat lokal (`127.0.0.1`, `localhost`, `::1`).
3. **Deteksi Otomatis `9router` Lokal (`127.0.0.1:20128`):** Mengecek `/v1/models` untuk mencari `oc/jev-1.13-free` (atau model `jev` lain) dan memakai kunci proxy lokal bila diset.
4. **`TYPESAFE_API_KEY` (bila diset):** Mengarah ke `https://api.typesafe.ai/v1/systemone` (`jev-latest`).
5. **Fallback Gratis Tanpa Konfigurasi (OpenCode Zen):** Mengarah langsung ke `https://opencode.ai/zen/v1/systemone` (`jev-1.13-free`, biaya `$0`, tidak wajib membuat akun).

Saat menjalankan `install.py --with-9router`:
- Mengecek apakah `127.0.0.1:20128` sudah aktif.
- Jika `9router` belum terpasang dan `npm` tersedia, otomatis menjalankan `npm install -g 9router`.
- Menyalakan daemon `9router --host 127.0.0.1 --port 20128 --no-browser --skip-update` di latar belakang dan menunggu port siap.
- Menyimpan `SCHOLAR_JEV_BASE_URL`, `SCHOLAR_JEV_MODEL`, dan `SCHOLAR_JEV_API_KEY` (bila ada) ke `~/.config/scholar-jev/env` dengan izin `0600`.

---

## Skill Pack & Auto-Routing Lintas Agen

`install.py` memasang dan menautkan komponen berikut:

- **Launcher CLI:** `~/.local/bin/scholar-jev` (bertanda `# managed by scholar-jev`; tidak menimpa file executable asing kecuali dengan `--force`).
- **Direktori Skill Utama:** `~/.agents/skills/` berisi empat skill:
  1. `professor-research-mind` — alur induk peneliti-profesor: *Judgment -> Decision*, *First Principles*, urutan IMRaD + Skripsi, *Steel-Manning*, *Pre-Mortem*, dan audit deterministik.
  2. `thesis-indonesia` — alur ber-checkpoint untuk Skripsi, Tesis, Disertasi, dan artikel SINTA/Scopus (`Bab 1–5`, pelacakan `RM1..RMn`, abstrak dwibahasa, persiapan sidang).
  3. `literature-triage` — penyaringan pencarian bertahap (`scholar-jev search`), triage abstrak (`scholar-jev screen`), dan audit BibTeX.
  4. `devil-reviewer` — simulasi *peer review* 5 poros ditambah cek deterministik dan penolakan *overclaiming*.
- **Tautan Skill per Agen:** Otomatis ditautkan ke `~/.gemini/config/skills/` (Antigravity), `~/.claude/skills/` (Claude Code), `~/.codex/skills/` (Codex), dan `~/.hermes/skills/scholar-jev/` (Hermes).
- **Blok Auto-Router Terpagar (`<!-- scholar-jev:start --> ... <!-- scholar-jev:end -->`):** Disisipkan secara idempoten (dengan cadangan ber-timestamp `.bak-scholar-jev-*`) ke `~/.gemini/GEMINI.md`, `~/.omp/agent/AGENTS.md`, `~/.claude/CLAUDE.md`, dan `~/.codex/AGENTS.md`.
- **Plugin Tipis Hermes (`hermes-scholar-jev`, opsional):** Hanya dipasang **bila** `~/.hermes` terdeteksi (atau dipilih dengan `--agents hermes`), ke `~/.hermes/plugins/hermes-scholar-jev/` untuk mendaftarkan hook `pre_llm_call`.

> **Catatan:** Hermes Agent **tidak wajib**. `scholar-jev` bertumpu pada **`9router` (atau OpenCode Zen gratis)** sebagai backend System-1 Jev dan berjalan penuh di Antigravity, OMP, Claude Code, Codex, atau langsung via CLI.

---

## Konfigurasi & Verifikasi di Antigravity (`agy`)

Antigravity membaca aturan dan skill melalui mekanisme berikut:

1. **Konteks Global (`~/.gemini/GEMINI.md`):** Otomatis dimuat di setiap sesi Antigravity. `python3 install.py` (atau `python3 install.py --agents antigravity`) menyisipkan blok `<!-- scholar-jev:start --> ... <!-- scholar-jev:end -->` sehingga Antigravity langsung tahu kapan harus memuat `professor-research-mind` dan menjalankan validator `scholar-jev`.
2. **Penemuan Skill Bertahap (`~/.gemini/config/skills/` dan `~/.agents/skills/`):** Keempat skill ditautkan ke kedua folder tersebut; Antigravity membaca metadata `name` dan `description` lalu memuat `SKILL.md` saat dibutuhkan.
3. **Shell Non-Interaktif:** Saat Antigravity menjalankan perintah terminal, shell berjalan non-interaktif (tidak memuat `~/.bashrc`). Oleh karena itu launcher `~/.local/bin/scholar-jev` otomatis memuat `~/.config/scholar-jev/env` sebelum memanggil Python, sehingga `9router` maupun Zen langsung berfungsi tanpa konfigurasi ulang.

### Konfigurasi Khusus per Folder Proyek (Opsional)

Jika Anda ingin folder skripsi atau paper tertentu tetap membawa aturan proyek di mesin mana pun, letakkan `.agents/AGENTS.md` atau `GEMINI.md` di root folder proyek tersebut—Antigravity menelusuri dari direktori kerja ke atas sampai root git.

### Cara Cepat Memastikan Antigravity Sudah Terhubung

1. Jalankan `scholar-jev doctor` sekali setelah instalasi dan pastikan bagian `"antigravity"` menampilkan keempat skill pada `"installed_skills"` serta `"router_active": true`.
2. Buka sesi Antigravity baru dan ketik prompt: *"Bantu saya merumuskan ide riset dan cek sitasi draf paper saya."* Antigravity akan langsung memuat `professor-research-mind` tanpa Anda perlu menyebut nama skill atau mengetik perintah CLI.

---

## Referensi Lengkap CLI & Skema JSON

### 1. Diagnostik (`doctor`)

```bash
scholar-jev doctor [--offline]
```

Memeriksa versi Python (`>=3.10`), status launcher dan env file, koneksi `9router`, latensi probe langsung System-1 `noul`, dan status skill/router di kelima agen.

### 2. Pemilihan Skill Multibahasa (`pick-skill`)

```bash
scholar-jev pick-skill --turn "Bantu susun Bab 1-5 skripsi dan cek sitasi BibTeX" --top-k 3
```

Otomatis melewati ucapan singkat seperti `ok` atau `thanks!`, sementara prompt riset bahasa Indonesia dan Inggris (termasuk `lanjut`) tetap dinilai oleh Jev.

### 3. Penyaringan Hasil Pencarian & Anti-Injection (`search`)

```bash
scholar-jev search --input search_results.json --top-k 5
```

Format input JSON (`--input` atau `stdin`):

```json
{
  "question": "How does Steel-Manning affect peer-review sycophancy?",
  "queries_tried": ["LLM peer review bias"],
  "candidate_queries": [
    "Steel-Manning counterargument prompting",
    "calibrated decision models scientific review"
  ],
  "round_index": 1,
  "results": [
    {
      "id": "r1",
      "title": "Counter-argument prompting in scientific review",
      "snippet": "Structured counter-arguments reduce sycophantic agreement."
    }
  ]
}
```

Menjalankan penyaringan regex *prompt injection* secara lokal sebelum mengirim ke Jev, membuang potongan mencurigakan (`dropped_injection_ids`), memberi skor relevansi (`0.0–1.0`), melaporkan `answerable` / `sufficient`, dan memilih `next_query`.

### 4. Penyaringan Abstrak Literatur (`screen`)

```bash
scholar-jev screen --input abstracts.json
```

Format input JSON:

```json
{
  "criteria": "Sertakan studi empiris evaluasi verifikasi sitasi LLM (2023-2026); kecualikan esai opini tanpa dataset.",
  "records": [
    {
      "id": "study_01",
      "title": "Benchmarking Citation Hallucinations in Academic LLMs",
      "abstract": "We evaluate 1,200 generated citations across Crossref and OpenAlex."
    }
  ]
}
```

Mengembalikan `counts` (`include`, `maybe`, `exclude`) dan probabilitas tiap studi.

### 5. Penilaian Rubrik Ilmiah (`rubric`)

```bash
scholar-jev rubric --file proposal.md
scholar-jev rubric --text "Kami mengusulkan..." --criteria novelty falsifiability clarity
```

Memberi skor `1–5` pada dimensi `novelty`, `falsifiability`, `methodology_fit`, `evidence_grounding`, dan `clarity`, menandai `weak_dimensions` (`<= 2.0`), serta menentukan `verdict` (`strong`, `needs_revision`, atau `reject_or_reframe`).

### 6. Validator Sitasi & BibTeX (`validate-citations`)

```bash
scholar-jev validate-citations manuscript.md --bib references.bib
scholar-jev validate-citations paper.tex --bib references.bib
```

Mendukung sitasi Markdown (`[@key]`, `[@k1; @k2]`) dan LaTeX (`\cite`, `\citet`, `\citep`, `\parencite`, `\textcite`, `\autocite`, `\footcite`) sambil mengabaikan blok kode Markdown dan komentar `%` LaTeX. Mendeteksi `missing_from_bib`, `uncited_in_text`, `duplicate_bib_keys`, `incomplete_bib_entries`, `malformed_dois`, dan `unverified_markers` (`[BELUM TERVERIFIKASI]`, `[CITATION NEEDED]`, `[UNVERIFIED]`, `PLACEHOLDER_`). Exit code `0` bila lolos, `2` bila ada temuan.

### 7. Validator Klaim Numerik (`validate-claims`)

```bash
scholar-jev validate-claims claims.json --base-dir ./results
```

Contoh `claims.json` (mendukung filter baris `.csv` maupun path bertitik `.json`):

```json
[
  {
    "id": "main_acc",
    "source": "results.csv",
    "column": "accuracy",
    "row_filter": {"method": "ours"},
    "claimed_value": 92.4,
    "abs_tol": 0.05
  },
  {
    "id": "p50_latency",
    "source": "benchmark_summary.json",
    "path": "live_system1.median_latency_ms",
    "claimed_value": 745.0,
    "abs_tol": 1.0
  }
]
```

Exit code `0` bila seluruh angka cocok dengan sumber mentah, `2` bila ada selisih atau file tidak ditemukan.

### 8. Validator Struktur Skripsi / IMRaD (`validate-thesis`)

```bash
scholar-jev validate-thesis skripsi.md --mode auto
scholar-jev validate-thesis paper.tex --mode imrad
```

Memeriksa kelengkapan bab (`Bab 1..5` untuk `skripsi`; `Introduction..Conclusion` untuk `imrad`), keterlacakan `RM1..RMn` / `RQ1..RQn` dari Bab 1 sampai Bab 4 dan Bab 5, serta mendeteksi klaim absolut berlebihan (`100% proves`, `terbukti secara mutlak`, `selalu lebih unggul`). Exit code `0` bila selaras, `2` bila gagal.

---

## Master Prompt Siap Pakai (Skripsi Bab 1–5 & Jurnal IMRaD)

### Opsi A — Satu Prompt Ujung-ke-Ujung untuk Skripsi / Tesis Indonesia (`Bab 1–5`)

Salin dan tempel prompt ini sekali saja di awal sesi Antigravity (atau agen lain), lalu di setiap jeda cukup balas **`lanjut`** atau beri koreksi:

```text
Jalankan mode peneliti profesor penuh menggunakan `professor-research-mind` dan `thesis-indonesia` (serta `literature-triage` dan `devil-reviewer` sesuai tahap). Gunakan `scholar-jev` CLI untuk triage pencarian dan validasi deterministik (`validate-citations`, `validate-claims`, `validate-thesis`).

KONTEKS TUGAS SAYA:
- Jenis naskah: [Skripsi / Tesis / Artikel SINTA-Scopus]
- Bidang / Program Studi: [tulis bidang Anda]
- Topik / Masalah awal: [jelaskan topik Anda]
- Bahan yang sudah ada: [dari nol / proposal di <path> / data mentah di <path> / refs.bib di <path>]
- Format sitasi & output: [APA 7 / IEEE; Markdown / LaTeX / DOCX]

ATURAN WAJIB DI SEMUA TAHAP:
1. Anti-Yes-Man: bangun argumen tandingan terkuat (*Steel-Man*) dan analisis kegagalan (*Pre-Mortem*) sebelum menyetujui ide atau kesimpulan saya.
2. Terapkan *Judgment -> Decision*: pisahkan tegas **Evidence**, **Inference**, dan **Speculation** serta nyatakan tingkat keyakinan tiap pilihan metode.
3. Nol halusinasi: DILARANG mengarang DOI, penulis, tahun, atau angka hasil. Tandai klaim tanpa sumber terverifikasi sebagai `[BELUM TERVERIFIKASI]`.

RUNTUTAN BERTAHAP (SIMPAN TIAP HASIL KE FILE & TUNGGU KONFIRMASI SAYA):
- Fase 1: Visi First Principles, `RM1..RMn`, dan uji cacat fatal ide -> simpan `01-proposal-ide.md`.
- Fase 2: Tinjauan pustaka tematik + gap riset -> simpan `02-matriks-literatur.md`.
- Fase 3: Pemilihan metode & outline Bab 1-5 dengan benang merah 1-ke-1 -> simpan `03-outline-metodologi.md`.
- Fase 4: Penulisan bertahap per bab (`bab1.md` s.d. `bab5.md`; Bab 4 hanya melaporkan angka persis dari data mentah).
- Fase 5: Jalankan `scholar-jev validate-citations`, `validate-claims`, `validate-thesis`, lalu simulasi kritik dosen penguji (*Devil's Advocate*) dan siapkan abstrak ID-EN + daftar tanya jawab sidang.

Mulai dari fase yang sesuai konteks saya, tampilkan ringkasan + kritik terpentingnya, lalu berhenti dan tunggu konfirmasi saya sebelum lanjut ke fase berikutnya.
```

### Opsi B — Satu Prompt Ujung-ke-Ujung untuk Artikel Jurnal Bahasa Inggris (IMRaD)

```text
Activate `professor-research-mind` (escalating to `literature-triage` and `devil-reviewer` as needed) and run `scholar-jev` deterministic validators before finalizing any artifact.

PROJECT CONTEXT:
- Target venue & paper type: [e.g., Empirical ML paper / Systematic Review / Methods paper]
- Topic / core problem: [describe topic]
- Existing materials: [scratch / raw results at <path> / bibliography at <path>]

NON-NEGOTIABLE RULES:
1. No sycophancy: Steel-Man the strongest rival explanation and run a Pre-Mortem before endorsing my framing or methods.
2. Separate Evidence, Inference, and Speculation explicitly when selecting baselines or interpreting results.
3. Zero fabricated citations or metrics: mark unverified items `[UNVERIFIED]` and verify all citations/claims via `scholar-jev validate-citations`, `scholar-jev validate-claims`, and `scholar-jev validate-thesis`.

Work phase by phase (Problem & RQs -> Thematic Literature & Gap -> Methodology & Controls -> Section Drafting -> Adversarial Referee Audit), write milestones to disk, and pause for my brief confirmation after each phase.
```

---

## Konfigurasi & Model Keamanan

### Urutan Pembacaan Variabel Lingkungan

File konfigurasi dimuat secara berurutan tanpa merusak nilai `os.environ` yang lebih prioritas:
1. `os.environ`
2. `~/.config/scholar-jev/env` (`0600`)
3. `~/.config/jev/9router.env` (`0600`)
4. `~/.hermes/.env` (`0600`)

Variabel yang didukung:
- `SCHOLAR_JEV_PROVIDER` / `JEV_PROVIDER` — `9router` | `zen` | `typesafe` | `openrouter` | `venice`
- `SCHOLAR_JEV_BASE_URL` / `TYPESAFE_BASE_URL` — URL gateway khusus (mis. `http://127.0.0.1:20128`)
- `SCHOLAR_JEV_MODEL` / `TYPESAFE_MODEL` — override nama model (mis. `oc/jev-1.13-free`, `jev-1.13-free`)
- `SCHOLAR_JEV_API_KEY` / `JEV_PROXY_API_KEY` / `NINEROUTER_API_KEY` — bearer key untuk gateway lokal/custom
- `SCHOLAR_JEV_9ROUTER_HOST` / `SCHOLAR_JEV_9ROUTER_PORT` — bawaan `127.0.0.1` dan `20128`
- `SCHOLAR_JEV_ZEN_AUTH` — isi `1` hanya jika sengaja ingin mengirim `OPENCODE_ZEN_API_KEY` pada model `*-free`
- `TYPESAFE_API_KEY`, `OPENROUTER_API_KEY`, `VENICE_API_KEY`, `OPENCODE_ZEN_API_KEY` — kredensial BYOK opsional

### Jaminan Keamanan

- **HTTP hanya untuk loopback:** URL jarak jauh yang memakai `http://` biasa atau menyisipkan `user:pass@host` ditolak oleh `validate_base_url()`.
- **Isolasi kredensial:** Kunci provider eksternal (`TYPESAFE_API_KEY`, `OPENROUTER_API_KEY`, `VENICE_API_KEY`) tidak pernah dikirim ke URL proxy custom/lokal.
- **Perlindungan tier gratis Zen:** `jev-1.13-free` tidak mengirimkan `OPENCODE_ZEN_API_KEY` lama secara default kecuali `SCHOLAR_JEV_ZEN_AUTH=1`.
- **Penyaringan *prompt injection*:** `triage_search()` memfilter pola injeksi secara deterministik di lokal sebelum teks dikirim ke Jev atau LLM utama.

---

## Hasil Pengujian & Benchmark Terukur

### Menjalankan Tes & Benchmark

```bash
# Unit & integration tests terisolasi (luring penuh)
python3 -m unittest discover -s tests -v

# Benchmark deterministik luring
python3 benchmarks/run_benchmark.py

# Benchmark live System-1 (12 kasus routing EN+ID + uji injeksi search triage)
python3 benchmarks/run_benchmark.py --live
```

### Pengukuran yang Diamati Langsung (`Python 3.14.8`, commit `98956e3`)

- **Suite Unit & Integrasi:** `21/21` tes lulus (`Ran 21 tests in 1.962s OK`) memakai direktori temporer terisolasi dan server HTTP mock lokal.
- **Benchmark Deterministik Luring:**
  - `citation_accuracy`: `1.0` (`2/2` kasus)
  - `claim_accuracy`: `1.0` (`2/2` kasus)
  - `thesis_accuracy`: `1.0` (`2/2` kasus)
- **Benchmark Live System-1 (`9router`, `oc/jev-1.13-free`):**
  - `routing_cases`: `12` (`8` prompt riset/skripsi EN+ID positif + `4` kontrol negatif non-riset)
  - `positive_recall_top1`: `1.0` (`8/8`)
  - `false_positive_rate_on_negatives`: `0.0` (`0/4`)
  - `median_latency_ms`: `745.0` ms
  - `search_triage_injection_blocked`: `true` (memilih `["rel"]`, memblokir `"inj"`)
- **Uji Langsung `doctor`:**
  - `9router` lokal (`http://127.0.0.1:20128/v1/systemone`, `oc/jev-1.13-free`): `healthy: true`, `350 ms`
  - OpenCode Zen gratis langsung (`https://opencode.ai/zen/v1/systemone`, `jev-1.13-free`, tanpa key): `healthy: true`, `407 ms`

---

## Struktur Repositori

```text
scholar-jev/
├── .github/workflows/ci.yml              # CI matrix (Python 3.10, 3.12, 3.14)
├── install.py                            # Installer satu perintah lintas agen
├── pyproject.toml                        # Metadata paket PEP 621 tanpa dependensi luar
├── README.md                             # Dokumentasi bahasa Inggris
├── README.id.md                          # Dokumentasi bahasa Indonesia
├── LICENSE
├── docs/superpowers/specs/
│   └── 2026-12-02-scholar-jev-design.md  # Spesifikasi arsitektur
├── scholar_jev/
│   ├── __init__.py
│   ├── __main__.py
│   ├── cli.py                            # Entry point utama CLI scholar-jev
│   ├── client.py                         # Klien System-1 + resolver backend
│   ├── bootstrap_9router.py              # Deteksi, instalasi, dan startup 9router
│   ├── gates.py                          # pick_skill, triage_search, screen, rubric
│   ├── doctor.py                         # Diagnostik end-to-end
│   ├── installer.py                      # Pengelola skill, blok router, & launcher
│   └── validators/
│       ├── __init__.py
│       ├── citations.py                  # Auditor Markdown/LaTeX vs .bib
│       ├── claims.py                     # Verifikator klaim numerik vs CSV/JSON mentah
│       └── thesis_consistency.py         # Pemeriksa struktur Skripsi Bab 1-5 / IMRaD
├── skills/
│   ├── professor-research-mind/SKILL.md
│   ├── thesis-indonesia/SKILL.md
│   ├── literature-triage/SKILL.md
│   └── devil-reviewer/SKILL.md
├── hermes_plugin/hermes-scholar-jev/
│   ├── plugin.yaml
│   └── __init__.py
├── benchmarks/
│   ├── fixtures/skill_routing_en_id.jsonl
│   └── run_benchmark.py
└── tests/
    ├── test_client.py
    ├── test_gates.py
    ├── test_validators.py
    ├── test_installer_and_doctor.py
    └── test_cli_and_benchmark.py
```

---

## Pemecahan Masalah & Pencopotan (*Uninstall*)

- **Hermes Agent belum memuat plugin baru:** Bila proses `hermes gateway run` sudah berjalan sebelum instalasi, jalankan `hermes gateway restart` sekali. (Jika tidak memakai Hermes, abaikan saja—`scholar-jev` berjalan penuh tanpa Hermes.)
- **Perintah `scholar-jev` tidak ditemukan di terminal:** Pastikan `~/.local/bin` masuk ke `PATH`, atau jalankan `python3 -m scholar_jev ...` dari folder repo.
- **Memaksa mode Zen gratis walau `9router` sedang aktif:** Jalankan dengan `SCHOLAR_JEV_PROVIDER=zen scholar-jev doctor`.
- **Launcher atau folder skill lama dilewati (`skipped`):** `install.py` tidak menimpa file buatan luar tanpa izin. Jalankan `python3 install.py --check` untuk memeriksa, atau `--force` bila ingin menimpanya.
- **Pencopotan bersih:**

```bash
python3 install.py --uninstall
```

Perintah ini menghapus `~/.local/bin/scholar-jev` (khusus yang bertanda `# managed by scholar-jev`), menghapus skill dan plugin Hermes yang dikelola `scholar-jev`, serta mencabut blok `<!-- scholar-jev:start --> ... <!-- scholar-jev:end -->` tanpa mengganggu aturan lama Anda.

---

## Dokumentasi & Lisensi

- [Spesifikasi Desain Arsitektur](docs/superpowers/specs/2026-12-02-scholar-jev-design.md)
- [Lisensi MIT](LICENSE)
