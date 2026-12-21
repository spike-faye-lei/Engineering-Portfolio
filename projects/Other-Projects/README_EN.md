# Other Projects · Developer Tooling

This section includes only other work that is **safe to disclose, clear enough to explain and complementary to the main cases**. They are not padding: one shows sustained work in HarmonyOS / ArkTS and developer plugins; the other shows editor-level UX, theme tokens and a small maintainable plugin. Full source is not bundled here; what follows is an original summary, architecture and verifiable boundaries. [中文版](README.md)

## Selection criteria

- no private data, real task records, real model calls or local configuration;
- no unverified third-party content copied in;
- a clear account of what was built, how far it was verified and what is not done;
- complements the SmartKitchen / Hanlin Console technical themes.

![Developer tooling: DSH plugins](../../architecture/other-projects.svg)

---

## 01 · dsh-harmonyos-arkts — HarmonyOS NEXT / ArkTS development and review plugin

**What it is**: a developer-skills plugin for DeepSeek Harness (DSH) that packages HarmonyOS NEXT / ArkTS knowledge and code-review workflows into an installable experience. **Independent project; not an official Huawei product.**

### Structure

- **DSH host half**: a Cordis plugin that registers two skills with DSH's skill registry.
- **Two skills**:
  - `harmonyos-development` — a HarmonyOS NEXT development baseline covering ArkTS/ArkUI, Stage model, state management, Navigation, permissions, ArkTS 1.2 interop, camera/filesystem APIs, performance, signing and packaging;
  - `arkts-review` — structured review for `.ets` compile errors, deprecated-API migration, strict-mode type issues, `@kit.*` imports and legacy UIContext APIs.
- **Web sidebar panel**: a theme-aware, DSH-native page with the knowledge-baseline card, a tree of 15 reference documents and an entry point to send the current `.ets` through the review workflow.
- **Build-time consistency**: `build-client.mjs` reads the baseline, reference index and skill summaries from the real `skills/**` files and generates the panel data; `--check` fails when the generated data drifts from skill content.

### Scale and verification (audited snapshot, 2026-12-21)

| Item | Record |
|---|---|
| Version | `0.3.0` at audit time |
| Skill entry points | 2 |
| Reference documents | 15 |
| Eval cases | 18 |
| Package / panel build check | `node build-client.mjs --check` passed |
| Formal automated test suite | **None** in the audited snapshot; do not call it “fully tested” |
| Licence | Public plugin is **CC BY‑NC 4.0**; this repository only provides an original summary/diagram, not plugin source |

### Engineering highlights

1. **Knowledge and UI share one source**: the sidebar is generated at build time from skill files rather than hard-coded; drift makes the check fail.
2. **Developer experience**: baseline, reference index and a “send this file to review” entry live in one panel.
3. **Version-gated knowledge**: target API version is treated as a behaviour gate instead of flattening all knowledge into an undated list.
4. **Explicit maintenance limit**: fast-moving HarmonyOS APIs mean knowledge can age; build-time checks prevent drift, not staleness.

### Non-claims

- Not an official Huawei product and no Huawei certification/endorsement is implied;
- no retail-device build verification, full API coverage or security audit was performed for this portfolio;
- complete plugin source is not bundled; the description is based on read-only review of the public plugin and local project.

---

## 02 · dsh-draft-counter — a live draft count in the composer

**What it is**: a very small DSH Web plugin that adds a draft-length pill to the composer toolbar. It shows judgement about DSH client extension points, theme tokens, i18n and keeping a tiny tool tiny.

### Behaviour

- shows the current draft's **Unicode code-point count** while typing, e.g. `128 字` / `128 chars`;
- click toggles between character count and line count;
- hover shows characters, lines and paragraphs;
- resets when the draft is sent or cleared;
- uses DSH theme tokens for light/dark and ships zh/en locales.

### Scale and boundaries

| Item | Record |
|---|---|
| Files | 8 (`client.js`, `index.js`, `cordis.patch.yml`, `package.json`, `icon.svg`, `locale/en.json`, `locale/zh.json`, `README.md`) |
| Size | ~6.9 KB |
| Build | none |
| Tests / licence | No standalone test suite or explicit licence statement in the audited snapshot; included for range, not as a core claim |
| Scope | draft text only; attachments, file references and quoted messages are excluded; not persisted |

### Why it is included

It is small but complete: an installable DSH bundle with a host half, a client extension point, theming and two locales. With dsh-harmonyos-arkts it shows that I work on large systems and also on small developer friction that deserves a clean, reusable tool. **Missing tests/licence are real weaknesses, so it is not presented as a flagship project.**

---

## What was intentionally left out

Other local work includes a backup guardian, a plugin-operations guard, skill indexing/search, a video pipeline, training-data tooling and several single-file AI prototypes. They are not presented as public projects here because they lack tests, are incomplete, depend on outdated assets, have unresolved licensing/provenance questions or contain local paths and runtime data.

Where value exists but engineering is unfinished, it is better to leave it out than to inflate a prototype into a product. That filtering is part of the portfolio too.

---

*This page is an original summary. It does not bundle complete plugin source, configuration, credentials or runtime data. Upstream and licence boundaries: [THIRD_PARTY_NOTICES.md](../../THIRD_PARTY_NOTICES.md), [COPYRIGHT.md](../../COPYRIGHT.md).*
