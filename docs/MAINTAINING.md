# Maintaining

For whoever looks after the team. Read [ARCHITECTURE.md](ARCHITECTURE.md) first.

## Adding knowledge
1. New material goes in through `python3 tools/ingest.py <file|url>` or `--text`.
2. The researcher (or you) writes cards from `knowledge/_TEMPLATE.md`, or with `tools/card.py` for batches. One idea per card, our words, a credited source with a date, a Example Co example.
3. Run `python3 tools/index.py`, then `.venv/bin/python -m pytest -q`. The repository checks catch bad front matter, duplicate ids, broken `[[links]]`, dashes and a stale index.

## Adding a playbook or a role
- **Playbook:** a card of type `playbook` in `knowledge/playbooks/` listing its steps and the cards it loads; add its row to `JOBS` in `tools/index.py`.
- **Role:** `.claude/skills/<role>/SKILL.md` with `name` and a description of when to use it; add it to the pipeline in the `marketing-team` skill and to ARCHITECTURE. The skills test checks the front matter.

## Changing the rules
Changes to `brand/`, `CLAUDE.md`, the skills or `knowledge/checklists/critic-scorecard.md` need the owner's yes. House rule candidates from `knowledge/learnings/feedback-patterns.md` are only proposals until approved.

## The learning engine
- Raw evidence: `learnings/events.jsonl` (append only; never edit by hand, never delete).
- `python3 tools/learn.py evaluate` rewrites the lesson cards from all evidence.
- Thresholds live at the top of `tools/learn.py` (`MIN_N = 3`, `LIFT = 0.20`). Change them only with a reason in a new decision record.

## Quarterly review
1. Read the lesson cards: retire what no longer holds, schedule tests for low-confidence lessons.
2. Refresh market cards (LinkedIn reach in Kenya, leaders' titles).
3. Check sources still resolve; update `updated` dates.

## The two editions
Development happens here (private). The public edition is built with an allow-list:
```
python3 tools/export_public.py ../marketing-team-public
```
Exported: `CLAUDE.md`, `README.md`, `CONTRIBUTING.md`, `CHANGELOG.md`, `LICENSE`, `setup.sh`, `.claude/`, `tools/`, `tests/`, `docs/`, and the general knowledge (principles, frameworks, playbooks, formats, checklists, sources, glossary). `examples/brand/` replaces `brand/`.

Never exported: `brand/`, `work/`, `learnings/`, `research/` (the reel transcripts are the creators' words), `knowledge/market/`, `knowledge/inbox/`, our own lesson cards, `PROPOSAL.md`.

Before the owner pushes the export: read it once, run its tests, and decide whether the "Use it for Example Co" examples in cards stay (they are general B2B examples, but name the company).

## Releases
Update `CHANGELOG.md` with each meaningful change, newest first.

## Checking the website's contrast
The home page paints its section grounds on animated canvases and sets colours through the kit's variables, so a file scan can't see what is behind the text: it reports white on white where the page shows white on near black. Those file-scan reports are ignored for `site/index.html` (in `.impeccable/config.json`). Check contrast on the rendered page instead, at a desktop and a phone size, with the site served locally:

```
impeccable detect "http://127.0.0.1:4173/index.html" --viewport 1440x900
impeccable detect "http://127.0.0.1:4173/index.html" --viewport 390x844
```

Both should report no `low-contrast` finding. `assets/effects/gallery.html` is the kit's own demo page, not part of the site, and is ignored too.
