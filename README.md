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

1. Open the site. The landing is a **3D industrial street in Bhiwandi, path-traced in Blender Cycles** (physical sky, soft sun shadows, haze, wet-road reflections, subsurface skin and leaves, signs and street lamps that light up at dusk) and rendered into 60 frames along one camera path. Scrolling scrubs through them from morning to evening while one invoice goes from delivery to payment in six steps, each asking one question, each with something to touch. A photoreal clip can replace the frames: see [docs/VIDEO-PROMPT.md](docs/VIDEO-PROMPT.md).
2. **Who are you?** Pick supplier, buyer or CA and answer a few questions, one per screen. Niptara works out your case with the real engine (legal due date, days late, interest, what applies to you) and opens **your own page** at the right screen: Recover for a late invoice, Payables for a buyer, Clients for a CA. It stays in the browser until you make an account.
3. **Demos** live in their own section: a supplier, a buyer and a CA demo with sample businesses. Each opens with a story tour whose buttons do every step for real (with Play by itself), a **What's left** list of open cases and a checklist. Your own page never mixes with a demo.
4. Below: a buyer-reply reader, a number lock you can try to break, the live sample ledger, seven real court cases, the calculator and dial.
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

**New in v4.5**
- **The road as a real model.** The landing is now one continuous camera move along a 1:100 tabletop model of the invoice's road, photographed the way an architect's model is: the six places (the Bhiwandi workshop, the buyer's plant in Chakan, its Pune office, the CA's office in Thane, the godowns on the Bhiwandi bypass, the Facilitation Council) stand on one model board on an oak desk, lit by a window, with real depth of field. In front of each place stands the paper of that step at real size: the tax invoice and a carton of machined flanges, the delivery challan stamped received, a desk calendar with 18 Sep ringed, the CA's Section 16 working with a calculator, the phone with the reminder sent on Day 60, the case file for the Council, and finally the invoice stamped paid with the money received on the phone. The camera stops at each place as you scroll, rises to show the whole road, then comes back to the workshop. 61 frames, 1600 wide, path-traced in Blender Cycles (`tools/film/plot.py`, `tools/film/diorama.py`, `tools/film/mkdocs.py`), scrubbed by scroll on a plain canvas: no WebGL, no video, nothing that slows the page. The live 3D layer of v4.4 is switched off.

**New in v4.4**
- **Live 3D, drawn in your browser.** Each place is still path-traced in Blender Cycles, and now people and cars move over it in real time with three.js (WebGL): twelve Rocketbox people walking with motion capture on the pavement and the road's edge, and cars driving both ways. The live layer uses the same camera as the still (lens, shift and crop matched), the same sun direction and strength for each hour, soft shadows on the pavement and road, contact shadows under feet and tyres, AgX tone mapping and the still itself as the light around them. A depth image of each still hides the live people behind poles, trees and parked tempos. Scripts: `tools/film/exportweb.py` (camera, sun and depth per place) and `tools/film/exportppl.py` (people and car as glTF). Without WebGL, or with reduced motion, the stills stay as they are.
- **Solid and smooth.** Every live person and car is drawn fully solid; each lane has one direction and one speed with its members spaced apart, so nobody passes through anybody. The car model's parts are merged by material (about 100 draw calls down to about 15), the glass is drawn without a second render pass, the layer runs at 30 frames a second, pauses off screen, and steps its own quality down if frames run slow (shadows off, then fewer pixels, then fewer walkers).
- **Lighter scroll.** The clips are gone, the page only repaints when you scroll, and the headline fits on every screen.

**New in v4.3**
- **Every place moves.** Each of the seven places now plays its own living clip as you scroll to it: people walking with Rocketbox motion capture, autos and cars driving past, rendered in Blender Cycles with motion blur. Each clip then gets a camera pass that makes it read as filmed rather than drawn: a slow handheld sway, glow around bright lights, a touch of colour fringing at the edges, a vignette and moving film grain that is stronger in the shadows (`tools/film/clip3.py`, `tools/film/post3.py`). Clips are 1280 wide on computers and a 480 by 600 crop on phones; the still of each place shows until its clip starts. Reduced-motion settings get the stills only.

**New in v4.2**
- **Seven places, not one building.** Each scroll step of the landing film is a different place along the invoice's road, path-traced in Blender Cycles: Rekha's workshop lane in Bhiwandi as the tempo is loaded, the buyer's plant gate in Chakan on delivery day, the buyer's glass head office in Pune while the bill waits, the CA's first-floor office on a Thane street when it turns late, the godowns on the Bhiwandi bypass at dusk while she chases, the Facilitation Council's office at night when she files, and the workshop again on the morning she's paid. Scripts: `tools/film/places.py` and `tools/film/scene2.py`.
- **Real people and cars.** The people are Microsoft Rocketbox scanned-style avatars (MIT) driven by Rocketbox's own motion-captured walking, phone, idle and paperwork movement, the way Vachan's street does it (`tools/film/rbx.py`). The cars are the Khronos CarConcept glTF model (CC BY 4.0), re-painted. The first moment's clip re-renders only the boxes around the walkers and traffic each frame (`tools/film/clip2.py`).
- **Real faces in the "Who are you?" picker**, the demo cards, the Open demos list and the sign-in page: Rekha, Vikram and Neha rendered from the same avatars in place of the drawn figures.

