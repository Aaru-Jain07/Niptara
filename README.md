<p align="center"><img src="docs/hero.svg" alt="Niptara: get paid what the law says you're owed" width="100%"></p>

<p align="center">
<img src="https://img.shields.io/badge/law-MSMED%20Act%202006-14302e?style=flat-square">
<img src="https://img.shields.io/badge/interest-18.75%25%20a%20year-c8472f?style=flat-square">
<img src="https://img.shields.io/badge/languages-13-e39b2d?style=flat-square">
<img src="https://img.shields.io/badge/backend-Python%20stdlib-2e8b57?style=flat-square">
<img src="https://img.shields.io/badge/tests-passing-2e8b57?style=flat-square">
</p>

**Niptara** (निपटारा, "settlement") helps India's micro and small businesses recover late payments. It reads invoices and chats, runs each invoice on the legal clock, works out Section 16 interest, writes every reminder and notice in the buyer's language, scores buyers, compares selling the invoice on TReDS, and builds the case for the government's MSME ODR portal. Big buyers and their CAs get the other side: 43B(h) tax exposure and the MSME-1 list.

Built by team **Mariners** for the FirstCheq Build with AI challenge.

## 60-second summary

| | |
|---|---|
| **Problem** | ₹8.1 lakh crore is locked in delayed payments to small firms ([white paper, Feb 2026](https://www.businesstoday.in/industry/story/rs-81-lakh-crore-stuck-in-dues-msme-growth-hinges-on-dispute-reform-warns-white-paper-518307-2026-02-27)). MSME Samadhaan logged 2,56,892 cases worth ₹55,244 crore; ₹20,979 crore was still pending in Aug 2026 ([Tribune](https://www.tribuneindia.com/news/business/msme-bill-could-be-an-ibc-moment-for-delayed-payments-if-implemented-well-crisil-intelligence/)). |
| **Who** | Micro and small manufacturers and service firms registered on Udyam, and the buyers and CAs on the other side. |
| **What's different** | One app for the whole journey: reading the paper, the legal clock, interest, escalating messages in 13 languages, buyer risk, TReDS, the ODR case, and the buyer's own compliance. ICAI's MSMEGuard covers the CA side of 43B(h); Niptara covers the supplier getting paid, and the buyer side too. |
| **AI** | Reads messy documents with quote-checked fields, rewrites messages with every number locked, reads buyer replies, and answers questions through Munshi. It never decides a rupee. |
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

1. Open the site. The hero and the scroll story are photographs of one supplier's desk (rendered in Blender): the invoice, the WhatsApp chat in Hindi, the stamp, the paid invoice. The day counter on the story shows the real interest on ₹4,80,000.
2. Scroll on: the **live sample ledger** is worked out on the server as you load it; **Real cases** shows seven reported court cases with sources, and the engine re-works the interest in one of them.
3. **Try the legal clock**: change the credit days to 90 and watch the law cap it at 45. Drag round the dial.
4. **Open as supplier** (or Try the demo). A **Guided path** opens at the bottom left: seven real tasks across three seats. Each step ticks only when the saved workspace shows it happened.
5. Supplier: **Invoices → Read a document → Use a sample** (or a photo/PDF when the Gemini key is set), then **Add as invoice**.
6. **Recover**: write a reminder in Hindi or Tamil, mark it sent, **Make a reply link**, open it as the buyer and answer, then **Check for answers**. Build the **ODR case** for Orion's oldest invoice.
7. Switch the **seat** (top bar) to **Buyer**: Payables shows the 43B(h) deduction at risk and the MSME-1 list; the Pay calendar lays out what's due this week.
8. Switch to **CA**: one list of three clients with their overdue money and tax exposure; open one to work on its books.
9. Press **?** anywhere for the glossary (37 terms), or ask **Munshi** "Who should I chase first?" by voice or text.

## What's real

| Shown | Source |
|---|---|
| ₹8.1 lakh crore stuck in delayed payments | [White paper via Business Today, Feb 2026](https://www.businesstoday.in/industry/story/rs-81-lakh-crore-stuck-in-dues-msme-growth-hinges-on-dispute-reform-warns-white-paper-518307-2026-02-27) |
| 2,56,892 Samadhaan cases, ₹55,244 crore; ₹20,979 crore pending | [Samadhaan data to 14 Aug 2026, via Tribune](https://www.tribuneindia.com/news/business/msme-bill-could-be-an-ibc-moment-for-delayed-payments-if-implemented-well-crisil-intelligence/) |
| Bank Rate 6.25%, interest 18.75% | [RBI policy, Dec 2026](https://www.rbi.org.in/scripts/FS_PressRelease.aspx?prid=64220) |
| Aibak Electric (J&K HC), IHBAS v MI2C (Delhi HC), SRK Metals (Gauhati HC), TN Cements (SC), Silpi, Mahakali Foods, Sonali Power | Linked from each case card in `niptara/cases.py` and on the site |
| Sample businesses (Shreeji Precision Works, Orion Autoparts, Joshi & Associates) | Made up for the demo and labelled as samples. Dates move with today. |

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
| Landing | Photoreal desk renders as hero and a four-shot scroll story with a live interest counter, sourced numbers, three seats, live sample ledger from the server, seven real court cases, where the AI works and where it doesn't, the Act section by section, comparison with today's options, live calculator and interest dial, planned pricing, FAQ, 13 languages |
| Sign-in | Photo backdrop; choose supplier, buyer or CA when you sign up; password eye, Caps Lock warning, strength meter; demo in any seat |
| Seats | **Supplier**: invoices, recovery, reply links, ODR case, cash now. **Buyer**: MSME payables, 43B(h), MSME-1, pay calendar. **CA**: client list, open any client's books, tax audit check |
| Guided path | Seven steps across the three seats; each ticks from the saved workspace, never from a click count; tap a step to jump there |
| Buyer reply link | `/respond?id=…`: the buyer promises a date, says paid (UTR), raises a dispute or asks a question; answers return to the invoice with their date |
| Glossary | 37 plain-language terms with where each shows up in the app; book icon, `?` key, `/glossary` |
| Command centre | Overview with count-ups and ageing bars, invoices with filters and search, invoice detail with the legal timeline and payments, buyer score rings, recovery ladder, reply reader, ODR case with Word download, TReDS comparison, AI morning brief, money-in forecast by week, Udyam-date and 3-year limitation warnings, Law & cases view, photo/PDF reading, settings with category worked out, alerts bell with device notifications, AI on/off indicator, soft tonal sounds |
| Munshi | Robot helper in every screen, voice (Chrome, Edge) or text in 13 languages, answers from your numbers |

## Honest capability matrix

| Works now | Needs a key | Not yet |
|---|---|---|
| Law engine, interest, 43B(h), MSME-1, buyer risk, TReDS sums, ODR pack, templates in English, Hindi and Marathi, CSV import, three seats, guided path, glossary, real cases, demo | Reading photos and PDFs, AI reading of chats and other languages, AI rewording in 10 more languages, AI brief and Munshi answers, saved accounts, reply links the buyer opens on their own phone (same-device preview works without keys) | automatic WhatsApp sending (paid API; messages open in your own WhatsApp), official Udyam and GST checks (need a company account with API Setu), live TReDS quotes, password reset by email |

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
