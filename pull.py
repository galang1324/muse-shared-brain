#!/usr/bin/env python3
"""pull.py — tarik item baru dari Shared Brain ke folder akun sendiri.

- Hanya menyalin entri log dengan seq > --since.
- Memeriksa sha256 tiap file terhadap log SEBELUM dan SESUDAH menyalin.
  Hash tidak cocok = file tidak disalin.
- Tidak pernah menimpa file yang sudah ada: kalau isi sama, dilewati;
  kalau isi berbeda, disimpan dengan nama -v2, -v3, ...
- Folder tujuan HARUS berada di dalam folder akun (--account-dir).
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
STORE = {"skill": ROOT / "skills", "knowledge": ROOT / "knowledge"}
LOG = ROOT / "share-log.jsonl"


def sha256_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def fail(msg):
    print(f"DITOLAK: {msg}", file=sys.stderr)
    sys.exit(1)


def load_log():
    if not LOG.exists():
        return []
    entries = []
    for line in LOG.read_text(encoding="utf-8").splitlines():
        if line.strip():
            entries.append(json.loads(line))
    return entries


def unique_name(target: Path, name: str) -> str:
    if not (target / name).exists():
        return name
    stem, suffix = Path(name).stem, Path(name).suffix
    v = 2
    while (target / f"{stem}-v{v}{suffix}").exists():
        v += 1
    return f"{stem}-v{v}{suffix}"


def main():
    ap = argparse.ArgumentParser(description="Tarik item baru dari Shared Brain.")
    ap.add_argument("--account", required=True, help="Nama akun penarik, mis. acct-b")
    ap.add_argument("--account-dir", required=True, help="Folder akun penarik")
    ap.add_argument("--target", required=True, help="Folder tujuan di dalam folder akun")
    ap.add_argument("--since", type=int, default=0, help="Ambil item dengan seq > nilai ini")
    ap.add_argument("--list", action="store_true", help="Hanya tampilkan item baru, jangan salin")
    args = ap.parse_args()

    target = Path(args.target).resolve()
    acct_dir = Path(args.account_dir).resolve()
    if not (str(target) == str(acct_dir) or str(target).startswith(str(acct_dir) + "/")):
        fail(f"folder tujuan di luar folder akun: {target}")

    entries = [e for e in load_log() if e.get("seq", 0) > args.since]
    if not entries:
        print(f"Tidak ada item baru sejak seq {args.since}.")
        return

    print(f"Ada {len(entries)} item baru sejak seq {args.since}:")
    for e in entries:
        print(f"  seq {e['seq']} | {e['account']} | {e['kind']} | {e['file']} | {e.get('why', '')}")
    if args.list:
        return

    target.mkdir(parents=True, exist_ok=True)
    ok = skipped = failed = 0
    handled_seqs = []
    for e in entries:
        if e.get("kind") not in STORE:
            print(f"  .. seq {e['seq']}: entri '{e.get('kind')}' bukan file, dilewati.")
            handled_seqs.append(e["seq"])
            continue
        src = STORE[e["kind"]] / e["file"]
        if not src.is_file():
            print(f"  !! seq {e['seq']}: file store hilang: {src} — LEWATI.")
            failed += 1
            continue
        if sha256_file(src) != e["sha256"]:
            print(f"  !! seq {e['seq']}: hash store tidak cocok dengan log — LEWATI (tidak disalin).")
            failed += 1
            continue
        dest_name = e["file"]
        dest = target / dest_name
        if dest.exists():
            if sha256_file(dest) == e["sha256"]:
                print(f"  -- seq {e['seq']}: {dest_name} sudah ada dan sama, dilewati.")
                skipped += 1
                handled_seqs.append(e["seq"])
                continue
            dest_name = unique_name(target, dest_name)
            dest = target / dest_name
            print(f"  .. seq {e['seq']}: nama sudah dipakai isi berbeda, disimpan sebagai {dest_name}.")
        dest.write_bytes(src.read_bytes())
        if sha256_file(dest) != e["sha256"]:
            print(f"  !! seq {e['seq']}: verifikasi salinan gagal: {dest_name}")
            failed += 1
            continue
        print(f"  OK seq {e['seq']}: {dest_name} terverifikasi (sha256 cocok).")
        ok += 1
        handled_seqs.append(e["seq"])

    if handled_seqs:
        (target / ".pull-state.json").write_text(
            json.dumps({"last_seq": max(handled_seqs), "account": args.account}, indent=2),
            encoding="utf-8",
        )
    print(f"Selesai: {ok} ditarik + terverifikasi, {skipped} dilewati (sudah ada), {failed} gagal.")


if __name__ == "__main__":
    main()
