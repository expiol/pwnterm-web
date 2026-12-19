# pwnterm-web (`pwnterm.sh`)

Official website, bilingual landing pages (`/` & `/zh/`), 9-chapter technical documentation portal (`/docs/` & `/zh/docs/`), AgentReady Markdown twins, and one-line installers (`https://pwnterm.sh/install.sh` & `install.ps1`) for **[PwnTerm](https://github.com/expiol/pwnterm)** (`v3.5.0`).

- **Production**: <https://pwnterm.sh> (Chinese: <https://pwnterm.sh/zh/>)
- **Technical Docs**: <https://pwnterm.sh/docs/> (Chinese: <https://pwnterm.sh/zh/docs/>)
- **Installer**: `curl -fsSL https://pwnterm.sh/install.sh | sh`
- **Main CLI Repository**: <https://github.com/expiol/pwnterm>

## Directory Structure

```text
pwnterm-web/
├── public/                                   # Static root deployed directly to Cloudflare Pages
│   ├── index.html / index.md                 # English landing page + Markdown twin
│   ├── zh/index.html / zh/index.md           # Simplified Chinese landing page + Markdown twin
│   ├── docs/index.html / docs/index.md       # English v3.5.0 technical architecture manual
│   ├── zh/docs/index.html / zh/docs/index.md # Simplified Chinese v3.5.0 technical manual
│   ├── styles.css / site.js                  # Zero-dependency editorial & documentation UI
│   ├── install.sh / install.ps1              # macOS/Linux POSIX & Windows PowerShell installers
│   ├── assets/pwnterm-demo-3444cd35ad2a.gif  # v3.5.0 terminal workflow demo
│   ├── assets/pwnterm-wordmark-{light,dark}.svg # README light/dark wordmark banners
│   ├── og-image-19617851e8d0.png             # 1200x630 social preview card
│   ├── .well-known/ai-catalog.json           # AgentReady resource catalog
│   ├── sitemap.xml / robots.txt / llms.txt   # Search & AI crawler indexes
│   └── _headers                              # Cloudflare Pages security, Link & cache headers
├── scripts/
│   └── validate.py                           # Pre-deploy SEO, JSON-LD, docs & installer validator
└── .github/workflows/
    └── deploy.yml                            # Auto-validate & deploy on PR and push/merge to main
```

## Local Preview & Validation

```bash
# Validate SEO meta tags, JSON-LD structured data, docs anchors, assets, and installer scripts
python3 scripts/validate.py

# Serve locally at http://localhost:8080
python3 -m http.server -d public 8080
```
