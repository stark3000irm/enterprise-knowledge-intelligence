"""Provision disposable credentials for a single GitHub-hosted integration job."""
import hashlib
import os
import secrets


def main():
    editor = secrets.token_urlsafe(32)
    reader = secrets.token_urlsafe(32)
    editor_hash = hashlib.sha256(editor.encode()).hexdigest()
    reader_hash = hashlib.sha256(reader.encode()).hexdigest()
    values = {
        "POSTGRES_PASSWORD": secrets.token_urlsafe(32),
        "BENCHMARK_API_KEY": editor,
        "TEST_READER_KEY": reader,
        "API_KEY_HASHES": f"ci:editor:{editor_hash},reader:reader:{reader_hash}",
    }
    with open(os.environ["GITHUB_ENV"], "a", encoding="utf-8") as output:
        for name, value in values.items():
            print(f"::add-mask::{value}", flush=True)
            output.write(f"{name}={value}\n")


if __name__ == "__main__":
    main()
