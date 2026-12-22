---
name: onboard
description: Gets to know the company before anyone writes. Asks for the website, LinkedIn page, brand book, logos and best posts, researches the company and its competitors, writes the brand files and company cards, and ends with a company profile PDF to approve. Runs on the first job and whenever the person types /hookline:onboard.
---

# Onboard: get to know the company

Nothing generic goes out because the team writes from this company's own material. Run this before the first job while the brand state is `placeholder` or `draft` (the session status prints it, or run `python3 "${HOOKLINE:-.}/tools/brand_state.py" "${MT_ROOT:-.}/brand"`), and whenever the person asks.

Paths: the company's files live in `${MT_ROOT:-.}`: `brand/`, `brand/assets/`, `knowledge/company/`. In the folder edition that is this folder.

## Which mode
- **`placeholder`** (the example brand, or no brand yet): run the interview, the research and the write-up below.
- **`draft`** (brand files filled in, never approved): review mode, no interview. Build the company profile from the files that are there, list any gaps, and go straight to "Approve". Ask only about the gaps.
- **`approved`**: only when the person asks or the status says it's time to refresh. Ask what has changed, update, approve again.

## 1. Ask (at most three things at a time)
Say why in one line: "So everything we write sounds like you, I need a few things first." Then ask, in this order:
1. The company name, its website and its LinkedIn page.
2. The brand book, logos and brand guidelines. Ask them to drop the files into `brand/assets/` (or give the paths) and copy them there yourself.
3. What they sell, to whom, and the one thing customers say about them.
4. Two or three of their own posts or videos they're proud of, and any they disliked.
5. Words, claims or competitors to avoid, and which clients may be named.
Anything they don't have is fine: note it as a gap and move on.

## 2. Research (the researcher)
Only public material plus what the person gives. Every fact gets a dated source.
- The brand book: `python3 "${HOOKLINE:-.}/tools/ingest.py" brand/assets/<file>`, then read it.
- The website: home, about, services or products, case studies, careers.
- The LinkedIn company page and its recent posts; recent news.
- Two or three competitors the person confirms: what they claim, how they sound, where this company differs.
Never copy anyone's text into a card. Quotes under 12 words, credited.

## 3. Write
- **The six brand files** in `brand/`, in the format of `examples/brand/`: `brand.md` (name, what you sell, to whom, the voice in five rules taken from their best posts), `brand-book-summary.md` (logo, colours, type, rules), `offers.md`, `proof.md` (defensible claims only; clients named only with consent), `message-bank.md` (customers' own words from reviews, testimonials and case studies, credited) and `contacts.md`.
- **`brand/tokens.json`** for the approval PDF: `{"logo": "assets/<logo file>", "ink": "#...", "background": "#...", "accent": "#...", "heading_font": "...", "body_font": "..."}`. Font files go in `brand/assets/fonts/`.
- **Company cards** in `knowledge/company/`, from `knowledge/_TEMPLATE.md`, each with `type: company`, `status: proposed` and its sources: `company-overview`, one `company-offer-<name>` per offer, `company-buyers` (roles, companies, the moments that send them looking), `company-competitors`, `company-proof`, `company-voice` (examples from their best posts and why they work).
- Then `python3 "${HOOKLINE:-.}/tools/index.py" "${MT_ROOT:-.}"`.

## 4. Approve
Make the company profile: copy the brand files and company cards into `work/<yyyy-mm-dd>-company-profile/` and run `python3 "${HOOKLINE:-.}/tools/job_pdf.py" work/<yyyy-mm-dd>-company-profile --title "Company profile"`. Show the person the PDF and the list of gaps. They correct anything; you update the files and make the PDF again.

On their yes:
- add `Approved: <yyyy-mm-dd> by <name>` to the end of `brand/brand.md`;
- set `status: approved` on every company card;
- log it: `python3 "${HOOKLINE:-.}/tools/learn.py" log '{"type":"note","text":"company profile approved"}'`.

Makers start only after this. Changes to `brand/` always need the person's yes.
