# 0002: Knowledge as one-idea cards with front matter

- **Date:** 2026-12-18. **Status:** accepted.
- **Context:** agents must load only what a job needs, credit every source, and know how far to trust an idea.
- **Decision:** markdown cards, one idea each, with id, type, tags, used_by, sources, confidence and updated. Playbooks name the cards a job loads. A generated INDEX maps jobs to playbooks. Precedence: our lessons, principles, frameworks, tips.
- **Consequences:** small context per job, clear credit, cards diff well in git. Cost: discipline in writing (one idea per card), enforced by the template, `card.py` and a link check.
