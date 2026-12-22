# Changelog

## 0.3.0 (2026-12-22)
- Every role works only from the knowledge base. Drafts open with a "Built from" block naming the playbook, structure, hook type, format and cards used; `tools/kb_check.py` checks it, and the critic's scorecard now starts with three knowledge base checks (`kb-playbook`, `kb-structure`, `kb-hook-type`).
- Playbooks name the structures and formats they allow; the hook types card lists its ten options.
- The gap rule: when no card covers a job, the team stops, the researcher runs gap research and writes proposed cards, the person approves them, and the job resumes.
- Follow-ups in a conversation go back through the front door.
- Playbooks say what every draft must name (`needs:`); a draft that leaves out its structure or hook type fails the check. Posted files have the Built from block stripped (`kb_check.py --strip`).
- Company onboarding (`/hookline:onboard`): on the first job Hookline asks for the website, LinkedIn page, brand book, logos and best posts, researches the company and its competitors, and writes the brand files, `brand/tokens.json` and company cards, ending with a company profile PDF to approve.
- The approval PDF (`tools/job_pdf.py`): every document in a job in one readable PDF in the company's brand, with the critic's verdict on the cover; an HTML page to print when no browser is found.
- The session status shows the brand state (`tools/brand_state.py`): placeholder, draft or approved.

## 0.1.0 (2026-12-18)
- Knowledge base: 144 cards (12 principles, 39 frameworks, 6 playbooks, 3 formats, critic scorecard, 3 market cards, 36 sources, 44 glossary terms), from 28 creator reels and five research runs.
- Nine skills: the front door and eight roles.
- Learning engine (`tools/learn.py`): events, lesson cards with confidence, feedback patterns, critic stats, session brief.
- Learn from anything (`tools/ingest.py`): video, audio, PDF, text, URL, pasted text into an inbox.
- Video hand-off gate (`tools/brief_check.py`).
- Public edition export with an allow-list (`tools/export_public.py`).
- Docs: design spec, architecture, five decision records, plan, user guide, maintaining guide.
- 186 automated checks.
- Fixes: video learning decodes with ffmpeg; the public edition passes its own tests.
