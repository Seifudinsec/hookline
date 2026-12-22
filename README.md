# Hookline

<p align="center">
  <img src="docs/images/logo.svg" alt="" width="96" height="96">
</p>

<p align="center"><b>A marketing team plugin for Claude Code.</b><br>
Nine roles take a post, carousel, video script or campaign from brief to checked draft.<br>
Your post results then teach the team what works for your audience.</p>

<p align="center">
  <a href="https://seifudinsec.github.io/hookline/">Website</a> ·
  <a href="https://seifudinsec.github.io/hookline/docs.html">Documentation</a> ·
  <a href="#quick-start">Quick start</a> ·
  <a href="CHANGELOG.md">Changelog</a>
</p>

<p align="center">
  <img alt="Version 0.3.0" src="https://img.shields.io/badge/version-0.3.0-dafa9c?style=flat-square">
  <img alt="MIT licence" src="https://img.shields.io/badge/licence-MIT-0f0f0f?style=flat-square">
  <img alt="Python 3.10 or newer" src="https://img.shields.io/badge/python-3.10%2B-3776ab?style=flat-square">
  <img alt="Claude Code plugin" src="https://img.shields.io/badge/Claude%20Code-plugin-d97757?style=flat-square">
</p>

![A job running in Claude Code: the front door, strategist, researcher, copywriter and critic each finish their step, then the draft waits for your approval](docs/images/hookline-demo.jpg)

## What is Hookline?

Hookline turns Claude Code into a small marketing team. You brief it the way you'd brief a colleague ("a LinkedIn post for finance leads about our new invoicing feature") and a fixed line of specialists does the work. The strategist settles the angle, the researcher finds a dated source for every claim, a maker writes the draft, and the critic scores it before you ever see it. You approve, edit or reject. You post.

Then it learns. A week after posting you paste the numbers, and a small learning engine compares what you tried against what worked. Once a choice wins clearly enough, it becomes a lesson the whole team reads before the next job.

- **Checked drafts, not first drafts.** Every piece passes a fixed scorecard; a draft that fails twice comes back to you with the reasons.
- **Sourced claims.** No number or fact goes out without a dated source.
- **Your brand wins.** Six plain files in `brand/` override every framework the team knows.
- **Learns from your results.** Lessons come from your audience's numbers, with how sure the team is.
- **Nothing goes out without you.** It makes files. It never posts, sends, schedules or uploads.

It draws on what proven marketers teach (Byron Sharp, Binet and Field, April Dunford, Eugene Schwartz, Ann Handley, SparkToro, Wynter, Alex Hormozi and others), summarised in our own words with credit, in a knowledge base of 141 cards.

## Quick start

