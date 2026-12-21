# pwnterm-web (`pwnterm.sh`)

Official website, bilingual landing pages (`/` & `/zh/`), 18-chapter bilingual technical documentation portal (`/docs/` & `/zh/docs/`), AgentReady Markdown twins, and one-line installers (`https://pwnterm.sh/install.sh` & `install.ps1`) for **[PwnTerm](https://github.com/expiol/pwnterm)** (`v3.5.1`).

- **Production**: <https://pwnterm.sh> (Chinese: <https://pwnterm.sh/zh/>)
- **Documentation Portal (18 Chapters × EN/ZH)**: <https://pwnterm.sh/docs/> (Chinese: <https://pwnterm.sh/zh/docs/>)
- **Main CLI Repository**: <https://github.com/expiol/pwnterm>

## Editing & Rebuilding Documentation

All documentation chapters are authored in clean GitHub-Flavored Markdown under `docs-src/en/*.md` and `docs-src/zh/*.md`. Running `scripts/build_docs.py` compiles the 3-column HTML pages, AgentReady `.md` twins, `llms.txt`, `sitemap.xml`, `_headers`, and `.well-known/ai-catalog.json`:

```bash
# 1. Compile docs-src/{en,zh}/*.md -> public/docs/ & public/zh/docs/
python3 scripts/build_docs.py

# 2. Validate all 38 HTML pages, internal links, JSON-LD schemas, and installer scripts
python3 scripts/validate.py

# 3. Preview locally at http://localhost:8080/docs/
python3 -m http.server -d public 8080
```
