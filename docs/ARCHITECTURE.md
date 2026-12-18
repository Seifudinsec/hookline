# Architecture

How the marketing team is built, how a job moves through it, and how it learns. For the reasons behind each choice, see the [decision records](decisions/).

## 1. System at a glance

```mermaid
flowchart LR
  P([Person]) -->|asks in plain words| FD[marketing-team skill<br/>front door]
  FD --> ST[strategist] --> RS[researcher] --> MK[makers<br/>copywriter, scriptwriter, designer]
  MK --> CR[critic] -->|PASS| P2([Person reviews])
  CR -->|REWRITE, max 2 rounds| MK
  P2 -->|approved| HO[hand-off<br/>work/job/final]
  HO -->|video| BC{brief_check.py} -->|READY| VS[[video studio]]
  HO -->|post, carousel, plan| P3([Person posts])
  P3 -->|results| AN[analyst]
  subgraph Brain [knowledge/]
    IDX[INDEX.md] --- PR[principles] --- FW[frameworks] --- PB[playbooks] --- CK[checklists]
    MA[market] --- SO[sources] --- GL[glossary] --- LE[learnings] --- IN[inbox]
  end
  ST & RS & MK & CR -.read.-> Brain
  subgraph Engine [learning engine]
    EV[(learnings/events.jsonl)] --> EVAL[learn.py evaluate] --> LE
  end
  FD & CR & P2 & AN -.log.-> EV
  NEW([Any new material]) --> ING[ingest.py] --> IN -->|researcher distils| FW
```

## 2. Components

| Component | Where | Responsibility | Inputs | Outputs |
|---|---|---|---|---|
| Front door | `.claude/skills/marketing-team/` | Runs the pipeline, enforces hard rules, opens `work/<job>/` | Request, `brand/`, lesson brief | A finished job folder, logged events |
| Strategist | `.claude/skills/strategist/` | Audience, awareness level, one message, track (brand or activation) | Principles, market, learnings | `angle.md` |
| Researcher | `.claude/skills/researcher/` | Sources for every claim; distils the inbox into cards | Web (Exa), inbox | `sources.md`, new or updated cards |
| Copywriter | `.claude/skills/copywriter/` | Posts, captions, carousel text, emails, pages | Playbook and its cards | Draft plus three alternative hooks |
| Scriptwriter | `.claude/skills/scriptwriter/` | Video scripts and the studio brief | Video playbook | `package.md`, `script.md`, `BRIEF.md` |
| Designer | `.claude/skills/designer/` | Carousels, covers, shoot checklists | `brand/`, formats | HTML, PNG or PDF |
| Critic | `.claude/skills/critic/` | Scores every draft; tracks where we fail | Scorecard, critic stats, feedback patterns | `critique.md`, a critique event |
| Planner | `.claude/skills/planner/` | Calendars and series, with deliberate tests | Matrix, repurposing cards, learnings | `calendar.md` |
| Analyst | `.claude/skills/analyst/` | Logs results and feedback, runs evaluate, reports | Numbers, screenshots, verdicts | Result and feedback events, lesson summary |
| Knowledge base | `knowledge/` | The shared brain (cards) | Research, the inbox, the engine | Cards loaded per playbook |
| Learning engine | `tools/learn.py` | Turns evidence into lessons | `learnings/events.jsonl` | `knowledge/learnings/*.md`, the brief |
| Ingest | `tools/ingest.py` | Learn from anything | File, URL, pasted text | `knowledge/inbox/*.md`, a source event |
| Brief checker | `tools/brief_check.py` | The gate to the Video Studio | `BRIEF.md` | READY or a list of problems |
| Card tools | `tools/card.py`, `tools/index.py` | Write cards in the house format; rebuild the index | Card data | Cards, `INDEX.md` |
| Session hook | `.claude/settings.json`, `tools/session.sh` | Status at session start | Setup marker, engine, inbox | Status block in context |
| Brand | `brand/` | Who we are; the only folder another company changes | People | Rules every role obeys |

## 3. A job, step by step

