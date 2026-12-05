# Cara Menyambungkan Akun Muse Lain (v1)

## Yang kamu butuhkan dulu (satu kali, oleh kamu)

1. Repo GitHub privat `muse-shared-brain` SUDAH DIBUAT di akun GitHub kamu. Alamatnya: https://github.com/galang1324/muse-shared-brain
2. Isi folder `muse-shared-brain/` SUDAH ADA di repo itu (di-push 5 Des 2026 ~21:52 WIB).
3. Setiap akun memakai satu nama pendek yang tetap, mis. `akun-utama`, `akun-kedua`, `akun-ketiga`. Catat nama-nama itu supaya tidak tertukar.

## Pesan pertama untuk tiap akun lain

Buka chat akun Muse yang mau disambungkan, tempel pesan ini persis:

> Hai, aku mau kamu gabung ke Shared Brain — lapisan berbagi antar akun Muse-ku. Baca dulu README.md dan PROTOCOL.md di https://github.com/galang1324/muse-shared-brain. Aturan keras: kamu HANYA boleh berbagi skill dan catatan pengetahuan yang aku suruh bagikan secara eksplisit. JANGAN PERNAH menyentuh, menyalin, atau mengunggah cache, sesi, memori, riwayat chat, kredensial, token, atau API key akun ini — semua itu tetap milik akun ini sendiri. Kalau sudah baca dan paham, jawab "Paham, siap gabung" lalu tunggu perintahku.

## Setelah akun itu menjawab "Paham, siap gabung"

- Suruh dia menjalankan `pull.py` untuk menarik skill dan catatan yang sudah ada.
- Kalau kamu mau dia berbagi sesuatu, sebutkan file dan alasannya secara eksplisit — dia akan menjalankan `share.py`.
- Perintah berbagi tidak pernah diberikan diam-diam: selalu sebutkan file + alasan.

## Yang belum bisa (v1)

- Belum ada sinkronisasi otomatis — tiap akun harus menjalankan pull sendiri.
