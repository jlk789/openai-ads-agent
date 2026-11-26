"""Load OPENAI_API_KEY from the local .env file without printing it."""
import os, pathlib

def load_env(path=None):
    p = pathlib.Path(path or pathlib.Path(__file__).resolve().parent.parent / ".env")
    if p.exists():
        for line in p.read_text(encoding="utf-8-sig").splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip())
    if not os.environ.get("OPENAI_API_KEY"):
        raise SystemExit("OPENAI_API_KEY missing: add it to .env")
