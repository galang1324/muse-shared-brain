#!/usr/bin/env python3
"""share.py — bagikan satu file ke Shared Brain (skills/ atau knowledge/).

Aturan keras:
- Sumber file HARUS berada di dalam folder akun (--account-dir) atau di dalam
  store skills//knowledge/ (untuk share ulang). Di luar itu: DITOLAK.
- File yang namanya/isinya terlihat seperti kredensial: DITOLAK.
- File store tidak pernah ditimpa: kalau nama sudah ada, pakai -v2, -v3, ...
- Setiap share tercatat di share-log.jsonl (append-only) dan diverifikasi
  dengan baca-balik (sha256 file tersimpan + baris log terakhir).
"""
import argparse
import hashlib
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

try:
    import fcntl
except ImportError:  # pragma: no cover - non-POSIX
    fcntl = None

ROOT = Path(__file__).resolve().parent
STORE = {"skill": ROOT / "skills", "knowledge": ROOT / "knowledge"}
LOG = ROOT / "share-log.jsonl"

FILENAME_PATTERNS = [
    r"key", r"token", r"secret", r"password", r"passwd",
    r"credential", r"\.pem$", r"\.key$", r"\.p12$", r"\.pfx$",
    r"^id_rsa", r"^\.env",
]
CONTENT_PATTERNS = [
    r"api[_-]?key\s*[:=]",
    r"api[_-]?secret\s*[:=]",
    r"access[_-]?token\s*[:=]",
    r"auth[_-]?token\s*[:=]",
    r"client[_-]?secret\s*[:=]",
    r"password\s*[:=]",
    r"passwd\s*[:=]",
    r"secret[_-]?key\s*[:=]",
    r"private[_-]?key\s*[:=]",
    r"bearer\s+[A-Za-z0-9_\-\.]{10,}",
    r"sk-[A-Za-z0-9]{8,}",
    r"ghp_[A-Za-z0-9]{20,}",
    r"xox[baprs]-[A-Za-z0-9\-]{10,}",
    r"AKIA[0-9A-Z]{16}",
]


def fail(msg):
    print(f"DITOLAK: {msg}", file=sys.stderr)
    sys.exit(1)


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def next_seq() -> int:
    if not LOG.exists():
        return 1
    last = 0
    with open(LOG, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                last = json.loads(line).get("seq", last)
    return last + 1


def unique_name(store: Path, name: str) -> str:
    if not (store / name).exists():
        return name
    stem, suffix = Path(name).stem, Path(name).suffix
    v = 2
    while (store / f"{stem}-v{v}{suffix}").exists():
        v += 1
    return f"{stem}-v{v}{suffix}"


def main():
    ap = argparse.ArgumentParser(description="Bagikan file ke Shared Brain.")
    ap.add_argument("--account", required=True, help="Nama akun pengirim, mis. acct-a")
    ap.add_argument("--account-dir", required=True, help="Folder akun pengirim")
    ap.add_argument("--file", required=True, help="File yang mau dibagikan")
    ap.add_argument("--kind", required=True, choices=["skill", "knowledge"])
    ap.add_argument("--why", required=True, help="Alasan dibagikan (dicatat di log)")
    args = ap.parse_args()

    src = Path(args.file).resolve()
    acct_dir = Path(args.account_dir).resolve()

    if not src.is_file():
        fail(f"file tidak ditemukan: {src}")

    # Penjaga 1: sumber harus di dalam folder akun, atau di dalam store (share ulang).
    allowed = [acct_dir, STORE["skill"], STORE["knowledge"]]
    if not any(str(src) == str(d) or str(src).startswith(str(d) + "/") for d in allowed):
        fail(
            f"file di luar folder yang diizinkan: {src}\n"
            f"Yang diizinkan: folder akun ({acct_dir}) atau store skills//knowledge/."
        )

    # Penjaga 2: nama file seperti kredensial.
    low = src.name.lower()
    for pat in FILENAME_PATTERNS:
        if re.search(pat, low):
            fail(f"nama file terlihat seperti kredensial (pola '{pat}'): {src.name}")

    # Baca isi (harus file teks).
    try:
        raw = src.read_bytes()
        text = raw.decode("utf-8")
    except (UnicodeDecodeError, OSError) as e:
        fail(f"bukan file teks / tidak bisa dibaca: {e}")

    # Penjaga 3: isi seperti kredensial (pindai 64 KB pertama).
    head = text[:65536]
    for pat in CONTENT_PATTERNS:
        if re.search(pat, head, re.IGNORECASE):
            fail(f"isi file terlihat seperti kredensial (pola '{pat}'): {src.name}")

    store = STORE[args.kind]
    store.mkdir(parents=True, exist_ok=True)
    stored_name = unique_name(store, src.name)
    src_hash = sha256_bytes(raw)

    account = args.account.replace('"', "'")
    why = args.why.replace('"', "'")
    header = (
        "---\n"
        'shared_brain: "v1"\n'
        f'source_account: "{account}"\n'
        f'kind: "{args.kind}"\n'
        f'shared_at: "{now_iso()}"\n'
        f'why: "{why}"\n'
        f'sha256_source: "{src_hash}"\n'
        "---\n"
    )
    stored_bytes = (header + text).encode("utf-8")
    stored_hash = sha256_bytes(stored_bytes)
    (store / stored_name).write_bytes(stored_bytes)

    seq = next_seq()
    entry = {
        "seq": seq,
        "ts": now_iso(),
        "account": args.account,
        "kind": args.kind,
        "file": stored_name,
        "sha256": stored_hash,
        "sha256_source": src_hash,
        "why": args.why,
    }
    line = json.dumps(entry, ensure_ascii=False) + "\n"
    with open(LOG, "a", encoding="utf-8") as f:
        if fcntl:
            fcntl.flock(f, fcntl.LOCK_EX)
        f.write(line)
        f.flush()
        if fcntl:
            fcntl.flock(f, fcntl.LOCK_UN)

    # Verifikasi baca-balik: file tersimpan + baris log terakhir.
    back = (store / stored_name).read_bytes()
    if sha256_bytes(back) != stored_hash:
        fail("verifikasi gagal: hash file tersimpan tidak cocok.")
    with open(LOG, "r", encoding="utf-8") as f:
        lines = [l for l in f.read().splitlines() if l.strip()]
    if not lines or json.loads(lines[-1]).get("seq") != seq:
        fail("verifikasi gagal: baris log terakhir tidak cocok.")

    print(f"OK: dibagikan sebagai {args.kind}/{stored_name} (seq {seq})")
    print(f"    sha256 tersimpan: {stored_hash}")
    print(f"    sha256 sumber:   {src_hash}")
    print("    Tercatat di share-log.jsonl dan terverifikasi dengan baca-balik.")


if __name__ == "__main__":
    main()
