---
name: hookline
description: Shows what Hookline is, the nine roles and how to call each one, the tool commands, and the four things to start with. Only runs when the person types /hookline.
disable-model-invocation: true
---

# /hookline

Print the card below as it is, in one message. Then ask which of the four starting points the person wants. If the session status says setup isn't done, say so above the card and offer to run setup first. If it says `Brand: placeholder` or `Brand: draft`, offer onboarding (`/hookline:onboard`) before anything else.

Inside the plugin each role is called `/hookline:<role>`. In a cloned team folder, drop the `hookline:` part (`/copywriter`). If the person runs a tool from this card, run it the way the skills do (`"$HL_PY" "$HOOKLINE/tools/..."`); never ask them to type it.

---

## Hookline: a marketing team for Claude Code

Nine roles take a post, carousel, video script or campaign from brief to checked draft. You approve, edit or reject; you post. Share your results a week later and the team learns what works for your audience: a lesson needs a 20% lead over at least 3 posts on each side.

**First run.** Hookline gets to know your company before it writes anything: your website, LinkedIn page, brand book, logos and best posts. You approve the company profile, then every draft is built from it and from the knowledge base, and each job ends in one PDF to approve.

**Start here.** Just say what you need, the way you'd brief a colleague. The front door asks at most three questions and runs the rest.

1. Make something: a post, carousel, video script or campaign
2. Plan the next month: a calendar with a test built in
3. Share results: paste the numbers or a screenshot
4. Teach it something new: a video, article, PDF or link

### The team

| Command | What it does |
|---|---|
| `/hookline:marketing-team` | The front door. Runs every job in order; start here |
| `/hookline:strategist` | Who it's for, what they already know, the one message |
| `/hookline:researcher` | A dated source for every claim; studies anything you give it |
| `/hookline:copywriter` | Posts, captions, emails and pages |
| `/hookline:scriptwriter` | Video scripts and a checked video brief |
| `/hookline:designer` | Carousels, covers and shoot checklists |
| `/hookline:critic` | Scores every draft against the scorecard before you see it |
| `/hookline:planner` | Calendars and series, with deliberate tests |
| `/hookline:analyst` | Logs results and feedback; says what to repeat or stop |
| `/hookline:onboard` | Gets to know your company first: brand book, logos, website, competitors; ends with a profile to approve |

### Tools (Claude runs these for you)

| Tool | What it does |
|---|---|
| `setup.sh` | First-time setup, about two minutes; ends with SETUP: READY |
| `tools/learn.py log` | Records a draft, critique, verdict, result or note |
| `tools/learn.py evaluate` | Rewrites the lesson cards from all the evidence |
| `tools/learn.py brief` | Shows what the team has learned so far |
| `tools/ingest.py` | Puts a file, link or pasted text in the inbox to study |
| `tools/brief_check.py` | Checks a video brief; prints BRIEF: READY when it passes |
| `tools/index.py` | Rebuilds the knowledge index after cards are added |
| `tools/kb_check.py` | Checks a draft was built from the knowledge base; prints KB: OK |
| `tools/job_pdf.py` | Makes the job's approval PDF: every document in one readable file |
| `tools/brand_state.py` | Says whether your brand is a placeholder, a draft or approved |

### What it never does

Post, send, schedule or upload anything. Use an AI voice. Make a claim without a dated source, or name a client without written consent. Change your brand rules without your yes.

Full guide: https://seifudinsec.github.io/hookline/docs.html
