# Curriculum Vitae — André Luiz Barbosa Nunes da Cunha

Associate Professor · Department of Transportation Engineering (STT) · São Carlos School of Engineering (EESC) · University of São Paulo (USP)

[ORCID](https://orcid.org/0000-0002-0520-0621) · [Lattes](http://lattes.cnpq.br/7996696632908127) · [Google Scholar](https://scholar.google.com.br/citations?user=HI0CQJMAAAAJ) · [LinkedIn](https://www.linkedin.com/in/prof-alcunha/)

## Documents

| Document | Português | English |
|:--|:--|:--|
| **Short CV** (2–4 pages) | [PDF](pdf/ALCunha_CV-Short_PT.pdf) · [MD](cv-short/cv-short_PT.md) | [PDF](pdf/ALCunha_CV-Short_EN.pdf) · [MD](cv-short/cv-short_EN.md) |
| **FAPESP Curriculum Summary** ([template](https://fapesp.br/sumula)) | [PDF](pdf/ALCunha_Sumula-FAPESP_PT.pdf) · [MD](fapesp-sumula/sumula_PT.md) | [PDF](pdf/ALCunha_Sumula-FAPESP_EN.pdf) · [MD](fapesp-sumula/sumula_EN.md) |
| **Full CV** | [PDF](pdf/ALCunha_CV-Full_PT.pdf) · [MD](cv-full/cv-full_PT.md) | [PDF](pdf/ALCunha_CV-Full_EN.pdf) · [MD](cv-full/cv-full_EN.md) |

The PDFs are rebuilt automatically on every push to `main` (GitHub Actions) and keep the same file names, so the links above are permanent.

## Repository structure

```text
cv-short/        Short CV (PT/EN)
fapesp-sumula/   FAPESP Curriculum Summary (PT/EN)
cv-full/         Full CV (PT/EN)
data/            numbers.yaml (generated, single source of all counts) and manual.yaml (funding, citations)
lattes/          Lattes exports (XML/RTF/PDF) — local only, not versioned (they contain personal data)
pdf/             Generated PDFs (versioned)
_build/          Pandoc template, style, Lua filter, build and Lattes tools
old_version/     Previous material, kept for reference
```

## Building locally

Requirements: `pandoc`, `xelatex` + `latexmk` (TeX Live or MiKTeX) and the **Lato** font.

```bash
make            # all PDFs
make short      # short CV only (also: sumula, full)
_build/build.sh cv-short/cv-short_PT.md out.pdf   # a single file
```

### Updating from a new Lattes export

1. Export the Lattes CV as XML and save it in `lattes/` (ignored by git).
2. `make lattes` lists what is in the Lattes but missing from `cv-full/cv-full_PT.md`;
   `python3 _build/lattes_sync.py --apply` inserts those items in chronological order.
3. Review the Portuguese full CV, then run `make numbers`: it regenerates the English full CV
   (`_build/full_en.py`, prose in `_build/en_sections.py`) and recounts every section into `data/numbers.yaml`.
4. `make` rebuilds all PDFs. The short CV and the FAPESP summary read the same numbers through `{{key}}`
   placeholders (e.g. `{{artigos}}`, `{{mest_concl}}`), so all documents always agree.

Funding totals and citation counts are not in the full CV: edit them in `data/manual.yaml`.

Writing conventions (plain Markdown):

- `Period` on one line and `: description` on the next creates the date column.
- `[NAME, A.B.]{.underline}` underlines supervised students.
- `> text` creates a grey note (used for the justifications in the FAPESP summary).
- `{{key}}` is replaced by the value in `data/numbers.yaml` at build time.
- The update date in the footer is set automatically at build time.
