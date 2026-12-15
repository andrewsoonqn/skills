---
name: soc-docs
description: Local Markdown mirror of NUS School of Computing documentation (DocHub /cf/ and /buildfac/, mySoC portal pages, public SoCLaaS guides, and linked SoC PDFs). Use before searching the web or asking the user about NUS SoC services, compute cluster, Slurm, GPUs, SSH/VPN, SoCLaaS, rooms/facilities, or student/internship policies.
---

# SoC Docs

Local mirror root: `/Users/andrewsoon/dev/soc-docs/docs/` (1,027 Markdown files).

## Layout

- `docs/cf/` - DocHub Computing Facilities (SoCLaaS, compute cluster, Slurm, GPUs, `stujump`, `skeys`, VPN, Unix/SSH, storage, policies).
- `docs/mysoc/` - Authenticated mySoC pages (`ai/gemini.md`, `eservices.md`, `industry/`, `academic/`, `ug/`, `pg/`, `ugoffice/`, `com3_4/`).
- `docs/buildfac/` - DocHub Building Facilities (rooms, labs, lockers, access).
- `docs/soclaas/` - Public `soclaas.comp.nus.edu.sg` guides (`api`, `codex`, `opencode`, `openclaw`, `hermes`, `qwen`).
- `docs/pdfs/` - Linked SoC PDFs converted via `pdftotext` (`dochub/`, `mysoc/`, `comp/`).

## Usage

- Search with `rg` in `/Users/andrewsoon/dev/soc-docs/docs/` and read matching files directly.
- Check `manifest.json` in each subtree for original source URLs and scrape timestamps.
- If a doc looks stale or missing, check `/Users/andrewsoon/dev/soc-docs/README.md` for refresh commands.
