# Modifying or replacing the independently packaged libraries

Recipients may modify the libraries for their own use and reverse engineer the
work to debug those modifications, subject to the applicable component terms.
There is no product EULA restricting those rights. Preserve notices and source
availability when redistributing. This document does not promise ABI compatibility
for an arbitrary build, or authorize a producer to replace approved runtime pins.

## Receiver dynamic path

1. Copy the complete source companion and original wheel inputs into a private
   **new** build directory. Check their full hashes against `source-map.json`.
   Keep the reviewed inputs and original images unchanged for rollback/evidence.
2. Select the matching architecture. The wheel's `native-inventory.json` lists
   hashed SONAMEs and DT_NEEDED edges; two distinct com_err libraries are not
   interchangeable. Inspect the ELF machine, exported symbols, symbol versions
   and dependent-library ABI of every replacement before loading it.
3. Use a disposable user-controlled build environment, not the host or a running
   stack. The retained psycopg source includes the extension build system and
   native-lib build recipe. That upstream recipe contains network/package-manager
   operations; **do not run it blindly on the host**. Supply the retained exact
   sources and translate fetch steps to local, hash-checked files in the build
   environment. Preserve the libpq GSS default and socket-directory patches.
4. For amd64 libxcrypt4.5.2, unpack its full source, use the retained
   manylinux `build_utils.sh` hardening/configure flags and `.so.1` recipe:

   ```sh
   sed -E 's/XCRYPT_([0-9.])+/-/g;s/(%chain OW_CRYPT_1.0).*/\1/g' \
     lib/libcrypt.map.in > lib/libcrypt.map.in.modified
   ```

   Compare that file to the retained readable compatibility patch before applying
   it. The `.so.1` configure choices are
   `--disable-xcrypt-compat-files --enable-obsolete-api=glibc
   --enable-hashes=all --disable-werror`, with compatible compiler/linker flags.
   The upstream script first builds `.so.2`, cleans, then builds `.so.1`; retain
   both source and that sequence. For arm64 use its own source RPM/spec/patches.
5. To retain an existing wheel's link names, build an interface-compatible shared
   library with the exact SONAME/filename expected by DT_NEEDED and place it in
   the corresponding `psycopg_binary.libs` directory in an unpacked wheel/private
   site-packages tree. Auditwheel renaming/DT_SONAME changes are packaging
   metadata, not source-version proof. Alternatively rebuild/relink the psycopg
   extension against the modified library and repair all affected dependency
   edges in a recipient-controlled wheel. The retained sources/recipes support
   this route; exact original wheel bytes are not necessary for modification.
6. Build a **new local image/tag** using the receiver Dockerfile and a private
   modified wheel/input lock. Never overwrite the original wheel/approved lock
   or represent the modified artifact as the reviewed package. Python imports
   normal filesystem modules/shared libraries; no product signature check or
   hidden relinking prohibition is imposed on recipient changes.
7. Verify import/load paths, native ABI/version, dependent-library resolution,
   transaction/ack and replay/fault behavior in a recipient-owned test store.
   Compare the complete before/after inventory and retain the modified sources.
   Product Coach's current producer must obtain new artifact/dependency review
   before selecting such an image as a product candidate.

## Independent services and OS libraries

Grafana and PostgreSQL are separate processes. Their exact source archives,
build/install configuration and modifications belong in their own source rows;
the PostgreSQL plugin remains a separately signed upstream artifact. A recipient
may build modified services from the supplied Corresponding Source under the
applicable terms, using a distinct image/tag. The original signed plugin may not
be relabelled as a signed modified plugin.

Image-provided libc/libstdc++/zlib and other libraries need their own source and
replacement instructions/ABI, not the wheel's bundled-library source. Rebuild the
recipient's derivative image with compatible replacements rather than modifying
host system libraries. Never mount project credentials, providers or the Docker
socket into a service for this purpose.

## Verification status

These are practical build/replacement instructions and a normal dynamic linkage
route, not evidence that a replacement was compiled, loaded or tested. The
source-map gate requires separately recorded required-check rows. A draft map
does not certify those checks or complete source/legal closure.
