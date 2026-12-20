# Validation checklist

Checked on **20 December 2026**. This is a local delivery; the public profile has
not been changed. Deployment-dependent items remain unchecked below.

## Completed

- [x] **44 SVG files / 22 light-dark pairs.** Every file parses as SVG XML,
  includes a scalable viewBox, descriptive title and description, and a matching
  theme variant. All 44 decoded successfully as browser image resources.
- [x] **Size budget.** Every SVG is below 1 MB; the largest is approximately
  41 KB. Combined SVG size is approximately 330 KB.
- [x] **Self-contained artwork.** No SVG JavaScript, foreignObject, remote image,
  imported font, external URL request or external stylesheet. No glow or shadows.
  The ticker's edge mask is the sole gradient; its visible content uses flat fills.
  Hero banners include the requested profile photo as an embedded JPEG data URI;
  this requires no external image request.
- [x] **README compatibility.** No inline style/script blocks. GitHub's live
  Markdown rendering API preserved all **21 picture blocks**, **44 source tags**,
  image alt text, project links, details blocks, and two Mermaid code blocks.
  This checks GitHub sanitization; it is not a public-hosted SVG rendering check.
- [x] **Both theme previews inspected.** Light and dark heroes, project grid,
  typography and card spacing were reviewed in the browser.
- [x] **Narrow composition inspected.** Two 390px-wide iframe previews selected
  the correct mobile hero variants. Each had a 375px content viewport after its
  scrollbar and a matching document scroll width: no horizontal overflow.
  GitHub's fixed table arrangement still makes card text small on narrow screens;
  readable expandable text versions are provided.
- [x] **Reduced-motion rule exercised.** Forced matching of the exact reduced-motion
  CSS rules in temporary fixtures produced stationary rings, hidden SMIL signal
  groups, the first role at full opacity, and an urgency-sorted queue still.
  Computed styles reported `animation-name: none`. This tests the CSS branch;
  an actual OS preference toggle remains a deployment check below.
- [x] **Text contrast.** The main/dim text pairs exceed 4.5:1. Dark dim text on
  the background is approximately 5.86:1; light dim text is approximately 4.70:1.
  Small light-theme orange labels use a darker orange for sufficient contrast.
  The urgency bar uses dark text over orange. Faint grids/edges are decorative.
- [x] **Image alternatives.** All 21 README images have descriptive alt text;
  text versions of project cards and technology groups are available.
- [x] **Motion pacing.** Pulses last 5–8.5 seconds, role transitions follow a
  12-second cycle, ambient rings rotate in 60–90 seconds, and the ticker takes
  40 seconds. There are no rapid flashing effects.
- [x] **Actual GitHub data.** Live stats use API source-byte counts. The initial
  contribution calendar contains **493 contributions across 176 elapsed days**
  in the 26-calendar-week window from **28 June through 20 December 2026**;
  the remaining six future dates are explicitly empty. The snake follows nonzero
  days from the same data. No random contribution data is used.
- [x] **Public README links checked.** All **11 unique HTTPS targets** in the
  README (profile, five repositories and five commit links) returned HTTP 200.
  Unverified paper/contact/homepage URLs are TODO text, not broken links.
- [x] **Updater behavior.** Eight offline tests passed: repository pagination,
  absent/future-day handling, real-count rendering, incomplete-data rejection,
  exact public-calendar tooltip parsing, invalid-batch preservation, rollback
  after a partial write failure, and fork/archive exclusion.
- [x] **Workflow structure.** Three YAML files parse successfully, each has a
  daily schedule and manual trigger, explicit write permission, a common writer
  lock, a pinned checkout action, validation before committing, and no force push.

## Check after copying into the profile repository

- [ ] Inspect every displayed SVG **on github.com**, in both light and dark
  appearances. The package has not been published, so this cannot be truthfully
  marked complete yet.
- [ ] Expand both Mermaid diagrams and confirm GitHub's native diagram renderer.
- [ ] Run all three workflows in the actual repository and verify successful bot
  commits; repository policies and tokens have not been exercised by a hosted run.
- [ ] Toggle the actual OS/browser reduced-motion preference and inspect the
  hosted README; the matching CSS branch has already been tested locally.
- [ ] Confirm GitHub appearance and OS color preference agree when testing
  `prefers-color-scheme` picture selection.
- [ ] Fill the metadata items in `TODO.md` and recheck newly added URLs.

Re-run local checks with:

```bash
python3 scripts/validate.py
python3 -m unittest discover -s scripts -p 'test_*.py'
```