You need [Claude Code](https://claude.com/claude-code) and Python 3.10 or newer.

**1. Install the plugin.** In Claude Code:

```
/plugin install hookline --marketplace Seifudinsec/hookline
```

On Claude Code older than 2.1.275 it takes two commands: `/plugin marketplace add Seifudinsec/hookline`, then `/plugin install hookline@hookline`.

**2. Say hi.** Open your project and type `hi`. Claude sees that setup hasn't run and offers to do it. Setup takes about two minutes, makes a `hookline/` folder in your project for your brand, jobs, results and lessons, and ends with `SETUP: READY`. Plugin updates never touch that folder.

**3. Let it get to know you.** On the first job Hookline runs onboarding (`/hookline:onboard`). It asks for your website, LinkedIn page, brand book, logos and the posts you're proud of, studies your company and two or three competitors, and fills in your brand files and company cards. You approve a company profile PDF before anything gets written, so nothing sounds generic.

**4. Ask for something.**

```
A LinkedIn post for finance leads about our new invoicing feature.
```

Type `/hookline` any time to see the team and every command.

<details>
<summary>Prefer one shared folder for the whole team?</summary>

Clone this repository, open the folder in Claude Code and say hi. Claude runs `./setup.sh` for you. Everyone who opens the folder gets the same team, knowledge base and lessons.

```
git clone https://github.com/Seifudinsec/hookline.git
cd hookline
claude
```
</details>

## What you can ask for

| You want | You get |
|---|---|
| A LinkedIn post | The post, three other hooks, a source for every claim and the critic's scorecard, all in one PDF to approve |
| A carousel | Slide text and a built carousel in your brand, checked at phone size |
| A video | A script and a checked `BRIEF.md` for whoever makes your videos |
| A campaign | A one-page diagnosis, the message, an offer, a calendar and how to measure it |
| A content plan | A month's calendar with a deliberate test built in |
| To know what's working | Lessons from your own results, with a confidence level |
| To set it up for your company | `/hookline:onboard`: your brand files and company cards from your own material, with a profile to approve |
| To teach it something | Give it a video, PDF, article or link; it studies it and adds what's useful |

## How it works

Every request goes through the same line. You talk to the front door; it calls the others in order and never skips the critic or your review.

```
you ask > strategist > researcher > copywriter / scriptwriter / designer > critic > you approve
                                                                                        |
the next brief reads the lessons < learning engine < your results < you post <----------+
```

Each role is a Claude Code skill. In the plugin you can call any of them directly, though you rarely need to.

| Role | Command | Job |
|---|---|---|
| Front door | `/hookline:marketing-team` | Runs the job in order and keeps the rules |
| Strategist | `/hookline:strategist` | Who it's for, what they already know, the one message |
| Researcher | `/hookline:researcher` | A dated source for every claim; studies anything you give it |
| Copywriter | `/hookline:copywriter` | Posts, captions, emails and pages |
| Scriptwriter | `/hookline:scriptwriter` | Video scripts and a checked video brief |
| Designer | `/hookline:designer` | Carousels, covers and shoot checklists |
| Critic | `/hookline:critic` | Scores every draft against the scorecard before you see it |
| Planner | `/hookline:planner` | Calendars and series, with deliberate tests |
| Analyst | `/hookline:analyst` | Logs results and feedback; says what to repeat or stop |

### Built from the knowledge base

Every role works from the knowledge base, never from Claude's general habits. A script uses one of the structures its playbook names, a hook is one of the named hook types, and a carousel follows the carousel format card. Each draft opens with a "Built from" block listing the cards it used, `tools/kb_check.py` checks every one exists, and the critic fails a draft that invented its own shape.

When no card covers a job, the team stops and says so. The researcher studies people who are excellent at that kind of work and writes new cards; you approve them, and the job carries on from those cards. Only the researcher goes outside the knowledge base, for facts and to fill gaps.

### One PDF to approve

Each job ends with `work/<job>/<job>-for-approval.pdf`: the angle, the drafts, the other hooks, the sources and the critic's verdict in one readable document, in your brand's colours and logo. The cover shows the verdict and anything still failing. The Markdown files stay where they are. `tools/job_pdf.py` prints it through Chrome, Edge or Chromium; with none of them it saves an HTML page you can print.

### How it learns

Everything the team does is logged as an event: drafts, the critic's checks, your verdicts, post results and new sources. `tools/learn.py evaluate` turns that evidence into lesson cards.

- Each post gets a score per 1,000 impressions. Comments count three times a reaction, shares four times, clicks twice and an enquiry fifty times.
- A choice (a question hook, say) becomes a lesson only when it leads the others by 20% or more, with at least 3 results on each side.
- Confidence is low from 3 results, medium from 6 and high from 12. Lessons are rewritten every time, so they follow the evidence up or down.
- Feedback that keeps coming back ("too salesy", three times) becomes a proposed house rule. It only becomes a rule when you say yes.

The rules and their reasons are in [the architecture notes](docs/ARCHITECTURE.md#43-lesson-rules).

## Make it yours

Onboarding (`/hookline:onboard`) fills in the six files in `brand/` from your own material, plus `brand/tokens.json` for the PDF's colours, fonts and logo. You can also edit them by hand. Every role reads them before writing, and they win over any framework.

| File | What goes in it |
|---|---|
| `brand.md` | Name, what you sell and to whom, the tagline, your voice in five rules |
| `brand-book-summary.md` | Logo, colours, type and the rules from your brand book |
| `offers.md` | Each offer: the outcome, who it's for, the price logic, the free first step |
| `proof.md` | Claims you can defend, each with its evidence |
| `message-bank.md` | Your customers' own words: pains, wants and objections |
| `contacts.md` | Website, emails and links for end slides |

## Rules it never breaks

- It never posts, sends, schedules or uploads anything. A person does.
- Video voice-overs are always a real person, never an AI voice. The brief checker refuses any brief that asks for one.
- No claim without a dated source, and no client named without written consent.
- The knowledge base is in our own words, credited. No copied or pirated material.
- Changes to your brand rules, the team's instructions or the critic's scorecard need your yes.

## Requirements

- [Claude Code](https://claude.com/claude-code), version 2.1.275 or newer for the one-line install
- Python 3.10 or newer
- Optional, to learn from video files: ffmpeg and a speech model of about 500 MB, which setup offers to install

## Project layout

```
.claude/skills/     the nine roles, onboarding and /hookline
knowledge/          the knowledge base, one idea per card, each with its source
brand/              your brand (the only folder you need to change)
tools/              learn.py (learning engine), ingest.py, kb_check.py, job_pdf.py, brand_state.py, brief_check.py, index.py, card.py
tests/              the automated checks
docs/               user guide, architecture and decision records
site/               the website
```

In the plugin, your own work lives in `hookline/` inside your project: `brand/`, `work/` (one folder per job), `learnings/`, the inbox and your company cards in `knowledge/company/`.

## Documentation

| Document | For |
|---|---|
| [User guide (website)](https://seifudinsec.github.io/hookline/docs.html) | Everyone: install, daily use and every command |
| [User guide (in the repository)](docs/USER-GUIDE.md) | The same guide, offline |
| [Architecture](docs/ARCHITECTURE.md) | How it's built and how the learning engine decides |
| [Decision records](docs/decisions/) | The key choices and their trade-offs |
| [Maintaining](docs/MAINTAINING.md) | Adding cards, roles and playbooks |
| [Knowledge base](knowledge/README.md) | How the cards work and how to add one |

## Contributing

Contributions are welcome: new knowledge cards, playbooks, fixes and ideas. Read [CONTRIBUTING.md](CONTRIBUTING.md) first. In short, cards are written in your own words with a credited, dated source, nothing ships without tests passing, and people-facing text follows the house style (British English, no dashes).

```
python3 -m pytest -q
```

Found a bug or have a question? [Open an issue](https://github.com/Seifudinsec/hookline/issues).

## Licence

[MIT](LICENSE). The knowledge base summarises published work in our own words and credits each source; the ideas belong to their authors. Claude, LinkedIn and Python are trademarks of their owners. Hookline is an independent project and isn't affiliated with Anthropic.
