<p align="center"><img src="docs/hero.svg" alt="Niptara: get paid what the law says you're owed" width="100%"></p>

<p align="center">
<img src="https://img.shields.io/badge/law-MSMED%20Act%202006-15244a?style=flat-square">
<img src="https://img.shields.io/badge/interest-18.75%25%20a%20year-d1495b?style=flat-square">
<img src="https://img.shields.io/badge/languages-13-f2a93b?style=flat-square">
<img src="https://img.shields.io/badge/backend-Python%20stdlib-1f9d6a?style=flat-square">
<img src="https://img.shields.io/badge/tests-passing-1f9d6a?style=flat-square">
</p>

**Niptara** (निपटारा, "settlement") helps India's micro and small businesses recover late payments. It reads invoices and chats, runs each invoice on the legal clock, works out Section 16 interest, writes every reminder and notice in the buyer's language, scores buyers, compares selling the invoice on TReDS, and builds the case for the government's MSME ODR portal. Big buyers and their CAs get the other side: 43B(h) tax exposure and the MSME-1 list.

Built by team **Mariners** for the FirstCheq Build with AI challenge.

## 60-second summary

| | |
|---|---|
| **Problem** | ₹8.1 lakh crore is locked in delayed payments to small firms ([white paper, Feb 2026](https://www.businesstoday.in/industry/story/rs-81-lakh-crore-stuck-in-dues-msme-growth-hinges-on-dispute-reform-warns-white-paper-518307-2026-02-27)). MSME Samadhaan logged 2,56,892 cases worth ₹55,244 crore; ₹20,979 crore was still pending in Aug 2026 ([Tribune](https://www.tribuneindia.com/news/business/msme-bill-could-be-an-ibc-moment-for-delayed-payments-if-implemented-well-crisil-intelligence/)). |
| **Who** | Micro and small manufacturers and service firms registered on Udyam, and the buyers and CAs on the other side. |
| **What's different** | One app for the whole journey: reading the paper, the legal clock, interest, escalating messages in 13 languages, buyer risk, TReDS, the ODR case, and the buyer's own compliance. ICAI's MSMEGuard covers the CA side of 43B(h); Niptara covers the supplier getting paid, and the buyer side too. |
| **AI** | Reads messy documents with quote-checked fields, rewrites messages with every number locked, reads buyer replies, plans the chase per buyer, drafts settlement offers, tells a buyer which bills to pay first with the cash they have, writes CA client notes, and answers questions through Munshi. It never decides a rupee. |
| **Rules** | Every date and rupee comes from `niptara/law.py`, which follows Sections 2(b), 15, 16, 17 and 18, and Income-tax 43B(h). |

## Try it

```bash
python dev_server.py        # no installs needed
# open http://localhost:8000 and press "Try the demo"
npm test                    # or: python -m unittest discover -s tests
```

The demo opens a **sample** workshop (made up, labelled as a sample) whose invoice dates move with today, so there is always something overdue.

### Keys (all free, none needs a card)

| Variable | Turns on | Without it |
|---|---|---|
| `GEMINI_API_KEY` | AI reading, rewording, reply reading, Munshi | Fixed rules and templates (English, Hindi, Marathi) |
| `GROQ_API_KEY` | Backup AI when Gemini is busy | Gemini only |
| `UPSTASH_REDIS_REST_URL`, `UPSTASH_REDIS_REST_TOKEN` | Accounts and saved workspaces | Local SQLite on a laptop; on Vercel, work stays in the browser |
| `NIPTARA_SECRET` | Sign-in tokens that survive restarts | Derived from the Upstash token |

Add them in Vercel → Settings → Environment Variables, then **redeploy**. `/status` checks each one live.

## Judge's 5-minute tour

1. Open the site. The landing is a **3D town drawn in the browser** (a workshop, the road, the buyer's tower, the facilitation council, people going about their day). Scrolling follows one invoice from delivery to payment in six acts, each asking one question: When does the legal clock start? The order says 90 days, is that allowed? How much is owed now? What do you send? Where do you file? What does the buyer pay? Each act has something to touch: a late-objection switch, a credit-days slider, the live interest meter, the real reminder in four languages, the case checklist, the receipt.
2. Below the story: paste a buyer's reply (English, Hindi or Hinglish) and see what it means; then **try to break the number lock** by editing an amount in a reminder.
3. The live sample ledger, seven real court cases with sources, the calculator and interest dial.
4. Pick a seat under **Who are you?** Each seat opens with its **own tour**:
   - **Story**: a short story (Rekha the supplier, Vikram the buyer, Neha the CA) where every step has a button that does the real thing: read an invoice, plan the chase, write the Hindi reminder, make a reply link, offer instalments, build the ODR case; or check the ledger, plan ₹15 lakh of payments, open a reply link, the MSME-1 list; or write a client note, open a client, add a client. **Back**, **Next** and **Play by itself**.
   - **What's left**: the open cases worked out from today, each with a button for the next step (build Orion's case, send Kaveri the interest demand, pay Shreeji before 31 March, file MSME-1 by 30 April).
   - **Checklist**: steps that tick only when the saved workspace shows they happened.
5. Press **?** anywhere for the glossary, or ask **Munshi** by voice or text.

## What's real

| Shown | Source |
|---|---|
| ₹8.1 lakh crore stuck in delayed payments | [White paper via Business Today, Feb 2026](https://www.businesstoday.in/industry/story/rs-81-lakh-crore-stuck-in-dues-msme-growth-hinges-on-dispute-reform-warns-white-paper-518307-2026-02-27) |
| 2,56,892 Samadhaan cases, ₹55,244 crore; ₹20,979 crore pending | [Samadhaan data to 14 Aug 2026, via Tribune](https://www.tribuneindia.com/news/business/msme-bill-could-be-an-ibc-moment-for-delayed-payments-if-implemented-well-crisil-intelligence/) |
| Bank Rate 6.25%, interest 18.75% | [RBI policy, Dec 2026](https://www.rbi.org.in/scripts/FS_PressRelease.aspx?prid=64220) |
| Aibak Electric (J&K HC), IHBAS v MI2C (Delhi HC), SRK Metals (Gauhati HC), TN Cements (SC), Silpi, Mahakali Foods, Sonali Power | Linked from each case card in `niptara/cases.py` and on the site |
| Sample businesses (Shreeji Precision Works, Orion Autoparts, Vighnaharta Packaging, the CA firm) | Made up for the demo and labelled as samples. Dates move with today. The story people (Rekha, Vikram, Neha) are made up too. |

## How it works

```mermaid
flowchart LR
  U[Supplier or buyer] --> W[Website: landing, sign-in, command centre]
  W -->|/api| P[Python API on Vercel]
  P --> L[law.py: acceptance, due date, s.16 interest, 43B h, MSME-1]
  P --> K[risk.py: buyer score]
  P --> A[talk.py: Gemini, then Groq]
  A -->|quote check, number lock| P
  P --> S[(Upstash Redis)]
  W --> N[WhatsApp or email, sent by the user]
  W --> O[ODR case file, filed by the user]
```

```mermaid
sequenceDiagram
  participant S as Supplier
  participant N as Niptara
  participant AI as AI model
  S->>N: paste invoice or chat
  N->>N: rules read the fields
  N->>AI: masked text
  AI-->>N: fields with quotes
  N->>N: keep only quotes found in the text
  N->>N: law engine: due date, interest
  S->>N: Write a reminder in Tamil
  N->>AI: template with fixed numbers
  AI-->>N: reworded text
  N->>N: every ₹, % and date still there? else use the template
  N-->>S: message, sent from the supplier's own WhatsApp
```

## The law, as code

| Rule | Where | Niptara |
|---|---|---|
| Day of acceptance; objection within 15 days | s.2(b) | Late objections don't stop the clock |
| Pay by agreed date, max 45 days; 15 with no agreement | s.15 | Caps credit above 45 days |
| Compound interest, monthly rests, 3 × RBI Bank Rate | s.16 | 18.75% a year (Bank Rate 6.25%, RBI policy of 4 Dec 2026); whole months compound, broken month simple |
| Amount due = principal + interest | s.17 | Claim total and month-by-month annexure |
| Reference to the Facilitation Council | s.18 | ODR case pack; new cases go on odr.msme.gov.in since 15 Oct 2025 |
| Buyer's deduction only when paid, unless paid in time | IT Act s.43B(h) | Buyer desk: deduction at risk this year |
| Interest not deductible | s.23 | Shown on the buyer desk |
| Half-yearly return of dues over 45 days | MSME-1 | Buyer desk list |

Payments clear principal first; each rupee that came late earned interest until it came. This is an assumption to check with a CA.

<details><summary><b>API</b></summary>

| Route | Does |
|---|---|
| `GET /api/demo` | Sample workspace and its results |
| `POST /api/compute` | Whole workspace through the law engine |
| `POST /api/extract` | Rules + AI reading with quote check |
| `POST /api/draft` | Message for a stage and language, numbers locked |
| `POST /api/reply` | What the buyer's reply means and the next step |
| `POST /api/odr` | Claim, annexure, checklist |
| `POST /api/buyer-check` | 43B(h), MSME-1, interest payable from a ledger CSV |
| `POST /api/ask` | Munshi |
| `POST /api/auth/signup`, `/login`, `GET/PUT /api/workspace` | Accounts |
| `GET /api/selftest` | Live check of engine, store and both AI providers |
</details>

## Features

| Area | What you get |
|---|---|
| Landing | A 3D town drawn on a canvas (works on phones, no WebGL needed) that the camera flies through as you scroll: six question-led acts with interactive cards and a day and interest counter; a buyer-reply reader; a number-lock demo you can try to break; sourced numbers, three seats, live sample ledger from the server, seven real court cases, where the AI works and where it doesn't, the Act section by section, comparison with today's options, live calculator and interest dial, planned pricing, FAQ, 13 languages |
| Sign-in | The 3D town slowly turning behind the form; choose supplier, buyer or CA when you sign up; password eye, Caps Lock warning, strength meter; demo in any seat |
| Seats | **Supplier**: invoices, recovery, reply links, ODR case, cash now. **Buyer**: MSME payables, 43B(h), MSME-1, pay calendar. **CA**: client list, open any client's books, tax audit check |
| Tours | A different tour per seat: a story whose steps press the real buttons (with Play by itself), a **What's left** list of open cases with a button for each next step, and a checklist that ticks from the saved workspace |
| AI tools | **Chase plan** (Buyers), **Settlement offer** with instalments or waived interest (Recover), **Pay with the cash I have** (buyer Payables), **Client note** (CA Clients). The rules compute every figure; the AI only words it, and a rewording that drops a number is thrown away |
| Buyer reply link | `/respond?id=…`: the buyer promises a date, says paid (UTR), raises a dispute or asks a question; answers return to the invoice with their date |
| Glossary | 37 plain-language terms with where each shows up in the app; book icon, `?` key, `/glossary` |
| Command centre | Overview with count-ups and ageing bars, invoices with filters and search, invoice detail with the legal timeline and payments, buyer score rings, recovery ladder, reply reader, ODR case with Word download, TReDS comparison, AI morning brief, money-in forecast by week, Udyam-date and 3-year limitation warnings, Law & cases view, photo/PDF reading, settings with category worked out, alerts bell with device notifications, AI on/off indicator, soft tonal sounds |
| Munshi | Robot helper in every screen, voice (Chrome, Edge) or text in 13 languages, answers from your numbers |

## Honest capability matrix

| Works now | Needs a key | Not yet |
|---|---|---|
| Law engine, interest, 43B(h), MSME-1, buyer risk, TReDS sums, ODR pack, templates in English, Hindi and Marathi, CSV import, three seats, tours, chase plan, settlement offers, pay-first plan, client notes (rules wording), glossary, real cases, demo | Reading photos and PDFs, AI reading of chats and other languages, AI rewording in 10 more languages, AI brief and Munshi answers, saved accounts, reply links the buyer opens on their own phone (same-device preview works without keys) | automatic WhatsApp sending (paid API; messages open in your own WhatsApp), official Udyam and GST checks (need a company account with API Setu), live TReDS quotes, password reset by email |

What is not proven yet: the AI has not been tested on a large set of real invoices; no real supplier has used Niptara end to end; the interest method for broken months and part payments should be confirmed by a CA.

## Responsible design

- Personal numbers (phone, email, PAN, bank account) are masked before text reaches an AI model.
- The AI never sets an amount or date; its reading is kept only where its quote appears in the source, and its messages only when every number survives.
- Niptara prepares messages and cases; the user sends and files them.
- Not legal advice.

## Tech and licences

Python 3 standard library (no installs), vanilla JavaScript, SVG and Canvas 2D (works without WebGL), WebAudio, Web Speech. Fonts: Space Grotesk, IBM Plex Mono and Noto (SIL Open Font License) via Google Fonts. Hosting: Vercel (Mumbai region). Storage: Upstash Redis.

## Team Mariners

Aaradhya Jain (lead) · Aaditya Kore · Vivan Chheda · Vivaan Bhimani
