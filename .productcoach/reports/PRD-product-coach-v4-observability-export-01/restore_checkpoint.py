#!/usr/bin/env python3
"""Verify/restore the separately transferred, encrypted local-state companion."""

import argparse
import hashlib
import hmac
import json
import pathlib
import subprocess
import tarfile


ITERATIONS = 600000
DOMAIN = b"product-coach-state-transfer-auth-v1"


def digest_file(path, digest):
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def decrypt_command(archive, key):
    return [
        "openssl", "enc", "-d", "-aes-256-cbc", "-pbkdf2",
        "-iter", str(ITERATIONS), "-pass", "file:" + str(key),
        "-in", str(archive),
    ]


def verify(archive, key, metadata):
    info = json.loads(metadata.read_text())
    if info["format"] != "pc-state-transfer.v1" or info["iterations"] != ITERATIONS:
        raise ValueError("Unsupported backup format")
    master = key.read_bytes().strip()
    if len(master) != 64:
        raise ValueError("Wrong key-file format")
    auth_key = hmac.new(master, DOMAIN, hashlib.sha256).digest()
    actual_mac = digest_file(archive, hmac.new(auth_key, digestmod=hashlib.sha256))
    if not hmac.compare_digest(actual_mac, info["ciphertext_hmac_sha256"]):
        raise ValueError("Authentication failed; do not decrypt/extract")
    if digest_file(archive, hashlib.sha256()) != info["ciphertext_sha256"]:
        raise ValueError("Ciphertext checksum mismatch")

    process = subprocess.Popen(decrypt_command(archive, key), stdout=subprocess.PIPE)
    try:
        found = set()
        with tarfile.open(fileobj=process.stdout, mode="r|gz") as source:
            first = source.next()
            if first is None or first.name != "TRANSFER-MANIFEST.json":
                raise ValueError("Missing authenticated file inventory")
            inventory_raw = source.extractfile(first).read()
            if hashlib.sha256(inventory_raw).hexdigest() != info["inventory_sha256"]:
                raise ValueError("Inventory mismatch")
            inventory = json.loads(inventory_raw)
            expected = {item["path"]: item for item in inventory["entries"]}
            links = {item["path"] for item in inventory["entries"]
                     if item["type"] == "symlink"}
            for entry in source:
                # The streaming iterator can return the first member again.
                if entry.name == "TRANSFER-MANIFEST.json":
                    continue
                path = pathlib.PurePosixPath(entry.name)
                if (path.is_absolute() or ".." in path.parts
                        or not path.parts or path.parts[0] != ".productcoach"
                        or any(str(parent) in links for parent in path.parents)):
                    raise ValueError("Unsafe member path: " + entry.name)
                if entry.name in found or entry.name not in expected:
                    raise ValueError("Unexpected/duplicate member: " + entry.name)
                wanted = expected[entry.name]
                found.add(entry.name)
                if entry.isdir() and wanted["type"] == "directory":
                    continue
                if entry.issym() and wanted["type"] == "symlink":
                    if entry.linkname != wanted["target"]:
                        raise ValueError("Symlink mismatch: " + entry.name)
                    continue
                if not entry.isfile() or wanted["type"] != "file":
                    raise ValueError("Unsupported/mismatched member: " + entry.name)
                digest = hashlib.sha256()
                handle = source.extractfile(entry)
                for chunk in iter(lambda: handle.read(1024 * 1024), b""):
                    digest.update(chunk)
                if entry.size != wanted["size"] or digest.hexdigest() != wanted["sha256"]:
                    raise ValueError("File mismatch: " + entry.name)
            if found != set(expected):
                raise ValueError("Missing archived members")
        # Consume any remaining gzip/tar padding before waiting for OpenSSL.
        while process.stdout.read(1024 * 1024):
            pass
        if process.wait() != 0:
            raise ValueError("OpenSSL decryption failed")
    except BaseException:
        process.stdout.close()
        process.kill()
        process.wait()
        raise
    print(json.dumps({"verified": True, "members": len(found),
                      "files": sum(x["type"] == "file" for x in inventory["entries"]),
                      "inventory_sha256": info["inventory_sha256"]}))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", required=True, type=pathlib.Path)
    parser.add_argument("--key", required=True, type=pathlib.Path)
    parser.add_argument("--metadata", required=True, type=pathlib.Path)
    parser.add_argument("--extract-to", type=pathlib.Path,
                        help="New, nonexistent directory; never overwrite a checkout")
    args = parser.parse_args()
    verify(args.archive, args.key, args.metadata)
    if args.extract_to is not None:
        if args.extract_to.exists():
            raise ValueError("Extraction destination already exists")
        args.extract_to.mkdir(parents=True)
        process = subprocess.Popen(decrypt_command(args.archive, args.key),
                                   stdout=subprocess.PIPE)
        try:
            result = subprocess.run(
                ["tar", "-xzf", "-", "-C", str(args.extract_to)],
                stdin=process.stdout,
            )
            process.stdout.close()
            if process.wait() != 0 or result.returncode != 0:
                raise ValueError("Extraction failed; retain the backup")
        except BaseException:
            process.kill()
            process.wait()
            raise
        print("Restored into " + str(args.extract_to.resolve()))
        print("Contains test symlinks: do not dereference them when copying.")


if __name__ == "__main__":
    main()