```mermaid
sequenceDiagram
  actor U as Person
  participant FD as front door
  participant S as strategist
  participant R as researcher
  participant M as maker
  participant C as critic
  participant E as learn.py
  U->>FD: "LinkedIn post on AI readiness for bank CIOs"
  FD->>FD: read lesson brief, open work/2027-01-08-ai-readiness/
  FD->>S: brief
  S-->>U: angle in five lines
  U->>S: yes
  S->>R: claims to verify
  R-->>M: sources.md
  M->>E: log draft (job, tags)
  M->>C: draft + 3 hooks
  C->>E: log critique (checks)
  C-->>U: PASS, draft ready
  U->>FD: approved with an edit ("less salesy")
  FD->>E: log feedback
  FD-->>U: final/ files. You post it.
  U->>FD: a week later: 1,800 impressions, 52 reactions, 9 comments
  FD->>E: log result, evaluate
  E-->>U: lesson cards updated
```

## 4. Data model

### 4.1 Knowledge card (`knowledge/**/*.md`)
```yaml
id: kebab-case, unique, equals the file name
type: principle | framework | playbook | format | checklist | source | term | swipe | market | learning
title: plain title
tags: [list]
used_by: [roles]
sources: [{name, url, date}]
confidence: high (research) | medium (practitioner consensus) | low (one claim or small sample)
updated: YYYY-MM-DD
```
Body sections: what it is, how it works, "Use it for Example Co", watch out, related (`[[card-id]]` links, all checked to resolve).

### 4.2 Event (`learnings/events.jsonl`, one JSON object per line, append only)
| type | Required fields | Example use |
|---|---|---|
| draft | job, tags | A post was drafted with hook=contrarian-take |
| critique | job, checks {check: bool} | The swap test failed |
| feedback | verdict (approved, edited, rejected), reason | "too salesy" |
| result | job, tags, metrics {impressions, reactions, comments, shares, clicks, enquiries} | How the post did |
| source | kind, source, inbox | A video was taken in |
| note | text | Self-reported attribution answers |
All events get `when` (ISO time) on write.

### 4.3 Lesson rules
- Score = 1000 x (reactions + 3 comments + 4 shares + 2 clicks + 50 enquiries) / impressions.
- Per job and tag key, a value's median is compared with the median of every other value. It needs n of 3 or more on both sides and a gap of 20% or more.
- Confidence: n of 3 to 5 is low, 6 to 11 medium, 12 or more high.
- Lessons are rewritten on every evaluate, so they follow the evidence up or down.

## 5. Folder layout
```
CLAUDE.md                 instructions for Claude
README.md                 for people
setup.sh                  one-time setup
.claude/skills/           the nine skills
.claude/settings.json     session hook
brand/                    who we are
knowledge/                the brain; INDEX.md is generated
tools/                    learn, ingest, brief_check, card, index, session.sh
tests/                    pytest suite (runs in setup)
work/<date>-<job>/        angle, sources, drafts, critique, final
learnings/events.jsonl    raw evidence
research/                 the original study
docs/                     spec, architecture, plan, decisions, guides
```

## 6. Interfaces with other systems
| System | Direction | Contract |
|---|---|---|
| video studio | out | `BRIEF.md` in `recipes/BRIEF-TEMPLATE.md` format plus a `Recommended style` section; must pass `brief_check.py` |
| Exa / web search | in | Used by the researcher; every fact stored with link and date |
| LinkedIn analytics | in | People paste numbers or screenshots; the analyst logs them |
| GitHub | out (people only) | People push; Claude never publishes |

## 7. Quality and safety
- The critic gate on every draft; at most two rewrite rounds, then the person decides.
- Hard rules in `CLAUDE.md` (no publishing, no AI voices, sourced claims, consent, no copied or pirated text).
- The learning engine proposes; people approve changes to `brand/` and rules.
- Tests: the learning engine, ingest and the brief checker, run on every setup.

## 8. Platform
Python 3.10+ standard library for the engine; `faster-whisper` (optional) for video and audio; `pdftotext` or `pymupdf` (optional) for PDFs. Mac, Linux and Windows (Git Bash) via `setup.sh`.
