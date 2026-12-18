# The knowledge base: how the team thinks

Every agent on the team reads from here before it writes anything. It's organised the way a senior marketer's head is: a few laws that hold everywhere, methods for doing the work, recipes for common jobs, and a memory of what worked.

## The layers

| Folder | What it holds | Example | Who reads it most |
|---|---|---|---|
| `principles/` | Laws backed by evidence. They change slowly and win every argument. | The 95:5 rule, mental availability | Strategist, critic |
| `frameworks/` | Step-by-step methods, each with a source. | Positioning in 10 steps, the triple hook, five levels of awareness | Everyone |
| `playbooks/` | Recipes for a job. Each one says which frameworks to use, in what order. | LinkedIn post, short video script, campaign plan | The agent doing the job |
| `formats/` | Channel specs: sizes, lengths, what wins on each channel. | LinkedIn carousel 1200 x 1500, 30 to 60 s video | Copywriter, designer |
| `checklists/` | Scorecards the critic runs before a person sees anything. | Hook test, claim check, brand check | Critic |
| `sources/` | One card per person or brand we learn from: who they are, their ideas, links. Points to the frameworks. | `people/april-dunford.md`, `brands/stripe.md` | Researcher, and anyone checking credit |
| `glossary/` | Short definitions of marketing terms, with a B2B example. | CAC, decoy effect, frequency capping | Everyone |
| `swipe/` | Real examples worth copying in spirit, each with a note on why it works. | A hook, a carousel, an ad | Copywriter, scriptwriter |
| `market/` | Who we sell to and where: buyers, region, channel data. | Kenyan banks on LinkedIn | Strategist, researcher |
| `learnings/` | What happened when we tried things. The analyst adds a line after each result. | "Question hooks beat statistic hooks 2:1 on carousels, Jan 2027" | Everyone, before repeating a format |

The brand itself (voice, design system, offers, proof points) lives in `brand/` next to this folder, so the open-source version can swap it out.

## How an agent uses it
1. Start at `INDEX.md`: find the job and load the playbook it names.
2. Load the frameworks and formats that playbook lists, and nothing else. Keep the context small.
3. Check `learnings/` for that format before repeating something.
4. The critic scores the draft against `checklists/`.
5. If two cards disagree, a principle beats a framework and a framework beats a tip. A learning from our own results beats all of them, for our own audience.

## Rules for every card
- Written in our own words. Never paste a creator's text. Quotes stay under 12 words and carry credit.
- Every claim or number has a dated source link.
- Each card has a "Use it for Example Co" line: the idea applied to a B2B tech firm selling to banks.
- One idea per card. If a card needs two headings for two ideas, split it.
- Card template: `_TEMPLATE.md`.