**New in v4.1**
- **The street film.** (Replaced in v4.2 by seven places.) The landing's scroll was one Bhiwandi lane of small workshops, path-traced in Blender Cycles at seven moments of the story, from the morning the order is loaded onto a tempo to the morning it is paid, with a slow drift and a living clip of people and autos for the first moment. The set is built from Vachan's street code (our own), with stand-in surface textures made by `tools/film/mktex.py`, shop signs for sample MSMEs, and our own people and vehicles (`tools/film/life.py`). Scripts: `tools/film/`.
- **Open demos** button in the hero: it asks which person you want to be (Rekha, Vikram or Neha) and opens that demo.
- The live real-buildings town now sits behind the sign-in page.

**New in v4**
- **The real town, live.** The landing draws 1,975 real building outlines and heights for Bhiwandi, Ghodbunder Road in Thane and CBD Belapur from Overture Maps (OpenStreetMap, Google Open Buildings, Microsoft), over Esri satellite imagery, lit by the sun where it actually stands at that minute. At night the streets darken and windows light up. The place, time and today's Bhiwandi temperature (Open-Meteo) show live. Buildings with no published height are drawn low, never guessed tall. The firms on it are samples. The Blender frames stay as the fallback.
- **Demo accounts** on the landing and the sign-in page: Rekha (supplier), Vikram (buyer), Neha (CA), one tap, no password.
- **Sign-in rebuilt**: the live Thane skyline beside the form, a clear note when accounts aren't switched on, and the demo accounts below.
- **Guide button** in the app's top bar, and **case walkthroughs** in What's left, different for each kind of case (overdue, disputed, due soon, past 45 days on the buyer side, MSME-1, empty books).
- **Today's messages** (supplier), **bank payment file** (buyer), **tax audit pack with Form 3CD clauses 22 and 26** (CA).
- New palette: warm ivory, deep teal and saffron.

| Area | What you get |
|---|---|
| Landing | A path-traced 3D street (60 Blender Cycles frames, scroll-scrubbed with cross-fades; the canvas town takes over if they fail, and a photoreal clip in `public/video/` takes over if present): six question-led acts with interactive cards and a day and interest counter; a buyer-reply reader; a number-lock demo you can try to break; sourced numbers, three seats, live sample ledger from the server, seven real court cases, where the AI works and where it doesn't, the Act section by section, comparison with today's options, live calculator and interest dial, planned pricing, FAQ, 13 languages |
| Sign-in | The 3D town slowly turning behind the form; choose supplier, buyer or CA when you sign up; password eye, Caps Lock warning, strength meter; demo in any seat |
| Seats | **Supplier**: invoices, recovery, reply links, ODR case, cash now. **Buyer**: MSME payables, 43B(h), MSME-1, pay calendar. **CA**: client list, open any client's books, tax audit check |
| Start | `/start`: one question per screen for each seat, then the real page for your case, worked out by the engine |
| Demos | A separate section with three demos |
| Tours | In demos, a different tour per seat: a story whose steps press the real buttons (with Play by itself), a **What's left** list of open cases with a button for each next step, and a checklist that ticks from the saved workspace |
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
- Building outlines: Overture Maps Foundation buildings theme (ODbL for OpenStreetMap parts, CDLA Permissive 2.0 for Google and Microsoft parts), extracted once into `public/data/town.json` by the script in `tools/town_buildings.py`. Satellite imagery: Esri World Imagery (Esri, Maxar, Earthstar Geographics), shown with credit.

Live 3D layer: three.js r170 (MIT, vendored in `public/vendor/three`), Microsoft Rocketbox avatars and motion capture (MIT), Khronos glTF Sample Models CarConcept (CC BY 4.0, logos removed). Python 3 standard library (no installs), vanilla JavaScript, SVG and Canvas 2D (works without WebGL), WebAudio, Web Speech. Fonts: Space Grotesk, IBM Plex Mono and Noto (SIL Open Font License) via Google Fonts. Hosting: Vercel (Mumbai region). Storage: Upstash Redis.

## Team Mariners

Aaradhya Jain (lead) · Aaditya Kore · Vivan Chheda · Vivaan Bhimani


Credits for the film: people and movement from Microsoft Rocketbox (MIT, Copyright (c) 2020 Microsoft); cars from the Khronos glTF Sample Assets "Car Concept" (CC BY 4.0, logos excluded); fonts Mukta (SIL OFL 1.1). Buildings, signs, tempos and autos are our own models; every business shown is a sample.
