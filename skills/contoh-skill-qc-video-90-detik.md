---
shared_brain: "v1"
source_account: "acct-a"
kind: "skill"
shared_at: "2026-12-05T10:58:13Z"
why: "Contoh skill: checklist QC video 90 detik"
sha256_source: "32fe0eb33457a4effc3c933e56d1c8b647cda49015b403bf49747d10fd6153de"
---
# Skill: QC Video Vertikal 90 Detik

Tujuan: memeriksa satu video vertikal 90 detik sebelum dinyatakan selesai.

## Langkah

1. Cek durasi: target 90 detik, toleransi 88–92 detik.
2. Hitung frame yang seharusnya: durasi (detik) × fps. Bandingkan dengan jumlah frame hasil export. Kalau selisih lebih dari 2 detik, export ulang.
3. Dengarkan mix: suara narasi harus jelas kata per kata; musik latar jelas lebih pelan dari narasi.
4. Cek subtitle: di tengah bawah, di garis aman, tidak menutupi subjek.
5. Cek tiap scene: tidak ada elemen animasi yang keluar dari kotaknya.
6. Cek tidak ada suara lonceng/bel yang mengganggu (kalau ada, ganti pop/click).
7. Kalau semua lolos: hapus folder frames, simpan MP4 final + laporan QC.

## Yang tidak boleh

- Jangan menyatakan lolos kalau ada langkah yang tidak bisa diperiksa — tulis "belum terverifikasi".
- Jangan memakai musik yang sama dengan video sebelumnya secara berurutan.
