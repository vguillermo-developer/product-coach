#!/usr/bin/env python3
"""Generate the receiver's explicit source map from checked source inputs.

Build-time only. Complete archives retain file-specific notices and bundled
patches; extracted notices/recipes are convenient additional copies, not a
replacement for those archives. No native code or upstream build script runs.
"""
import argparse
import hashlib
import io
import json
from pathlib import Path
import subprocess
import tarfile

from native_inventory import inventory

# These are source identities, NOT replacement runtime dependencies or wheel
# locks. The approved wheel/pip manager lock remains unchanged.
SOURCES = {
    "psycopg": ("3.3.10", "psycopg-3.3.10.tar.gz",
                "88d7bdf67b30d82fb90201b5845bfd9cac3801f7b26e22b779dcd2ea0b1d282f",
                "LGPL-3.0-only; incorporated GPL-3.0 terms also supplied"),
    "protobuf": ("7.37.0", "protobuf-7.37.0.tar.gz",
                 "0d80590cc4d9a7b0ef96537fe9e4dcb5abc9219eea11c8f1db59156940a8ea68",
                 "BSD-3-Clause; retain bundled upb/utf8_range file notices"),
    "libpq": ("18.7", "postgres-REL_18_7.tar.gz",
              "45f3415b3de739c02d44e2f753867f20896412ba7856a145e6865dd96a73e2a4", "PostgreSQL"),
    "openssl": ("3.5.10", "openssl-openssl-3.5.10.tar.gz",
                "e828336126e9435ae3a2e066efc0b1c9126a3bfe253454d34d2571d998cac8c1", "Apache-2.0"),
    "kerberos": ("1.22.2", "krb5-1.22.2.tar.gz",
                 "3243ffbc8ea4d4ac22ddc7dd2a1dc54c57874c40648b60ff97009763554eaf13",
                 "MIT and file-specific terms in complete NOTICE"),
    "openldap": ("2.6.16", "openldap-2.6.16.tgz",
                 "8d8452bc3f56aa7a392c62dd377733f83d1314eed6c52fe44028439a3bb4df18",
                 "OpenLDAP-2.8 and file-specific terms"),
    "amd64-libxcrypt": ("4.5.2", "libxcrypt-4.5.2.tar.xz",
                        "71513a31c01a428bccd5367a32fd95f115d6dac50fb5b60c779d5c7942aec071",
                        "LGPL-2.1-or-later overall; complete LICENSING/file notices"),
    "amd64-sasl": ("2.1.26-24.el7_9", "cyrus-sasl-2.1.26-24.el7_9.src.rpm",
                   "c49472bd08c6060f53a9dace005b81cf466836790d2dcb407a536820f6319e77",
                   "BSD with advertising; complete source notices"),
    "arm64-sasl": ("2.1.27-6.el8_5", "cyrus-sasl-2.1.27-6.el8_5.src.rpm",
                   "f388fd13b3b10aec374f61bc1753b19ae019b0ab4937bf9bd9cbdf0f445c079a",
                   "BSD with advertising; complete source notices"),
    "amd64-keyutils": ("1.5.8-3.el7", "keyutils-1.5.8-3.el7.src.rpm",
                       "eff16e16f707fd28436afe4cf7b7c2e34b9f827e7f6beacf3c6eecbf74e9f850",
                       "Library LGPL-2.0-or-later; source tools GPL-2.0-or-later"),
    "arm64-keyutils": ("1.5.10-9.el8", "keyutils-1.5.10-9.el8.src.rpm",
                       "13fec652f642858757755b64195189abef7c0ff8025e9807ddba467e4ad8fbb6",
                       "Library LGPL-2.0-or-later; source tools GPL-2.0-or-later"),
    "amd64-e2fs-com-err": ("1.42.9-19.el7", "e2fsprogs-1.42.9-19.el7.src.rpm",
                          "718f64bd465d1770eaf6490157a861d3dba2846b4a636a67d27bd4d38e6b86cf",
                          "com_err MIT; retain complete source's other component notices"),
    "arm64-e2fs-com-err": ("1.45.6-7.el8_10", "e2fsprogs-1.45.6-7.el8_10.src.rpm",
                          "7042d97c138a6b6c8d5a9282bf9bb736f8d377d4055fe0da2e0d3f459141b2a0",
                          "com_err MIT; retain complete source's other component notices"),
    "arm64-libxcrypt": ("4.1.1-6.el8", "libxcrypt-4.1.1-6.el8.src.rpm",
                        "3c492b21903329f611e7945134ed851beb2f8a38a2909109fb94c5fa20ae08bb",
                        "LGPL-2.1-or-later overall per LICENSING; BSD/Public Domain/file-specific terms retained"),
}
RPM_CONTENTS = {
    "amd64-sasl": ("cyrus-sasl-2.1.26-nodlcompatorsrp.tar.gz", "cyrus-sasl.spec", "cyrus-sasl-2.1.26"),
    "arm64-sasl": ("cyrus-sasl-2.1.27-nodlcompatorsrp.tar.gz", "cyrus-sasl.spec", "cyrus-sasl-2.1.27"),
    "amd64-keyutils": ("keyutils-1.5.8.tar.bz2", "keyutils.spec", "keyutils-1.5.8"),
    "arm64-keyutils": ("keyutils-1.5.10.tar.bz2", "keyutils.spec", "keyutils-1.5.10"),
    "amd64-e2fs-com-err": ("e2fsprogs-1.42.9.tar.xz", "e2fsprogs.spec", "e2fsprogs-1.42.9"),
    "arm64-e2fs-com-err": ("e2fsprogs-1.45.6.tar.xz", "e2fsprogs.spec", "e2fsprogs-1.45.6"),
    "arm64-libxcrypt": ("libxcrypt-4.1.1.tar.gz", "libxcrypt.spec", "libxcrypt-4.1.1"),
}


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def generate(root, wheels, sources, crypt):
    assets, components = {}, {}

    def asset(key, filename, raw, category):
        destination = sources / filename
        if destination.exists() and destination.read_bytes() != raw:
            raise ValueError("retained_source_asset_conflict")
        if not destination.exists():
            destination.write_bytes(raw)
        assets[key] = {"filename": filename, "sha256": digest(raw), "category": category}
        return key

    archives = {}
    for key, (version, filename, expected, license_name) in SOURCES.items():
        path = sources / filename
        if key == "amd64-libxcrypt" and not path.exists():
            raw = (crypt / filename).read_bytes()
            if digest(raw) != expected:
                raise ValueError("accepted_crypt_source_hash_mismatch")
            path.write_bytes(raw)
        if path.is_symlink() or digest(path.read_bytes()) != expected:
            raise ValueError("source_hash_mismatch")
        assets[key + "-source"] = {"filename": filename, "sha256": expected, "category": "sources"}
        component = {"id": key, "version": version, "license": license_name,
                     "source_assets": [key + "-source"], "notice_assets": [], "recipe_assets": [],
                     "mapping_basis": "Approved wheel + exact tagged native build recipe; source/file notices retained.",
                     "status": "mapped", "native_files": []}
        if key in RPM_CONTENTS:
            inner, spec, prefix = RPM_CONTENTS[key]
            nested = subprocess.check_output(["tar", "-xOf", str(path), inner], timeout=10)
            archive = tarfile.open(fileobj=io.BytesIO(nested))
            recipe = subprocess.check_output(["tar", "-xOf", str(path), spec], timeout=10)
            component["recipe_assets"].append(asset(key + "-spec", key + ".spec", recipe, "recipes"))
            component["mapping_basis"] = (
                "Bundled auditwheel SBOM exact distro package version plus matching source RPM/spec; "
                "RPM contains full distribution patch stack. Not a byte-reproducible build claim.")
            if "sasl" in key:
                names = ["COPYING", "AUTHORS"]
            elif "keyutils" in key:
                names = ["LICENCE.LGPL", "LICENCE.GPL", "keyutils.c"]
            elif "e2fs" in key:
                names = ["lib/et/com_err.c", "lib/et/error_message.c"]
            else:
                names = ["COPYING.LIB", "LICENSING", "AUTHORS"]
        else:
            archive = tarfile.open(path)
            prefix = archive.getmembers()[0].name.split("/")[0]
            names = {
                "psycopg": ["LICENSE.txt"],
                "protobuf": ["LICENSE", "utf8_range/utf8_range.c"],
                "libpq": ["COPYRIGHT"],
                "openssl": ["LICENSE.txt"],
                "kerberos": ["NOTICE"],
                "openldap": ["LICENSE", "COPYRIGHT"],
                "amd64-libxcrypt": ["LICENSING", "COPYING.LIB", "AUTHORS"],
            }[key]
        archives[key] = (archive, prefix)
        for i, name in enumerate(names):
            member = prefix + "/" + name
            body = archive.extractfile(member).read()
            component["notice_assets"].append(asset(
                key + "-notice-" + str(i), key + "-" + name.replace("/", "-") + ".txt", body, "notices"))
        components[key] = component
    try:
        archive, prefix = archives["psycopg"]
        recipe = archive.extractfile(prefix + "/tools/ci/build_libpq.sh").read()
        recipe_id = asset("native-libpq-recipe", "psycopg-3.3.10-build_libpq.sh", recipe, "recipes")
        for key in ("libpq", "openssl", "kerberos", "openldap"):
            components[key]["recipe_assets"].append(recipe_id)
        for key, member, suffix in (
                ("psycopg", "psycopg_c/pyproject.toml", "pyproject.toml"),
                ("psycopg", "psycopg_c/build_backend/psycopg_build_ext.py", "build_ext.py"),
                ("psycopg", "psycopg_c/build_backend/cython_backend.py", "cython_backend.py"),
                ("psycopg", "tools/ci/wheel_linux_before_all.sh", "wheel_before_all.sh"),
                ("psycopg", ".github/workflows/packages-bin.yml", "packages-bin.yml"),
                ("protobuf", "setup.py", "setup.py")):
            a, prefix = archives[key]
            components[key]["recipe_assets"].append(asset(
                key + "-build-" + suffix.replace("_", "-"), key + "-" + suffix,
                a.extractfile(prefix + "/" + member).read(), "recipes"))
        for key, filename in (
                ("crypt-install", "layer13-install-libxcrypt.sh"),
                ("crypt-build-utils", "layer02-build_utils.sh"),
                ("crypt-so1-patch", "libxcrypt-4.5.2-manylinux-so1.patch"),
                ("auditwheel-repair", "auditwheel-6.7.0-wheel_abi.py"),
                ("auditwheel-patcher", "auditwheel-6.7.0-patcher.py"),
                ("auditwheel-hash", "auditwheel-6.7.0-hashfile.py")):
            components["amd64-libxcrypt"]["recipe_assets"].append(
                asset(key, filename, (crypt / filename).read_bytes(), "recipes"))
        components["amd64-libxcrypt"]["mapping_basis"] = (
            "Immutable manylinux library/full source hash and normalized ELF comparison:19 identical sections, "
            "equivalent symbols, only enumerated packaging metadata changes, zero unexplained changed bytes. "
            "Not signed publication provenance or source-build reproducibility.")
        for key, filename, expected in (
                ("auditwheel-notice", "auditwheel-6.7.0-LICENSE",
                 "6c82c42d1770fe7595c526882efe6dd28bcde32a1079be369d6d6bd73b653f9b"),
                ("manylinux-notice", "manylinux-LICENSE-7d8f7841a619794a19426e42b779567a68314439.txt",
                 "ccfa95da478e5e0a9f9a09a29974ccac13997d864699eee22175db1eace1a73d")):
            raw = (sources / filename).read_bytes()
            if digest(raw) != expected:
                raise ValueError("build_recipe_notice_hash_mismatch")
            components["amd64-libxcrypt"]["notice_assets"].append(
                asset(key, filename, raw, "notices"))
        for arch, target in inventory(root, wheels)["targets"].items():
            for row in target["native_files"]:
                name = row["member"]
                if name.startswith("google/"):
                    key = "protobuf"
                elif name.startswith("psycopg_binary/"):
                    key = "psycopg"
                elif "/libcom_err-" in name:
                    key = "kerberos" if name.endswith(".so.3.0") else arch + "-e2fs-com-err"
                elif "/libcrypt-" in name:
                    key = arch + "-libxcrypt"
                elif "/libsasl2-" in name:
                    key = arch + "-sasl"
                elif "/libkeyutils-" in name:
                    key = arch + "-keyutils"
                elif "/libpq-" in name:
                    key = "libpq"
                elif "/libcrypto-" in name or "/libssl-" in name:
                    key = "openssl"
                elif "/libldap-" in name or "/liblber-" in name:
                    key = "openldap"
                elif any("/" + label in name for label in ("libgssapi_krb5-", "libk5crypto-", "libkrb5-", "libkrb5support-")):
                    key = "kerberos"
                else:
                    raise ValueError("unmapped_native_component")
                components[key]["native_files"].append(
                    {"architecture": arch, "wheel": row["wheel"], "member": name, "sha256": row["sha256"]})
        # LGPL3 incorporates GPL3. Do not silently call one notice the pair.
        # A separately acquired exact license text is mandatory before closure.
        for key, filename in (("gpl3", "GPL-3.0.txt"),):
            path = sources / filename
            if path.is_file():
                raw = path.read_bytes()
                if digest(raw) != "3972dc9744f6499f0f9b2dbf76696f2ae7ad8af9b23dde66d6af86c9dfb36986":
                    raise ValueError("gpl3_license_text_hash_mismatch")
                components["psycopg"]["notice_assets"].append(asset(key, filename, raw, "notices"))
        return {"schema": "pc_observability_sources.v1", "assets": assets,
                "components": [components[key] for key in sorted(components)], "external_libraries": [],
                "other_required_rows": [
                    {"id": name, "status": "pending", "evidence": ""}
                    for name in ("image-source-closure-both-targets", "independent-service-corresponding-source",
                                 "lgpl3-incorporated-gpl3-text", "source-companion-integration",
                                 "dynamic-replacement-checks")]}
    finally:
        for archive, _ in archives.values():
            archive.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("root", "wheels", "sources", "crypt"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--merge-existing", action="store_true")
    args = parser.parse_args()
    value = generate(args.root, args.wheels, args.sources, args.crypt)
    target = args.root / "observability/licenses/source-map.json"
    if args.merge_existing:
        existing = json.loads(target.read_text())
        if existing["schema"] != value["schema"]:
            raise ValueError("source_map_schema_mismatch")
        existing["assets"].update(value["assets"])
        components = {row["id"]: row for row in existing["components"]}
        components.update({row["id"]: row for row in value["components"]})
        existing["components"] = [components[key] for key in sorted(components)]
        # Regeneration invalidates producer check status; do not retain a stale
        # positive gate against changed component metadata.
        existing["other_required_rows"] = value["other_required_rows"]
        value = existing
    target.write_text(
        json.dumps(value, sort_keys=True, indent=2) + "\n")
