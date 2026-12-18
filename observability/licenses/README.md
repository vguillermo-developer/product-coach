# Observability source companion

This package separates Product Coach's stdlib helpers, independently running
Grafana/PostgreSQL, and the container-only receiver dependencies. It does not
relicense Product Coach or consumer-project artifacts. Existing Docker and
coding-agent hosts are not redistributed.

`source-map.json` is the explicit reviewed input map, not a vulnerability scan or
an assertion that a partial upstream SBOM is complete. `native-inventory.json`
enumerates approved receiver-wheel ELF members and their declared dependency
edges without executing them. External image libraries need their own exact
image/package/source mapping. Static dependency edges alone do not prove which
libraries a running process loaded.

Sources, complete notices and build/patch recipes must accompany the runtime
distribution at an equivalent accessible location. The companion keeps complete
archives, not merely links to mutable branches or three selected license files.
Retain all original file-specific notices inside them. A `SOURCE-CHECK.json`
with unresolved rows or `INCOMPLETE-NOT-FOR-DISTRIBUTION` is a draft and cannot
satisfy the source/native prerequisite or authorize runtime distribution.

Special obligations remain distinct:

- Grafana and its PostgreSQL plugin: retain AGPLv3 notices and exact Corresponding
  Source, modifications and build/install scripts. A modified remotely
  interacting AGPL component must offer corresponding source as applicable.
  Never publish private observations or consumer data as "source".
- Psycopg/binary: LGPL3 with incorporated GPL3, complete library/source/notices
  and practical replacement/rebuild rights. Do not prohibit modification for
  personal use or reverse engineering to debug library modifications.
- amd64 libcrypt is **libxcrypt4.5.2**, not glibc. Its overall license is
  LGPL2.1-or-later with file-specific terms. Retain the whole source archive,
  LICENSING, COPYING.LIB, AUTHORS and all source-file notices, plus the manylinux
  glibc-compatibility symbol-map patch, actual build script/helpers and enumerated
  packaging metadata transformation.
- arm64 libxcrypt is the separately mapped AlmaLinux4.1.1-6.el8 source package;
  never use the amd64 source/patch as its substitute.
- libpq, OpenSSL, Kerberos (including its separate com_err), OpenLDAP, SASL,
  keyutils, e2fsprogs com_err, protobuf/upb and all bundled/image dependencies
  retain their respective notices/terms. Source-package umbrella licenses must
  not be assigned blindly to one embedded library.

`REPLACEMENT.md` describes the dynamic-library/source path. Source identification,
packaging verification, actual runtime tests, legal review and whole-product
acceptance are separate evidence. No signed publication attestation, complete
clean-room build or byte-for-byte reproduction is asserted.
