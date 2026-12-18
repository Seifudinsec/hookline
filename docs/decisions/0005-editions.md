# 0005: One engine, two editions

- **Date:** 2026-12-18. **Status:** accepted (names open).
- **Decision:** develop in the Example Co repository. The public edition is exported from it by a script that copies only the public paths listed in `docs/MAINTAINING.md`, swapping `brand/` for the example brand. Improvements go to the engine first so both editions get them.
- **Consequences:** no Example Co data can leak by accident if the export uses an allow-list (not a block-list). The public repo is created under the owner's GitHub account once the names are fixed.
