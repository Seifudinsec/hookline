# Hookline

A full marketing team that lives in a folder. Open it in Claude Code, say what you need ("a LinkedIn post on AI readiness for bank CIOs", "plan January", "a 45-second video on our DevSecOps framework") and eight specialist roles take it from idea to finished, checked drafts. Every draft, every piece of feedback and every post result teaches the team something, so it gets better the more you use it.

```
you ask -> strategist -> researcher -> writer / scriptwriter / designer -> critic -> you approve -> you post -> results -> the team learns
```

It's built on what proven marketers teach (Byron Sharp, Binet and Field, April Dunford, Eugene Schwartz, Ann Handley, SparkToro, Wynter, Hormozi and short-form creators), summarised in our own words with credit, in a knowledge base of 141 cards.

## What it does
| You want | You get |
|---|---|
| A LinkedIn post | The post, three alternative hooks, sources for every claim, a critic's scorecard |
| A carousel | Slide text and a built carousel in your brand, checked at phone size |
| A video | A packaged script and a checked brief handed to the video studio |
| A campaign | A one-page diagnosis, the message, brand and sales tracks, an offer, a calendar, how to measure |
| To know what's working | Lessons from your own results, with how sure the team is |
| To teach it something | Drop in a video, PDF, article or link; it studies it and adds what's useful |

## How to get it
You need [Claude Code](https://claude.com/claude-code) and Python 3.10 or newer.

**As a plugin** (the team in any project you open):
```
/plugin install hookline --marketplace Seifudinsec/hookline
```
On Claude Code older than 2.1.275, use two commands: `/plugin marketplace add Seifudinsec/hookline`, then `/plugin install hookline@hookline`. Open your project and say **hi**. Claude offers to run setup, which makes a `hookline/` folder in the project for your brand, jobs, results and lessons. Plugin updates never touch that folder.

**As a folder** (one repository for the whole team): clone this repository, open it in Claude Code and say **hi**. Claude runs `./setup.sh` for you (about 2 minutes, plus an optional 500 MB for learning from videos).

Full walkthrough: [docs/USER-GUIDE.md](docs/USER-GUIDE.md).

## The team
| Role | Job |
|---|---|
| Front door | Runs the pipeline in order and keeps the rules |
| Strategist | Who it's for, what they already know, the one message, brand or sales track |
| Researcher | Sources for every claim; studies anything new you give it |
| Copywriter | Posts, captions, emails, pages |
| Scriptwriter | Video scripts and the Video Studio brief |
| Designer | Carousels, covers, shoot checklists |
| Critic | Scores every draft before you see it |
| Planner | Calendars and series, with deliberate tests |
| Analyst | Logs results and feedback, reports what to repeat or stop |

## How it learns
Everything the team does is logged as an event: drafts, the critic's checks, your verdicts, post results and new sources. The learning engine turns that evidence into lesson cards ("on LinkedIn posts, question hooks do 40% better, medium confidence, n=7"). Repeated feedback ("too salesy", three times) becomes a proposed house rule for you to approve. Lessons are shown at the start of every session and beat general advice for your audience. Details: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md#43-lesson-rules).

## Rules it never breaks
- It never posts, sends or schedules anything. You do.
- Video voice-overs are always a real person.
- No claim without a dated source; no client named without consent.
- No copied or pirated material in the knowledge base.

## Use it for your own brand
Replace the files in `brand/`. Everything else is general.

## Documentation
| Document | For |
|---|---|
| [User guide](docs/USER-GUIDE.md) | Everyone: setup and daily use |
| [Architecture](docs/ARCHITECTURE.md) | How it's built |
| [Decisions](docs/decisions/) | The key choices and their trade-offs |
| [Maintaining](docs/MAINTAINING.md) | Adding cards, roles and playbooks; the public edition |
| [Contributing](CONTRIBUTING.md) | Rules for changes |
| [Knowledge base](knowledge/README.md) | How the cards work |

## Status
Built 18 December 2026: knowledge base, nine skills, learning engine, ingest, video hand-off and public export, with 186 automated checks. Next: first real jobs, first results loop, names and the public edition.
