# User guide

For anyone in marketing, sales or leadership. You don't need to know how it works inside.

## 1. First time on a computer (about 5 minutes)
1. Install Claude Code and sign in.
2. Get the folder: ask whoever looks after it, or clone the repository.
3. Open the folder in Claude Code and type **hi**.
4. Claude sees setup isn't done and offers to run it. Say yes. It:
   - checks Python and makes a private environment,
   - installs the speech tools used to learn from videos (optional, about 500 MB),
   - runs the self-test, and ends with **SETUP: READY**.
5. If something needs you (for example installing Python), Claude gives short numbered steps and waits.
6. **Onboarding** (`/hookline:onboard`) runs before the first job. Claude asks for your website, LinkedIn page, brand book, logos and two or three posts you're proud of, three things at a time. It studies your company and two or three competitors, fills in the brand files and writes company cards, then shows you a company profile PDF. Correct anything, say yes, and the team starts. If the brand files are already filled in, it skips the questions and just asks you to approve the profile.

## 2. Every session
Claude opens with a short status: setup state, what the team has learned so far, and anything waiting to be studied. Then it offers:
1. Make something
2. Plan the next month
3. Share results so the team learns
4. Teach the team something new

## 3. Making something
Just say it: "A LinkedIn post for heads of IT at Tier 2 banks about why AI pilots stall." What happens:
1. **Questions** (at most three) if the goal, audience or deadline aren't clear.
2. **The angle**, in five lines: who it's for, what they already know, the one message, why it's ours. Say yes or change it.
3. **The drafts**, after research and the critic's check. Every draft is built from the knowledge base: it opens with a short "Built from" list naming the playbook, structure and hook type it used. If no card covers what you asked for, the team stops and says so; the researcher studies people who do it well, you approve the new cards, and the job carries on.
4. **The approval PDF**: `work/<date>-<name>/<date>-<name>-for-approval.pdf` holds everything for the job in one readable document, with the critic's verdict on the cover.
5. **Your verdict**: approve, edit or reject, from the PDF. Say why in a few words; the team learns from it.
6. **Hand-off**: the final files are in `work/<date>-<name>/final/`. You post them.

## 4. Videos
Ask for a video the same way. The scriptwriter writes the script and a brief, the brief checker confirms it's complete and sourced, and you take it to the video studio: open the studio and say "make a video from this brief" with the file. The studio does recording and the build. Voice-overs are always a real person.

## 5. Sharing results (the part that makes it smarter)
About a week after posting, paste the numbers or a screenshot: impressions, reactions, comments, shares, clicks, any enquiries. The analyst logs them and tells you what changed in the team's lessons. Once a month it asks for the answers to "how did you hear about us?" from new enquiries.

## 6. Teaching it something new
Give it anything: a video file, a PDF, an article link, a competitor's post you pasted. Say "learn from this". It goes into the inbox, the researcher studies it, adds what's useful to the knowledge base in its own words, and tells you what it added.

## 7. What it will never do
Post, send, schedule or upload anything; use an AI voice; make a claim without a source; name a client without consent; change the brand rules without your yes.

## 8. When something goes wrong
| You see | What to do |
|---|---|
| "Setup: NOT DONE" | Say "run setup" |
| "Can't transcribe" a video | Say "run setup"; it installs the speech tools |
| The critic keeps failing a draft | After two rounds you see what fails and decide |
| A lesson looks wrong | Say so. Lessons follow the evidence; your feedback is evidence too |
