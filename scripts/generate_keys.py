"""
SSH Host Key Generator
=======================
Generates RSA and Ed25519 host keys for the honeypot.
The server.py auto-generates keys on startup, but you can also
pre-generate them with this script.

Usage:
    python scripts/generate_keys.py
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dotenv import load_dotenv
load_dotenv()


def main():
    import paramiko

    keys_path = os.getenv("SSH_KEYS_PATH", "./ssh_keys")
    os.makedirs(keys_path, exist_ok=True)

    rsa_key_path = os.path.join(keys_path, "ssh_host_rsa_key")

    if os.path.exists(rsa_key_path):
        print(f"[!] RSA key already exists at {rsa_key_path}")
        overwrite = input("    Overwrite? [y/N]: ").strip().lower()
        if overwrite != "y":
            print("    Skipping RSA key generation.")
            return

    print("[*] Generating 2048-bit RSA host key...")
    rsa_key = paramiko.RSAKey.generate(bits=2048)
    rsa_key.write_private_key_file(rsa_key_path)
    print(f"[+] RSA key saved to: {rsa_key_path}")

    # Display fingerprint
    import base64, hashlib
    key_data = base64.b64decode(rsa_key.get_base64())
    fingerprint = hashlib.md5(key_data).hexdigest()
    formatted = ":".join(fingerprint[i:i+2] for i in range(0, len(fingerprint), 2))
    print(f"    Fingerprint (MD5): {formatted}")
    print("\n✅ Host key generation complete.")


if __name__ == "__main__":
    main()
