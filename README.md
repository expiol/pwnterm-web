# pwnterm-web (`pwnterm.sh`)

Official website, bilingual landing page (`/` & `/zh/`), SEO metadata, and one-line installer (`https://pwnterm.sh/install.sh`) for **[PwnTerm](https://github.com/expiol/pwnterm)**.

- **Production**: <https://pwnterm.sh> (Chinese: <https://pwnterm.sh/zh/>)
- **Installer**: `curl -fsSL https://pwnterm.sh/install.sh | sh`
- **Main CLI Repository**: <https://github.com/expiol/pwnterm>

## Directory Structure

```text
pwnterm-web/
├── public/                     # Static root deployed directly to Cloudflare Pages
│   ├── index.html              # English landing page (JSON-LD, Open Graph, hreflang)
│   ├── zh/index.html           # Simplified Chinese landing page (/zh/)
│   ├── styles.css              # Zero-dependency terminal UI stylesheet
│   ├── install.sh              # POSIX one-line installer script (/install.sh)
│   ├── assets/pwnterm-demo-640a46c849b9.gif  # Terminal workflow demo
│   ├── assets/pwnterm-demo.gif               # Legacy alias
│   ├── og-image-19617851e8d0.png             # 1200x630 social preview card
│   ├── og-image.png                          # Legacy alias
│   ├── favicon.svg             # Vector terminal icon
│   ├── apple-touch-icon.png    # 180x180 iOS icon
│   ├── sitemap.xml             # Bilingual XML sitemap with xhtml:link alternates
│   ├── robots.txt              # Crawler directives
│   ├── llms.txt                # Structured product summary for AI search engines
│   └── _headers                # Cloudflare Pages security & cache headers
├── scripts/
│   └── validate.py             # Pre-deploy SEO, JSON-LD & POSIX shell validator
└── .github/workflows/
    └── deploy.yml              # Auto-validate & deploy on PR and push/merge to main
```

## Local Preview & Validation

```bash
# Validate SEO meta tags, JSON-LD structured data, assets, and install.sh syntax
python3 scripts/validate.py

# Serve locally at http://localhost:8080
python3 -m http.server -d public 8080
```

## Automatic Deployment (CI/CD)

1. **Pull Requests → Preview URL**: Opening or updating a PR against `main` runs `scripts/validate.py` and deploys an isolated Cloudflare Pages preview environment (`https://<branch>.pwnterm.pages.dev`).
2. **Push / Merge to `main` → Production (`https://pwnterm.sh`)**: Merging a PR or pushing directly to `main` automatically deploys `public/` to Cloudflare Pages production (`https://pwnterm.sh` & `https://pwnterm.sh/zh/`).

Required GitHub Actions repository secrets:
- `CLOUDFLARE_API_TOKEN` — Cloudflare API Token with `Account > Cloudflare Pages > Edit`
- `CLOUDFLARE_ACCOUNT_ID` — Cloudflare Account ID
