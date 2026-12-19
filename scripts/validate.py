#!/usr/bin/env python3
"""Pre-deploy static SEO, multi-page docs & asset integrity checks for pwnterm.sh."""

import json
import re
import subprocess
import sys
from pathlib import Path

from build_docs import PAGES

ROOT = Path(__file__).resolve().parent.parent
PUBLIC = ROOT / "public"

REQUIRED_STATIC_FILES = [
    "index.html",
    "index.md",
    "zh/index.html",
    "zh/index.md",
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

REQUIRED_OVERVIEW_IDS = [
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
    html_pages = ["index.html", "zh/index.html"]
    required_files = list(REQUIRED_STATIC_FILES)
    for page in PAGES:
        for lang in ("en", "zh"):
            prefix = "docs" if lang == "en" else "zh/docs"
            rel_dir = prefix if page.slug == "index" else f"{prefix}/{page.slug}"
            html_pages.append(f"{rel_dir}/index.html")
            required_files.append(f"{rel_dir}/index.html")
            required_files.append(f"{rel_dir}/index.md")

    for rel in required_files:
        p = PUBLIC / rel
        if not p.is_file() or p.stat().st_size == 0:
            fail(f"Missing or empty required file: public/{rel}")

    for html_rel in html_pages:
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

        # Verify internal /docs/... links resolve to real built folders
        for href in re.findall(r'href="(/(?:zh/)?docs/[^"#?]*)"', html):
            if href.endswith(".md"):
                target = PUBLIC / href.lstrip("/")
            else:
                target = PUBLIC / href.strip("/") / "index.html"
            if not target.is_file():
                fail(f"public/{html_rel} contains broken internal docs link: {href}")

    for doc_rel in ["docs/index.html", "zh/docs/index.html"]:
        doc_html = (PUBLIC / doc_rel).read_text(encoding="utf-8")
        for sec_id in REQUIRED_OVERVIEW_IDS:
            if f'id="{sec_id}"' not in doc_html:
                fail(f'public/{doc_rel} missing required overview anchor id="{sec_id}"')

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

    print(
        f"[OK] Validated {len(required_files)} files, {len(html_pages)} HTML pages, "
        f"internal doc links, JSON-LD schemas, and installers."
    )


if __name__ == "__main__":
    main()
