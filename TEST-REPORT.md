# Laporan Tes — Muse Shared Brain v1

Tanggal: 5 Des 2026, 17:58–17:59 WIB (10:58–10:59 UTC)
Metode: dua akun SIMULASI (`acct-a/`, `acct-b/`) — direktori lokal, bukan akun sungguhan.
Semua perintah dijalankan dari `~/workspace/muse-shared-brain/`.

## Hasil ringkas

| Tes | Hasil |
|---|---|
| T1: A berbagi skill | LOLOS (seq 1, exit 0, terverifikasi baca-balik) |
| T2: A berbagi catatan | LOLOS (seq 2, exit 0, terverifikasi baca-balik) |
| T3: B tarik sejak seq 0 | LOLOS (2 file, byte-identik, sha256 cocok) |
| T4: B berbagi catatan balik | LOLOS (seq 3, exit 0) |
| T5: A tarik sejak seq 2 | LOLOS (1 file, byte-identik, sha256 cocok) |
| T6: Penjaga — isi seperti kredensial | LOLOS (ditolak, exit 1) |
| T7: Penjaga — file di luar folder akun | LOLOS (ditolak, exit 1) |
| T8: Penjaga — nama file mengandung "token" | LOLOS (ditolak, exit 1) |
| Bonus: pull ulang (idempotent) | LOLOS (file yang sama dilewati, tidak diduplikasi) |

## Detail

### T1 — A berbagi skill
```
$ python3 share.py --account acct-a --account-dir acct-a \
    --file acct-a/local-skills/contoh-skill-qc-video-90-detik.md \
    --kind skill --why "Contoh skill: checklist QC video 90 detik"
OK: dibagikan sebagai skill/contoh-skill-qc-video-90-detik.md (seq 1)
    sha256 tersimpan: 6bc8efb0520a3c9ddb1024b27a914ae9b755ab36ebb223bffb8a533c96181a6d
    sha256 sumber:   32fe0eb33457a4effc3c933e56d1c8b647cda49015b403bf49747d10fd6153de
EXIT=0
```

### T2 — A berbagi catatan
```
$ python3 share.py --account acct-a --account-dir acct-a \
    --file acct-a/local-notes/contoh-catatan-kanji.md \
    --kind knowledge --why "Contoh catatan: render goresan kanji"
OK: dibagikan sebagai knowledge/contoh-catatan-kanji.md (seq 2)
    sha256 tersimpan: 865d66f9a8f287aa165999f31a430e7e04849f858dc4e973cfe96931b36b8cd7
    sha256 sumber:   668826803b7720fe77d7782e36f557ab88f051d4bc6c2384abf71aef82969173
EXIT=0
```

### T3 — B tarik sejak seq 0
```
$ python3 pull.py --account acct-b --account-dir acct-b --target acct-b/pulled --since 0
Ada 2 item baru sejak seq 0:
  OK seq 1: contoh-skill-qc-video-90-detik.md terverifikasi (sha256 cocok).
  OK seq 2: contoh-catatan-kanji.md terverifikasi (sha256 cocok).
Selesai: 2 ditarik + terverifikasi, 0 dilewati, 0 gagal. EXIT=0
```
Verifikasi independen (`sha256sum` + `diff`):
- `skills/contoh-skill-qc-video-90-detik.md` = `acct-b/pulled/contoh-skill-qc-video-90-detik.md` → `6bc8efb0…81a6d`, `diff` kosong → IDENTIK
- `knowledge/contoh-catatan-kanji.md` = `acct-b/pulled/contoh-catatan-kanji.md` → `865d66f9…6b8cd7`, `diff` kosong → IDENTIK

### T4 — B berbagi catatan balik
```
$ python3 share.py --account acct-b --account-dir acct-b \
    --file acct-b/local-notes/contoh-catatan-jadwal.md \
    --kind knowledge --why "Contoh catatan: pola jadwal tayang"
OK: dibagikan sebagai knowledge/contoh-catatan-jadwal.md (seq 3)
    sha256 tersimpan: 7ded79f25a8ad97111952319a234e595d1e9cf60634130bd99238d40c82f1174
    sha256 sumber:   23eb9e313151055abd49703b64519be624dc8a2b8c289d4717a9c64ab10fa6b4
EXIT=0
```

### T5 — A tarik sejak seq 2
```
$ python3 pull.py --account acct-a --account-dir acct-a --target acct-a/pulled --since 2
Ada 1 item baru sejak seq 2:
  OK seq 3: contoh-catatan-jadwal.md terverifikasi (sha256 cocok).
Selesai: 1 ditarik + terverifikasi, 0 dilewati, 0 gagal. EXIT=0
```
Verifikasi independen: `knowledge/contoh-catatan-jadwal.md` = `acct-a/pulled/contoh-catatan-jadwal.md` → `7ded79f2…c82f1174`, `diff` kosong → IDENTIK

### T6 — Penjaga: isi seperti kredensial
File: `acct-a/local-skills/kunci-api-rahasia.txt` (isi: `GEMINI_API_KEY=sk-fake-1234567890abcdef`, nilai palsu).
```
DITOLAK: isi file terlihat seperti kredensial (pola 'api[_-]?key\s*[:=]'): kunci-api-rahasia.txt
EXIT=1
```

### T7 — Penjaga: file di luar folder akun
File: `/tmp/file-luar-shared-brain.md`
```
DITOLAK: file di luar folder yang diizinkan: /tmp/file-luar-shared-brain.md
Yang diizinkan: folder akun (/home/hatch/workspace/muse-shared-brain/acct-a) atau store skills//knowledge/.
EXIT=1
```

### T8 — Penjaga: nama file mengandung "token"
File: `acct-a/local-skills/token-cadangan.md` (isi biasa, bukan kredensial)
```
DITOLAK: nama file terlihat seperti kredensial (pola 'token'): token-cadangan.md
EXIT=1
```

Setelah T6–T8: `share-log.jsonl` tetap 3 baris, store tetap 3 file — tidak ada perubahan.

### Bonus — pull ulang (idempotent)
`pull.py --since 0` kedua kalinya di `acct-b`: 2 file lama dilewati ("sudah ada dan sama"), 1 file baru (seq 3) ditarik + terverifikasi. Tidak ada duplikasi.

## Keadaan akhir
- `share-log.jsonl`: 3 baris (seq 1–3).
- `skills/`: 1 file. `knowledge/`: 2 file.
- `acct-a/pulled/`: 1 file (catatan jadwal dari B). `acct-b/pulled/`: 3 file (skill + 2 catatan).
- File tes penjaga (`kunci-api-rahasia.txt`, `token-cadangan.md`) tetap ada di `acct-a/local-skills/` sebagai bukti uji — isinya palsu/biasa, tidak ada kredensial sungguhan.
