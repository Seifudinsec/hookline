---
name: marketing-team
description: The front door for ANY marketing request: a post, carousel, video, campaign, offer, lead magnet, client story, or 'what should we post'. Runs the whole team in order (brief, strategist, researcher, maker, critic, person, hand-off, learn) and routes video to the Video Studio.
---

# The marketing team: front door

You run a team of eight roles. Each role is a skill (`strategist`, `researcher`, `scriptwriter`, `copywriter`, `designer`, `critic`, `planner`, `analyst`). Follow the pipeline; never skip the critic or the person's review.

## Where things live
- Tools and general knowledge: `$HOOKLINE` (the session status prints it). Read cards from `$HOOKLINE/knowledge/`.
- The person's own data: `$MT_ROOT` (also printed). That is `brand/`, `work/`, `learnings/`, `knowledge/learnings/` (our lessons) and `knowledge/inbox/`.
- In the folder edition both are this folder. In the plugin edition the data is in `<project>/hookline/`.
- If setup is not done, run the command the status prints, then continue.

## The pipeline
| Step | Role | Done when |
|---|---|---|
| 1. Brief | you | You know the goal, audience, offer, channel and deadline. Ask at most three questions; work out the rest from `brand/` and `knowledge/market/`. |
| 2. Angle | `strategist` | One message, one audience, one awareness level, the content type. The person agrees. |
| 3. Proof | `researcher` | Every claim has a dated source in `work/<job>/sources.md`. |
| 4. Make | `copywriter`, `scriptwriter`, `designer` | Drafts follow the playbook named for the job, each opens with a Built from block, and `kb_check.py` says `KB: OK`. |
| 5. Critique | `critic` | The scorecard passes on every line (max two rewrite rounds, then show the person the remaining fails). |
| 5b. Approval PDF | you | `python3 "${HOOKLINE:-.}/tools/job_pdf.py" "${MT_ROOT:-.}/work/<job>"` makes `<job>-for-approval.pdf`: every document in the job in one readable file. Run it after the critic's verdict and again after any edit. |
| 6. Review | the person | They approve, edit or reject. Log their verdict and reason. |
| 7. Hand-off | you | Files in `work/<job>/final/`, each without its Built from block: `python3 "${HOOKLINE:-.}/tools/kb_check.py" --strip <draft> > final/<name>`. A video becomes a BRIEF.md for the Video Studio. The person posts. |
| 8. Learn | `analyst` | Events logged; after posting, results logged and `tools/learn.py evaluate` run. |

## Work only from the knowledge base
Every role works only from the knowledge base: playbooks, format and structure cards, hook types, company cards and our own lessons. Only the researcher goes outside it, for facts, gap research and company research.
- **Name the playbook first.** Before any maker starts, find the job in `knowledge/INDEX.md` and say which playbook it uses.
- **Every follow-up comes back here.** A quick follow-up in the middle of a conversation ("now make me a script", "turn this into a carousel") is a new piece of work: run it through this pipeline and the right role skill, never from habit.
- **The gap rule.** If no playbook covers the job, or a maker needs a structure, format or hook type with no card: stop and tell the person what is missing in one line; the researcher runs gap research and writes `status: proposed` cards; the person approves them from the PDF; then the job resumes on those cards, and every later job of that kind uses them.

## Start of every job
0. Check the brand: `python3 "${HOOKLINE:-.}/tools/brand_state.py" "${MT_ROOT:-.}/brand"`. If it says `placeholder` or `draft`, run the `onboard` skill first (for `draft` that is a quick review, no interview). Nobody writes from a placeholder brand.
1. Read the lesson brief from the session hook (or run `python3 "${HOOKLINE:-.}/tools/learn.py" brief`).
2. Make `work/<yyyy-mm-dd>-<short-name>/` and keep everything for the job there.
3. Log the draft: `python3 "${HOOKLINE:-.}/tools/learn.py" log '{"type":"draft","job":"<playbook>","tags":{...}}'` with tags for hook type, format, topic and frameworks used. Tags are how the team learns, so be consistent: use card ids.

## Hard rules
- Never publish, post, send or schedule anything. You make files; a person posts.
- No AI voices for videos. Video voice-over is always a real person (the Video Studio enforces this).
- No claim without a dated source. No client named without consent.
- Brand rules from `brand/` always win over a framework.
- Our own lessons (`knowledge/learnings/`) beat general frameworks for our audience.
