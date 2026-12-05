# Protokol Shared Brain v1

## 1. Prinsip

- Berbagi = eksplisit. Tidak ada yang dibagikan otomatis, tidak ada yang disinkronkan otomatis.
- Setiap akun memakai satu nama pendek yang tetap (mis. `akun-utama`, `akun-kedua`). Jangan pakai nama yang sama untuk dua akun.
- Satu akun hanya boleh berbagi dari foldernya sendiri.
- Cache, sesi, memori, riwayat chat, dan kredensial TIDAK PERNAH masuk ke lapisan ini — bukan hanya dilarang, tapi memang tidak ada jalurnya: `share.py` hanya menerima file yang ditunjuk secara eksplisit.

## 2. BOLEH dibagikan

- File skill (skill `.md`)
- Catatan referensi, fakta, template, checklist
- Semua dalam bentuk file teks (`.md` / `.txt`)

## 3. TIDAK PERNAH dibagikan

- Kredensial: API key, token, password, secret, private key, file `.pem` / `.key` / `.p12` / `.pfx`, file `.env`, `id_rsa`
- Cache, data sesi, cookie
- Riwayat chat dan transkrip
- Memori akun (mis. `MEMORY.md`) — KECUALI satu fakta yang ditulis ulang secara eksplisit sebagai catatan pengetahuan
- Data pribadi orang lain (nama, alamat, nomor HP, email) tanpa izin
- File biner (gambar, video, zip, model)

## 4. Aturan file

- Setiap file di store (`skills/` / `knowledge/`) wajib punya header metadata:
  `shared_brain`, `source_account`, `kind`, `shared_at`, `why`, `sha256_source`.
- Jangan pernah menimpa file akun lain: nama bentrok → `-v2`, `-v3`, dan seterusnya.
- Disarankan pull dulu sebelum share, supaya tahu apa yang sudah ada di store.
- Log (`share-log.jsonl`) bersifat append-only: tidak ada yang boleh menghapus atau mengubah baris log. Kalau ada kesalahan, tambahkan entri baru — jangan edit yang lama.
- Format satu baris log (JSON):
  `{"seq": 1, "ts": "2026-12-05T10:57:00Z", "account": "acct-a", "kind": "skill", "file": "nama.md", "sha256": "...", "sha256_source": "...", "why": "..."}`

## 5. Kalau kecolongan (ada hal sensitif terlanjur masuk store)

1. Hapus file itu dari store.
2. Tambahkan satu baris log dengan `"kind": "retract"` dan `"file": "<nama file>"` serta `"why"` berisi penjelasan singkat.
3. Beri tahu semua akun yang sudah pull, supaya mereka menghapus salinannya juga.
4. `pull.py` melewati entri `retract` (bukan file) — file yang sudah dihapus dari store tidak akan ditarik ulang.

## 6. Verifikasi

- `share.py` selalu memverifikasi dengan baca-balik: hash file tersimpan harus cocok, dan baris log terakhir harus cocok.
- `pull.py` selalu memeriksa sha256 tiap file terhadap log sebelum dan sesudah menyalin. Hash tidak cocok = file tidak disalin.
