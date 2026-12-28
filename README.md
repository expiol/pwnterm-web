# pwnterm-web (`pwnterm.sh`)

Official website, bilingual landing pages (`/` & `/zh/`), 18-chapter bilingual documentation portal (`/docs/` & `/zh/docs/`), AgentReady Markdown twins, and one-line installers (`https://pwnterm.sh/install.sh` & `install.ps1`) for **[PwnTerm](https://github.com/expiol/pwnterm)** (`v3.9.1`).

- **Production**: <https://pwnterm.sh> (Chinese: <https://pwnterm.sh/zh/>)
- **Documentation (18 Chapters × EN/ZH)**: <https://pwnterm.sh/docs/> (Chinese: <https://pwnterm.sh/zh/docs/>)
- **CLI Repository**: <https://github.com/expiol/pwnterm>

## Rebuilding & Validating Docs

Author chapters in GitHub-Flavored Markdown under `docs-src/en/*.md` and `docs-src/zh/*.md`, then build and validate:

```bash
python3 scripts/build_docs.py
python3 scripts/validate.py
python3 -m http.server -d public 8080
```
