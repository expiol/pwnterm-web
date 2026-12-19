#!/usr/bin/env python3
"""Pre-deploy static SEO, docs & asset integrity checks for pwnterm.sh."""

import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PUBLIC = ROOT / "public"

REQUIRED_FILES = [
    "index.html",
    "index.md",
    "zh/index.html",
    "zh/index.md",
    "docs/index.html",
    "docs/index.md",
    "zh/docs/index.html",
    "zh/docs/index.md",
    "styles.css",
    "site.js",
    "install.sh",
    "install.ps1",
    "favicon.svg",
    "apple-touch-icon.png",
    "og-image-19617851e8d0.png",
    "assets/pwnterm-demo-3444cd35ad2a.gif",
    "assets/pwnterm-demo.gif",
    "assets/pwnterm-wordmark-light.svg",
    "assets/pwnterm-wordmark-dark.svg",
    ".well-known/ai-catalog.json",
    "sitemap.xml",
    "robots.txt",
    "llms.txt",
    "_headers",
]

HTML_PAGES = [
    "index.html",
    "zh/index.html",
    "docs/index.html",
    "zh/docs/index.html",
]

REQUIRED_SEO_PATTERNS = [
    r"<title>.+?</title>",
    r'<meta\s+name="description"\s+content="[^"]{30,}"',
    r'<link\s+rel="canonical"\s+href="https://pwnterm\.sh/[^"]*"',
    r'hreflang="en"',
    r'hreflang="zh-CN"',
    r'hreflang="x-default"',
    r'property="og:image"\s+content="https://pwnterm\.sh/og-image-19617851e8d0\.png"',
    r'name="twitter:card"\s+content="summary_large_image"',
]

REQUIRED_DOC_IDS = [
    "quickstart",
    "architecture",
    "egress",
    "verification",
    "playbooks",
    "browser-fleet",
    "fleet",
    "plugins",
    "security",
]


def fail(msg: str) -> None:
    print(f"[FAIL] {msg}", file=sys.stderr)
    sys.exit(1)


def main() -> None:
    for rel in REQUIRED_FILES:
        p = PUBLIC / rel
        if not p.is_file() or p.stat().st_size == 0:
            fail(f"Missing or empty required file: public/{rel}")

    for html_rel in HTML_PAGES:
        html = (PUBLIC / html_rel).read_text(encoding="utf-8")
        for pat in REQUIRED_SEO_PATTERNS:
            if not re.search(pat, html, flags=re.DOTALL):
                fail(f"public/{html_rel} missing required SEO tag pattern: {pat}")

        blocks = re.findall(
            r'<script\s+type="application/ld\+json">\s*(.*?)\s*</script>',
            html,
            flags=re.DOTALL,
        )
        if not blocks:
            fail(f"public/{html_rel} has no JSON-LD structured data block")
        for idx, raw in enumerate(blocks, 1):
            try:
                json.loads(raw)
            except json.JSONDecodeError as exc:
                fail(f"public/{html_rel} JSON-LD block #{idx} invalid JSON: {exc}")

    for doc_rel in ["docs/index.html", "zh/docs/index.html"]:
        doc_html = (PUBLIC / doc_rel).read_text(encoding="utf-8")
        for sec_id in REQUIRED_DOC_IDS:
            if f'id="{sec_id}"' not in doc_html:
                fail(f"public/{doc_rel} missing required section anchor id=\"{sec_id}\"")

    try:
        json.loads((PUBLIC / ".well-known/ai-catalog.json").read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        fail(f"public/.well-known/ai-catalog.json invalid JSON: {exc}")

    sh_check = subprocess.run(["sh", "-n", str(PUBLIC / "install.sh")], capture_output=True, text=True)
    if sh_check.returncode != 0:
        fail(f"public/install.sh failed POSIX syntax check: {sh_check.stderr}")

    ps_text = (PUBLIC / "install.ps1").read_text(encoding="utf-8")
    for token in ["Get-FileHash", "checksums.txt", "pwnterm-windows-", "SetEnvironmentVariable"]:
        if token not in ps_text:
            fail(f"public/install.ps1 missing required installer guard: {token}")

    print(f"[OK] Validated {len(REQUIRED_FILES)} files, {len(HTML_PAGES)} HTML pages, docs anchors, JSON-LD schemas, and installers.")


if __name__ == "__main__":
    main()
