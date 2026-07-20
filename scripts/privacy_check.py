import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SELF = Path(__file__).resolve()
EXCLUDED_PARTS = {".git", ".venv", "__pycache__", ".pytest_cache", ".ruff_cache"}
DENY_LITERALS = [
    "/" + "Users/",
    "/" + "home/",
    "@" + "andrew.cmu.edu",
    "shawn" + ".xiang",
    "Open" + "Assets",
]
DENY_PATTERNS = {
    "private-key": re.compile(r"BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY"),
    "github-token": re.compile(r"gh[pousr]_[A-Za-z0-9_]{20,}"),
    "openai-key": re.compile(r"sk-[A-Za-z0-9_-]{20,}"),
    "aws-key": re.compile(r"AKIA[0-9A-Z]{16}"),
    "slack-token": re.compile(r"xox[baprs]-[A-Za-z0-9-]{10,}"),
    "email": re.compile(r"(?<![\w.+-])[\w.+-]+@([A-Za-z0-9.-]+\.[A-Za-z]{2,})"),
}
PUBLIC_EMAIL_DOMAINS = {"example.com", "users.noreply.github.com"}


def scan(path: Path) -> list[str]:
    try:
        text = path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        return []
    labels = [f"literal:{value}" for value in DENY_LITERALS if value in text]
    for label, pattern in DENY_PATTERNS.items():
        for match in pattern.finditer(text):
            if label == "email" and match.group(1).lower() in PUBLIC_EMAIL_DOMAINS:
                continue
            labels.append(label)
            break
    return labels


def main() -> int:
    findings: list[str] = []
    for path in ROOT.rglob("*"):
        if not path.is_file() or path.resolve() == SELF:
            continue
        if any(part in EXCLUDED_PARTS for part in path.parts):
            continue
        labels = scan(path)
        if labels:
            findings.append(f"{path.relative_to(ROOT)} ({', '.join(labels)})")
    if findings:
        print("privacy findings: " + "; ".join(findings))
        return 1
    print("privacy check passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
