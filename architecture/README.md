# Architecture / 架构

这个目录用原创矢量图说明三个项目家族如何共享同一套交付方法。图中只保留结构、边界与公开口径；不包含原始内部拓扑、真实服务地址、敏感阈值或模型权重。

The diagrams here explain the shared delivery method across the three project families. They retain only structure, boundaries and public scope; original internal topology, real service addresses, sensitive thresholds and weights are not included.

| File | Purpose |
|---|---|
| [`portfolio-overview.svg`](portfolio-overview.svg) | Capability map: three project families → shared engineering spine → evidence that travels with each claim. Embed in the root README. |
| [`smartkitchen-system.svg`](smartkitchen-system.svg) | SmartKitchen system architecture: HarmonyOS client, FastAPI control plane, local model services, research paths, data and trust boundaries. |
| [`smartkitchen-ai-decisions.svg`](smartkitchen-ai-decisions.svg) | Model decision map: default paths vs rejected/experimental quantisation and research lines, with the measured boundary of each. |
| [`hanlin-console-system.svg`](hanlin-console-system.svg) | Hanlin Console architecture: local Web UI, FastAPI backend, local model runtime, tool/permission/audit layers and optional protocol edges. |
| [`other-projects.svg`](other-projects.svg) | Developer tooling: DSH host/skills/sidebar data flow and the draft-counter composer plugin. |

## How to read the portfolio map

1. **Projects are instances, not the method.** SmartKitchen and Hanlin Console are different products; both rely on contracts, path boundaries, explicit failure states and scoped evidence.
2. **The spine is the differentiator.** Permissions and rollback matter only when real actions are possible; model quality means little without its evaluation scope.
3. **Evidence is the bottom line.** 93.76%, 92.27%, 24/25, 1/25, 186/185 are not interchangeable metrics. The diagram places the key scope next to each number; deeper tables are in [benchmarks/](../benchmarks/README.md).

## Source and integrity

- `portfolio-overview.svg` and `other-projects.svg` are **original** vector artwork created for this consolidated portfolio (Python-generated SVG; no external assets). Text is real text, not outlined or embedded fonts; rendered with system fonts.
- `smartkitchen-system.svg`, `smartkitchen-ai-decisions.svg` and `hanlin-console-system.svg` are the reviewed project diagrams, re-checked for scripts, external links and embedded active content before inclusion. They are also available under the corresponding `projects/*/assets/diagrams/` folders with their original captions.
- No SVG contains `<script>`, event handlers, `foreignObject`, external hrefs or embedded raster images. The top-level integrity test enforces this.
- Screenshot-specific notes are in [screenshots/README.md](../screenshots/README.md); benchmark scope is in [benchmarks/README.md](../benchmarks/README.md).

## Architectural takeaways

- **Client–server boundaries are explicit.** SmartKitchen separates ArkUI client, FastAPI control plane, inference and data; Hanlin Console separates browser UI, local server, model runtime and tools. Neither diagram implies a public cloud deployment.
- **Research paths are dashed, not sold as shipped.** INT8, board TinyCNN/QAT, automatic edge–cloud cascade, image generation and parallel agents are outside production claims.
- **The highest-value work is often a guard:** raw manifest bytes for signature scope, resolved-path containment after symlinks, hard blocks before trust tiers, explicit degradation when a recogniser is unavailable, or generation rollback before a model update.
- **Evidence is part of the architecture.** Tests, scope notes and negative results are shown next to the numbers, not in a separate marketing layer.
