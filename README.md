# FileVault

[![Python Tests](https://github.com/richardkraus-opendev/simple-filevault-python/actions/workflows/tests.yaml/badge.svg)](https://github.com/richardkraus-opendev/simple-filevault-python/actions/workflows/tests.yaml)

**FileVault** is a secure and easy-to-use CLI tool for file encryption and decryption using **AES-256-GCM** with password-based key derivation. It ensures both **confidentiality and integrity** of your files.

---

## Features

- AES-256 encryption in **GCM mode** (authenticated encryption)
- Password-based key derivation using **PBKDF2** with SHA-256
- Detects tampering: ensures data integrity
- Simple CLI interface with `encrypt` and `decrypt` commands
- Clean, modular Python architecture

---

## Threat Model

### What FileVault protects against

- **Offline attacker with file access** – an attacker who obtains the encrypted
  file but does not know the password cannot read its contents. Breaking this
  requires brute-forcing the password, which is slowed down by PBKDF2
  (100,000 iterations of HMAC-SHA256).
- **Tampering with the ciphertext** – AES-GCM provides authenticated encryption.
  Any modification of the ciphertext, nonce, tag, salt, or magic bytes causes
  decryption to fail with `ValueError`. There is no way to produce a valid
  plaintext from a modified file without the key.
- **Accidental corruption** – bit flips or truncated files are detected by the
  GCM authentication tag.

### What FileVault does NOT protect against

- **Compromised endpoint** – if malware, a keylogger, or an attacker with
  access to the running process is present, the password and plaintext can be
  captured. FileVault is not a defense against a compromised machine.
- **Weak passwords** – PBKDF2 slows down brute-force, but a weak password
  (e.g. `password123`) will still be cracked. Use a strong, unique password
  or a passphrase.
- **Password exposure via CLI** – see [Known Limitations](#known-limitations).
- **Side-channel attacks** – not mitigated (out of scope for this tool).
- **Rubber-hose cryptanalysis** – not mitigated.

---

## Installation


Clone the repository and install in editable mode:

```bash
git clone https://github.com/richardkraus-opendev/simple-filevault-python.git
cd simple-filevault-python

python3 -m venv venv
source venv/bin/activate      # Linux / macOS
# .\venv\Scripts\activate     # Windows

pip install -e .
```

> The -e option installs FileVault in editable mode, so you can run the filevault command directly in the virtual environment.

---

## Usage

 - Encrypt a file:
```bash   
filevault encrypt -f input.txt -p yourpassword
```
 - Decrypt a file:
```bash   
filevault decrypt -f input.txt.enc -p yourpassword
```
### Optional output

Specify a custom output file:
```bash
filevault encrypt -f input.txt -p yourpassword -o secret.enc
```
```bash
filevault decrypt -f secret.enc -p yourpassword -o decrypted.txt
```

---

## Output behavior

Default output if `--output` is not provided:
 - Encryption: adds `.enc` extension
 - Decryption:
   - `.enc` → restores original filename
   - Other → `.dec` is appended

> **Existing output file:** FileVault **does not ask for confirmation** before
overwriting. If the output file already exists, it is overwritten without
prompting. A warning is logged to stderr, but the operation proceeds.

> **Input equals output:** If the output path resolves to the same file as
the input, FileVault **refuses to proceed** and exits with code 1. This
prevents accidentally overwriting the original file in place. Use a
different `-o` path.

---

## Security Properties

| Property | Guarantee |
|---|---|
| Confidentiality | AES-256-GCM |
| Integrity / authenticity | GCM authentication tag (128-bit) |
| Key derivation | PBKDF2-HMAC-SHA256, 100,000 iterations, per-file random salt |
| Nonce | 96-bit random, generated per encryption |
| Key uniqueness | A fresh 256-bit key is derived for every file (unique salt) |
| Determinism | Encryption is randomized – encrypting the same file twice produces different ciphertexts |

---

## File Format

All fields are fixed-size byte arrays.

| Offset | Size | Field | Description |
|---|---|---|---|
| 0 | 10 | Magic | `FILEVAULT\x00` – identifies the file as FileVault-encrypted |
| 10 | 12 | Nonce | Random 96-bit nonce for AES-GCM |
| 22 | 16 | Auth tag | GCM authentication tag (128-bit) |
| 38 | 16 | Salt | Random 128-bit salt for PBKDF2 |
| 54 | N | Ciphertext | AES-256-GCM ciphertext |

Total overhead: **54 bytes** per file.

---

## Known Limitations

These are known weaknesses of the current version.

- **Password is passed via CLI argument.** `-p yourpassword` is visible in
  the process list (`ps aux`), shell history (`~/.bash_history`), and
  potentially in logs. A future version will read the password from stdin
  or via `getpass` prompt.
- **Whole file is loaded into RAM.** This is an intentional design decision,
  it keeps the implementation simple and fast for files up to ~10 GB on a
  typical machine. It does not scale to arbitrarily large files, and it
  requires free RAM equal to the file size.
- **PBKDF2 with 100,000 iterations is below current OWASP guidance**
  (600,000+ for PBKDF2-HMAC-SHA256). This is a deliberate trade-off between
  security and UX. Planned: migrate to Argon2id, which is the current
  recommendation for new applications.
- **No confirmation before overwriting an existing output file.** If the
  output file already exists (and is not the input file), it is overwritten
  after a warning is logged. There is no `--force` flag and no interactive
  prompt. A future version will require `--force`. Overwriting the *input*
  file in place is not possible, see [Output behavior](#output-behavior).
- **No compression.** Files are encrypted as-is. Compress-then-encrypt
  is planned.
- **No file metadata preservation.** File permissions, ownership, and
  timestamps are not preserved. Only the file contents are encrypted.
- **No format version byte.** The magic bytes identify the format, but
  there is no explicit version field. Any future format change will need
  a compatibility strategy.

---

## Design Decisions

- **Why AES-GCM and not AES-CBC?** GCM is an authenticated encryption
  mode (AEAD). It provides both confidentiality and integrity in a single
  primitive, so there is no need for a separate HMAC. CBC would require
  a separate MAC and careful padding handling, which is a common source
  of vulnerabilities.
- **Why PBKDF2 and not Argon2id?** PBKDF2 is available in `pycryptodome`
  out of the box and is widely understood. Argon2id is the better choice
  for new applications (memory-hard, resistant to GPU cracking), but it
  requires an additional dependency. Migrating to Argon2id is on the
  roadmap.
- **Why a per-file random salt?** The salt ensures that the same password
  produces a different key for every file. This prevents precomputation
  attacks and ensures that encrypting the same file twice produces
  different ciphertexts.
- **Why is the whole file loaded into RAM?** Simplicity and speed. For
  files up to ~10 GB on a modern machine this is acceptable.
- **Why the `FILEVAULT\x00` magic bytes?** They allow the tool to reject
  files that were not produced by FileVault, instead of failing with a
  confusing cryptographic error or silently producing garbage.

---

## Testing

### `tests/test_crypto.py`

- `test_successful_encryption_and_decryption_aes` – round-trip: encrypting
  then decrypting returns the original data
- `test_output_starts_with_magic_bytes_aes` – the ciphertext starts with
  the `FILEVAULT\x00` magic header
- `test_encryption_is_randomized_aes` – encrypting the same data twice
  produces different ciphertexts
- `test_tampered_data_raises_error_aes` – modifying one byte of the
  ciphertext causes `decrypt()` to raise `ValueError`
- `test_bad_password_raises_error_aes` – wrong password raises `ValueError`

### `tests/test_file_manager.py`

- `test_successful_write_and_read` – writing bytes and reading them back
  returns the same data
- `test_successful_folder_creation` – writing to a nested path creates
  parent directories
- `test_nonexisting_file` – reading a missing file raises `FileNotFoundError`

### `tests/test_main.py`

- `test_successful_get_output_path` – parametrized: default `.enc`/`.dec`
  extensions and custom `-o` paths
- `test_main_encrypt_success` – full CLI encrypt flow, output starts with
  magic bytes
- `test_main_decrypt_success` – full CLI decrypt flow, output equals
  original plaintext
- `test_main_non_existing_file` – missing input file returns exit code 1
- `test_main_input_path_equals_output_path` – refuses to overwrite the
  input file in place, returns exit code 1

Run the tests with:

```bash
pytest -v
```

Tests are also run automatically on every push and pull request via
GitHub Actions (.github/workflows/tests.yaml).

---

## How AI Was Used in This Project

AI was used as a learning and review assistant. **No production code was
generated by AI**, the goal was to understand the libraries and to
practice Python, not to outsource the implementation.

### Where AI helped

- **Library research** – AI was used to survey available Python
  cryptographic libraries and to compare their trade-offs (e.g.
  `pycryptodome` vs `cryptography`). The final choice was made by me
  after reading the official documentation.
- **Learning the libraries** – AI explained how `pycryptodome`'s
  `AES.new(..., AES.MODE_GCM)`, `encrypt_and_digest()`, and `PBKDF2`
  work, and what the parameters mean. I then wrote the code
  manually and verified behavior with tests.
- **Design review** – AI was asked to review the file format layout
  and the key derivation scheme. It pointed out that the PBKDF2
  iteration count (100,000) is below current OWASP guidance and that
  this should be documented as a known limitation, which it now is.
- **Missing pieces** – AI suggested things that were missing from the
  first iteration, such as tamper detection test cases, a `SECURITY.md`
  file, and the idea of a magic-bytes header. All of these have since
  been implemented.
- **Documentation** – AI helped structure this README and suggested
  which sections a security-focused project should have (threat model,
  known limitations, design decisions). The content was then written and
  fact-checked by me against the source code.
- **Comments and commit messages** – Some code comments and commit
  messages were drafted with AI assistance.

### What was NOT done by AI

- No cryptographic code, no CLI logic, no tests were generated by AI.
- All design decisions (AES-GCM vs CBC, PBKDF2 parameters, per-file
  salt, whole-file-in-RAM trade-off, magic bytes) were made by me
  and are explained in [Design Decisions](#design-decisions).
- Every AI suggestion was reviewed, tested, and understood before being
  accepted.

---

## Roadmap

- [ ] Read password from stdin / `getpass` instead of CLI argument
- [ ] Replace PBKDF2 with Argon2id
- [ ] Compress-then-encrypt (zlib or lzma)
- [ ] Add format version byte
- [ ] Preserve file permissions and timestamps
- [ ] Add `--force` flag for overwriting existing output files

