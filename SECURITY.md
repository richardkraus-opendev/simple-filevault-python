# Security Policy

## Supported Versions

Only the latest release receives security fixes.

## Reporting a Vulnerability

If you find a security issue in FileVault, please report it privately by
email instead of opening a public GitHub issue.

- **Contact:** richardkrausbusiness@gmail.com
- **Response time:** I aim to respond within 7 business days.

Please include:

- A description of the issue and its potential impact
- Steps to reproduce (a minimal example is ideal)
- The version of FileVault affected
- Any relevant logs or proof-of-concept code

Please **do not** open a public GitHub issue for security
vulnerabilities. Once the issue is confirmed and a fix is released, I
will credit you in the release notes unless you prefer to remain
anonymous.

## Scope

In scope:

- Cryptographic weaknesses in the encryption or key derivation
- Format parsing bugs
- File handling issues

Out of scope:

- Attacks that require a compromised endpoint (malware, keyloggers)
- Weak passwords chosen by the user
- Side-channel attacks
- Issues already documented in Known Limitations in the README
  ([link](README.md#known-limitations))
