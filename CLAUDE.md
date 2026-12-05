# CLAUDE.md — robotika-tanpa-lab (PUBLIC)

Free, public part of "Lab Robotika Tanpa Lab": an Indonesian-language, simulation-first
robotics & AI course (ROS 2 Jazzy + Gazebo Harmonic on ordinary laptops, no Isaac Sim).
This repo holds the README, syllabus, Modul 0–2 with exercises and solutions,
`course/kode/cek_lab.sh`, the `rtl_dasar` ROS 2 package, the LaTeX template and build script.

## Rules
- Course material is written in **Bahasa Indonesia**; discussion in English.
- Schedules in course material are in **WIB**.
- This repo is public: keep it to free course material only. **No prices, no business,
  sales or planning documents.** Use `\tbd{harga}` in LaTeX and "TBD" in Markdown where a
  price would appear.
- Before every push: `git grep -InE 'Rp|[0-9]{1,3}(\.[0-9]{3}){2,}'` (text files) and the same
  pattern over `pdftotext` output of every committed PDF must return nothing relevant — stop
  and ask if they do. (Plain `git grep` without `-I` falsely matches compressed PDF bytes.)
- `latex/rtl.cls` and `scripts/build-pdf.sh` here are the **source of truth** for the
  template; other repos copy them (no submodules).
- All documents use `latex/rtl.cls`; build with `./scripts/build-pdf.sh` (outputs to `pdf/`).
  The GitHub Action is manual-only; commit built PDFs.
- Code: ROS 2 Jazzy, Python `rclpy`, ament_python. Test on real ROS 2 before committing;
  `colcon test` / flake8 must pass.
- Ask before big decisions (naming, tools, licenses) and before anything destructive
  (force-push, deleting files).
- After each deliverable: commit, push, and summarise the change in 1–2 lines.
- Licenses: MIT for code (`LICENSE`), CC BY-NC 4.0 for lesson text/PDFs (`LICENSE-CONTENT.md`).

## Web (`web/`)
- Astro 7 static site, bilingual `/id/` + `/en/`. Lesson text is read from `course/` (single
  source); never copy lesson text into `web/`. Rendering: `web/src/lib/markdown.ts`
  (own unified pipeline, not Astro's markdown processor).
- UI strings in `web/src/i18n/ui.ts`; module list/EN titles in `web/src/lib/kurikulum.ts`.
- Site brand is **Lemurion Edubot** (by Lemurion Robotics); "Lab Robotika Tanpa Lab" is the course name.
- Contact on the site is LinkedIn only — never put an email address on the site (spam).
- Build: `cd web && npm run build`. Hosting target: Cloudflare Pages (root `web`, output `dist`).
