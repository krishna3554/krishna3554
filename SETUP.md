# Signal / Systems Lab — setup

This folder is the complete profile-repository package for `krishna3554/krishna3554`.
It contains original vector artwork, standard-library Python generators and three
GitHub Actions workflows. No image service, npm package or hosted stats server is needed.

## Install in your existing profile repository

Your public profile repository already exists. Copy this folder's **contents**
into a checkout of `krishna3554/krishna3554`, including the hidden `.github` folder.
Review the diff, commit, and push to its default branch. Keep existing unrelated files.
The existing README is replaced by this package's README.

For a new account instead, create a **public** repository named exactly like the
username and change `username` in `profile.json`. GitHub displays the root `README.md`
on that account's profile.

```text
krishna3554/
├── README.md
├── profile.json                   # identity, projects, contacts, paper
├── assets/                        # original paired light/dark SVGs
├── data/                          # dated bootstrap + successful API snapshots
├── scripts/
│   ├── art.py                     # shared SVG primitives
│   ├── build_assets.py            # hero, cards, ticker, matrix, research
│   ├── build_readme.py            # README + local theme previews
│   ├── update_profile.py          # API fetches + telemetry rendering
│   ├── validate.py
│   └── test_updater.py
├── .github/workflows/
│   ├── stats.yml
│   ├── activity.yml
│   └── snake.yml
├── preview-dark.html
├── preview-light.html
├── TODO.md
├── SOURCES.md
└── VALIDATION.md
```

## Enable updates

1. Open **Settings → Actions → General** and allow Actions, including
   `actions/checkout`. The workflow pins its verified v6 commit.
2. The workflows explicitly request **Contents: read and write** through
   `permissions: contents: write`. Allow that setting if a repository or
   organization policy currently restricts it. No additional scopes are requested.
3. Under **Actions**, manually run **Update profile stats**, **Update latest work**,
   and **Update contribution grid and snake**, from the default branch.
4. Inspect the bot commits and confirm the asset timestamps changed. This package
   already contains real repository, language, activity and contribution snapshots
   fetched on 20 December 2026. The offline bootstrap command has explicit unavailable
   states for data that cannot be supplied from its baseline; Actions never uses it.

The included schedules run daily at **00:21, 00:41, and 01:11 UTC** respectively
(**05:51, 06:11, and 06:41 IST**). Scheduled runs use the default branch and can be
delayed by GitHub. Inactive public repositories can have scheduled workflows disabled
after 60 days; re-enable them in Actions when needed.

The default `GITHUB_TOKEN` reads public API data and commits only in this repository.
The contribution updater also supports GitHub's public calendar and reads exact
counts from the dated cell tooltips if GraphQL returns HTTP 401/403. An optional
`PROFILE_READ_TOKEN` secret can supply API read access if needed. For public-only data,
a classic PAT can have **no additional scopes**; do not grant `repo` merely for this
profile. If your account or organization requires a different token policy, use its
approved public-read token. Checkout and push still use `GITHUB_TOKEN`.

Never put a token in `profile.json`, a URL, or an SVG. A missing token, API error,
incomplete calendar, rate limit, or invalid response causes the relevant update to
fail visibly while preserving the last successful files. No placeholder is written
over a good snapshot. All three workflows share a write lock. Concurrent manual runs
can replace an older pending run; rerun it if necessary.

If branch protection requires pull requests, the bot push will fail rather than
bypass protection. Generate the files on an authorized branch and submit a PR, or
adapt the workflow to your repository's approved bot-PR process. No force-push is used.

## Edit content and regenerate

Python 3.11 or newer is sufficient; no package installation is required.

```bash
python3 scripts/build_assets.py
python3 scripts/build_readme.py
python3 scripts/validate.py
python3 -m unittest discover -s scripts -p 'test_*.py'
```

Edit `profile.json` for your name, location, education, current focus, projects,
contacts, or paper. Update the matching graph nodes and stack matrix in
`scripts/build_assets.py` when changing the featured project/tool set. Section
copy and Mermaid diagrams live in `scripts/build_readme.py`. SVGs can also be edited
directly, but a rebuild overwrites those changes.

The graph center uses your GitHub avatar, embedded as JPEG bytes in each hero SVG
and clipped to a circle. `assets/avatar.data-uri.txt` is the local source snapshot;
changing your GitHub avatar does not automatically replace it. Regeneration needs
no network request. The image is embedded so GitHub's SVG image mode can display it.

`build_readme.py` preserves the latest-work block. After running the activity
updater, rerun `build_readme.py` to refresh local HTML previews without losing it.

Set `contact.email` to the confirmed email and `contact.x` to the handle **without @**.
Set `paper.title`, `paper.status`, and `paper.url` after confirmation; set the author
list in its published order. The README switches to a linked publication record.
The research SVG remains a pending-metadata asset until you replace its text in
`build_assets.py`; it is omitted from the README once a paper URL is present.

To refresh live data locally, provide `GH_TOKEN` in the shell environment through
your normal secret manager, then run:

```bash
python3 scripts/update_profile.py all
python3 scripts/build_readme.py
```

Use `--bootstrap` only for a fresh offline installation. It intentionally restores
dated baseline data and explicit unavailable states; it is never used by Actions.

## Preview and GitHub check

```bash
python3 -m http.server 8765 --bind 127.0.0.1
```

Open `http://127.0.0.1:8765/preview-dark.html` or `preview-light.html`.
The previews embed the same SVGs through `<img>`/`<picture>`. They approximate
GitHub Markdown; expanded Mermaid is shown as source in this local preview.
GitHub renders those Mermaid blocks natively after upload.

The hero has a separate mobile composition. GitHub's HTML tables do not support
custom responsive CSS, so the project grid stays a table on narrow screens;
the expandable text descriptions provide readable stacks and links there.

On github.com, inspect both light and dark appearance, a narrow viewport, expanded
Mermaid diagrams, all five project links, and the first successful Actions runs.
Theme selection uses the browser's `prefers-color-scheme`; explicitly choosing a
GitHub theme that differs from the OS preference can produce a mismatch.

Enable reduced motion at the OS/browser level. CSS animations stop; moving SMIL
signal groups are hidden and static explanatory graphics remain. The ticker uses
a gradient only inside an opacity mask for its explicitly requested edge fade;
all visible artwork uses flat fills with no glow, shadows, or color gradients.
Small orange labels use a darker orange (`#B83F1E`) in light mode to exceed 4.5:1
text contrast; graphic marks retain the specified `#E5532A` accent.

See `VALIDATION.md` for completed checks and remaining deployment checks.

## Official references

- [GitHub profile README requirements](https://docs.github.com/en/account-and-profile/setting-up-and-managing-your-github-profile/customizing-your-profile/managing-your-profile-readme)
- [GITHUB_TOKEN permissions](https://docs.github.com/en/actions/tutorials/authenticate-with-github_token)
- [Scheduled workflows](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule)
- [GitHub GraphQL reference](https://docs.github.com/en/graphql/reference)
