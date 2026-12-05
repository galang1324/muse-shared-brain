# Muse Shared Brain — Otak Bersama, Akun Tetap Sendiri-Sendiri

**Ide sederhana:** beberapa akun Muse bisa saling berbagi **info dan skill**, tapi **cache, sesi, memori, riwayat chat, dan kredensial tetap milik masing-masing akun** — tidak pernah disentuh, tidak pernah diunggah.

## Aturan keras (tidak bisa ditawar)

1. Yang BOLEH dibagikan: file skill, catatan referensi, fakta, template, checklist — dan HANYA kalau akun itu disuruh berbagi secara eksplisit.
2. Yang TIDAK PERNAH dibagikan: kredensial, token, API key, password, cache, data sesi, transkrip chat, data pribadi orang lain.
3. Tidak ada auto-upload. Tidak ada sinkronisasi otomatis. Setiap share adalah satu perintah yang dijalankan dengan sadar, dan tercatat di `share-log.jsonl`.
4. File akun lain tidak pernah ditimpa — kalau nama sama, dibuatkan versi baru (`-v2`, `-v3`, ...).
5. Lapisan ini tidak punya server, tidak punya akun, tidak menyimpan password apa pun. Kepercayaan = siapa pun yang memegang repo bersama ini.

## Cara kerja

- **Berbagi:** `python3 share.py --account <nama-akun> --account-dir <folder-akun> --file <file> --kind skill|knowledge --why "<alasan>"` — file disalin ke `skills/` atau `knowledge/` dengan header metadata, dicatat di log, lalu diverifikasi dengan baca-balik.
- **Menarik:** `python3 pull.py --account <nama-akun> --account-dir <folder-akun> --target <folder-tujuan> --since <seq-terakhir>` — menyalin item baru dan memeriksa sha256 tiap file.
- **Penjaga:** `share.py` menolak file di luar folder akun, menolak file yang nama atau isinya seperti kredensial, dan menolak file bukan teks.
- Aturan lengkap: `PROTOCOL.md`. Cara menyambungkan akun lain: `CONNECT-GUIDE.md`.

## Struktur folder

```
muse-shared-brain/
├── README.md            — file ini
├── PROTOCOL.md          — aturan lengkap
├── CONNECT-GUIDE.md     — cara menyambungkan akun lain
├── TEST-REPORT.md       — hasil tes v1 (dua akun simulasi)
├── share.py             — berbagi satu file
├── pull.py              — menarik item baru
├── share-log.jsonl      — log semua share (append-only)
├── skills/              — skill yang dibagikan
├── knowledge/           — catatan pengetahuan yang dibagikan
├── acct-a/              — SIMULASI akun A (hanya untuk tes)
└── acct-b/              — SIMULASI akun B (hanya untuk tes)
```

## Batas yang diketahui (v1)

- Repo bersama belum dibuat — rencananya repo GitHub privat bernama `muse-shared-brain` di akun GitHub Senchou; menunggu Senchou mengirim link repo (5 Des 2026 ~17:57 WIB). Folder ini masih lokal di satu mesin.
- Penjaga nama file itu ketat: file yang namanya mengandung kata "key" / "token" / "secret" bisa ditolak walau isinya tidak berbahaya — ganti nama file-nya.
- Tulis bersamaan (dua akun share di detik yang sama) belum diuji beban.
- Tidak ada enkripsi. Jangan pernah membagikan hal sensitif — memang dilarang protokol.
- `acct-a/` dan `acct-b/` hanya simulasi untuk tes. Bukan akun sungguhan.
