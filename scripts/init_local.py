"""Create local development settings once. Run from the repository root."""
import hashlib
import os
import secrets
from pathlib import Path


def main():
    if not Path("compose.yaml").is_file():
        raise SystemExit("Run this command from the repository root.")
    key = secrets.token_urlsafe(32)
    digest = hashlib.sha256(key.encode()).hexdigest()
    try:
        fd = os.open(".env", os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    except FileExistsError:
        raise SystemExit("Existing .env preserved. See docs/deployment.md for rotation.") from None
    with os.fdopen(fd, "w", encoding="utf-8") as config:
        config.write("POSTGRES_USER=eki\nPOSTGRES_DB=eki\n")
        config.write(f"POSTGRES_PASSWORD={secrets.token_urlsafe(32)}\n")
        config.write(f"API_KEY_HASHES=local:editor:{digest}\n")
    print("Save this editor key privately. It will only be shown once.")
    print(key)


if __name__ == "__main__":
    main()
