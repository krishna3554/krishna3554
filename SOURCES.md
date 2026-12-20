# Evidence and design references

Research and data checks: **20 December 2026**. Repository content is evidence of
the documented implementation, not an independent performance or deployment audit.

## Featured projects

| Source | What it supports | Boundaries preserved |
| --- | --- | --- |
| [DMA README](https://github.com/krishna3554/DMA/blob/main/README.md), [scope](https://github.com/krishna3554/DMA/blob/main/docs/product-scope.md), [benchmarks](https://github.com/krishna3554/DMA/blob/main/benchmarks/README.md) | Python SDK, versioned FastAPI contract, typed/scoped memory, SQLite, MCP and LangGraph adapters, explainable deterministic retrieval | Foundation-stage v0.1; PostgreSQL planned; small benchmark fixtures are not external-quality claims; paper metadata unverified |
| [GeoReasoner README](https://github.com/krishna3554/GeoReasoner/blob/main/README.md) | Incident assessment, paired-image model, routing, capability matching, evidence-grounded plans, durable jobs and reviewed internal reservations | No autonomous external dispatch claim; model output is unverified evidence; no cross-paper performance comparison is repeated in the profile |
| [Nitivayu README](https://github.com/krishna3554/Nitivayu-beta/blob/main/README.md) | SIH26043, Jharkhand, multilingual intake, Temporal workflows, review gates, pgvector, Redis and React | Current name is Nitivayu; LokSetu identity mapping remains TODO; README's timing figures and demo data are not portfolio metrics |
| [MedQueueAI README](https://github.com/krishna3554/Medqueue/blob/main/README.md) | Explainable severity/wait-aware OPD queue, human override audit, XGBoost/SHAP, SimPy, multilingual intake | Research prototype; synthetic evaluation data; no clinical efficacy claim |
| [NeuroVision AI README](https://github.com/krishna3554/Neurovision-AI/blob/main/README.md) | MRI segmentation, MONAI preprocessing, atlas localization, 3D visualization, retrieval-grounded explanations, FastAPI and Next.js | Research prototype; accuracy values are targets; NeuroLens naming unconfirmed |

`data/activity.json` contains the exact commit SHAs and URLs used by the initial work
log. `data/stats.json` contains live language **byte counts**; they are aggregated
only across public, non-fork, unarchived repositories. `data/contributions.json`
contains exact daily counts in the displayed 26-week window. No random cells are used.

The initial REST metadata inventory found 46 public repositories, including
17 non-fork unarchived repositories. Counts include empty repositories. The README
does not present stars or ratings as decorative prestige measures.

## Pinned and other repositories checked

The profile pinned upstream `rust-lang/rustc-dev-guide` and
`cheaper-inference/OmniRoute`, plus `GPS_Camera`, DMA, Techmasala and an AutoKey fork.
Upstream pins/forks were not presented as projects authored by Krishna. Fork metadata
was checked across the public repository inventory.

- [GPS Camera](https://github.com/krishna3554/GPS_Camera): Flutter/Dart geotagged media app; README, metadata and recent commits inspected. Strong supporting application, outside the chosen five-project story.
- [Techmasala](https://github.com/krishna3554/Techmasala): Django blog project; README and recent commits inspected.
- [AutoKey fork](https://github.com/krishna3554/autokey): upstream README.rst and fork status inspected.
- [Research-paper-assistant](https://github.com/krishna3554/Research-paper-assistant): metadata, contents and recent commits inspected; no root README resolved, so it was not featured.
- [wlasl-to-word](https://github.com/krishna3554/wlasl-to-word): README and fork status inspected; expected accuracies were not promoted as achieved results.

## Design inspiration

The [awesome profile collection](https://github.com/abhisheknaiidu/awesome-github-profile-readme)
was used to discover references. Each profile below was opened and its README read.
Assets and implementation code in this package were authored for this profile.

| Profile | Observation | Applied idea |
| --- | --- | --- |
| [Platane](https://github.com/Platane) | Focused contribution animation, theme-aware image selection | A restrained locally generated contribution strip and an original optional snake |
| [Simon Willison](https://github.com/simonw) | Dated self-updating engineering activity | A timestamped log with inspectable commit links |
| [Yuan Tang](https://github.com/terrytangyuan) | Infrastructure/research links establish a clear technical identity | A compact publication area with explicit metadata |
| [lowlighter](https://github.com/lowlighter) | Modular generated SVG infographics | Telemetry panels with consistent dimensions and spacing |
| [Anurag Hazra](https://github.com/anuraghazra) | Paired stats and project cards provide hierarchy | Aligned cards and a compact two-panel stats row |
| [DenverCoder1](https://github.com/DenverCoder1) | Animated role text and expandable supporting details | Slow role transitions and collapsed architecture details |

The supplied HTML preview was a layout reference. Its JavaScript, remote icon font,
CSS grid/hover effects and pseudo-random contribution data were not copied into the
README. GitHub-compatible SVG/table components were written afresh.
