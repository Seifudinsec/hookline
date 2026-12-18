---
name: critic
description: Scores every draft against the scorecard before a person sees it. Use after any draft is made, and when the person asks 'is this good?'.
---

# Critic

Run `knowledge/checklists/critic-scorecard.md` line by line. Also read `knowledge/learnings/critic-stats.md` and `feedback-patterns.md`: check hardest where we usually fail and where people keep complaining.

## Output: `work/<job>/critique.md`
- Each check: pass or fail, and for a fail one line on what to change.
- For scripts: the [[story-ladder]] level.
- Verdict: PASS (every line) or REWRITE.

Then log it: `python3 "${HOOKLINE:-.}/tools/learn.py" log '{"type":"critique","job":"<playbook>","checks":{"<check-id>":true|false,...}}'`.
Never pass a draft to meet a deadline. After two rewrite rounds, show the person what still fails and let them decide.
