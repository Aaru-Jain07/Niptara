<div align="center">

<a href="https://niptara-virid.vercel.app"><img src="docs/banner.svg" width="100%" alt="Niptara. Get paid what the law says you're owed."></a>

**Live site: https://niptara-virid.vercel.app**

<a href="https://niptara-virid.vercel.app"><img src="docs/landing.jpg" width="92%" alt="First page of Niptara: a tabletop model of the invoice's road, from the Bhiwandi workshop to the Facilitation Council"></a>

### Your buyer agreed to 90 days. The law says 45. Niptara works out every rupee of interest, writes the reminder in your buyer's language and builds the government case if they still don't pay.

![Installs](https://img.shields.io/badge/installs%20needed-0-1f6f43?style=for-the-badge)
![Law tests](https://img.shields.io/badge/law%20tests-30-b8410e?style=for-the-badge)
![Languages](https://img.shields.io/badge/languages-13-e0ae4a?style=for-the-badge)
![Interest](https://img.shields.io/badge/interest-18.75%25%20a%20year-d1495b?style=for-the-badge)
![Keys](https://img.shields.io/badge/API%20keys%20needed%20to%20run-0-1f6f43?style=for-the-badge)

**Team Mariners** · Aaradhya Jain (leader) · Aaditya Kore · Vivan Chheda · Vivaan Bhimani

Built for the **FirstCheq Build with AI** challenge.

</div>

---

## ⚡ 60-second summary for judges

| | |
|---|---|
| **What it is** | A website for India's micro and small businesses whose buyers pay late. The supplier adds an invoice (typed, a photo, a PDF or a pasted WhatsApp chat) and Niptara puts it on the legal clock of the MSMED Act: the due date, the days late, the interest, what to send next, and the case for the government's MSME ODR portal. Buyers and their CAs get the other side: what they owe, the tax they lose under 43B(h), and the MSME-1 list. |
| **Try it** | Open https://niptara-virid.vercel.app → **Open demos** → pick Rekha (supplier), Vikram (buyer) or Neha (CA). No sign-up, no password. Each demo starts a guided tour whose buttons do every step for real. |
| **Why we made it** | ₹8.1 lakh crore is stuck in delayed payments to small firms ([white paper, Feb 2026](https://www.businesstoday.in/industry/story/rs-81-lakh-crore-stuck-in-dues-msme-growth-hinges-on-dispute-reform-warns-white-paper-518307-2026-02-27)). MSME Samadhaan logged 2,56,892 cases worth ₹55,244 crore, and ₹20,979 crore was still pending in August 2026 ([Tribune](https://www.tribuneindia.com/news/business/msme-bill-could-be-an-ibc-moment-for-delayed-payments-if-implemented-well-crisil-intelligence/)). Most suppliers don't know that the 45-day limit overrides the 90 days in the order, or that the interest compounds every month. |
| **What is different** | One place for the whole road, from delivery to payment · Every rupee and date comes from the Act, never from the AI · Reminders that rise from polite to legal notice in 13 languages · A reply link the buyer answers from their phone · Settlement offers worked out by the Act · The buyer's and the CA's side in the same app |
| **Real connections** | RBI Bank Rate (6.25%, Dec 2026) · seven real court cases, with their numbers worked again · MSME ODR portal checklist · Google Gemini, with Groq Llama 3.3 70B as backup · Upstash Redis for accounts · WhatsApp and email, sent by the user |
| **Runs on** | Any laptop or phone. The landing is 61 pictures rendered in advance and shown as you scroll, so no graphics card is needed. The backend is Python's standard library, nothing to install. |
| **Honest limits** | It prepares messages and cases, and the user sends and files them. The AI is off until a key is added. [Full list ↓](#-what-is-real-and-what-is-not-yet) |

## ▶ Judge's 5-minute tour

**Short on time?** Press **Open demos** on the first screen and pick **Rekha**. The tour starts by itself.

1. **The road.** Scroll the landing page: one invoice of ₹4,80,000 goes from the Bhiwandi workshop to the buyer's plant, its office, the CA, the godowns where the chase happens, the Facilitation Council and back to the workshop, paid. Each step asks one question and has something to touch: an objection toggle, a credit-days slider, the interest meter, the reminder in any language, the case checklist and the final receipt.
2. **Who are you?** Pick supplier, buyer or CA and answer a few questions, one per screen. Niptara works out your case with the real engine and opens your own page at the right screen.
3. **Open demos → Rekha.** The supplier tour: read an invoice, plan the chase, write the Hindi reminder, send a reply link, offer instalments, build the ODR case. Press **Play by itself** to watch it without pressing anything.
4. **Open demos → Vikram.** The buyer: every bill checked against the 45-day limit, "I have this much cash: which bills first?", the 43B(h) tax at risk, the pay calendar and the MSME-1 list.
5. **Open demos → Neha.** The CA: every client's overdue money and tax exposure in one list, a client note written from their numbers, and a case ready for signature.
6. **Back on the landing**, paste a buyer's reply into **What is your buyer's reply really saying?**, then try to break the **number lock** by changing an amount in the reminder.
7. Press **?** anywhere for the glossary, or ask **Munshi**, the helper, by voice or text.

## 📸 Pictures

<table>
<tr><td width="50%"><img src="docs/road.jpg" alt="The model road, seen whole"><br>The whole road as one model, seen from above the desk</td><td width="50%"><img src="docs/due.jpg" alt="Day 45 on the landing"><br>Day 45: the order says 90 days, the law says 45</td></tr>
<tr><td width="50%"><img src="docs/start.jpg" alt="Start: one question per screen"><br>Start: one question per screen, then your own page</td><td width="50%"><img src="docs/tour.jpg" alt="The guided tour"><br>Rekha's demo with the tour on <b>What's left</b>: every open case with the button for its next step</td></tr>
<tr><td width="50%"><img src="docs/recover.jpg" alt="Supplier overview"><br>Supplier: what each buyer owes today, with interest, and what to send</td><td width="50%"><img src="docs/buyer.jpg" alt="Buyer overview"><br>Buyer: bills past the 45-day limit, interest owed and 43B(h) at risk</td></tr>
<tr><td width="50%"><img src="docs/ca.jpg" alt="CA clients"><br>CA: every client in one list, with a tax audit pack</td><td width="50%"><img src="docs/reply.jpg" alt="The buyer's reply, read"><br>What a buyer's reply means for the legal clock</td></tr>
</table>

![The seven steps of the landing road, one picture each](docs/steps.jpg)

## 🎨 The look

The landing is **one continuous camera move along a 1:100 tabletop model** of the invoice's road, photographed the way an architect's model is.

- **Six real places on one model board.** The Bhiwandi workshop lane, the buyer's plant gate in Chakan, its glass office in Pune, the CA's office in Thane, the godowns on the Bhiwandi bypass and the Facilitation Council, each built and path-traced in Blender Cycles from our own 3D sets, with shop signs in Marathi and Hindi.
- **The papers of each step, at real size.** In front of each place stands what that step is about: the tax invoice and a carton of machined flanges, the delivery challan stamped received, a desk calendar with 18 Sep ringed, the CA's Section 16 working and a calculator, the phone with the reminder sent, the case file for the Council, and the invoice stamped paid with the money received.
- **Like a photograph.** A dark studio wall, an oak desk, one soft window light, shallow depth of field and a light film grain.
- **Readable first.** The text sits on a dark shade at the left and every card stacks in that column, so the model and the papers stay clear on the right.
- **Light to scroll.** 61 frames, 1600 wide on computers and 800 on phones, in WebP, decoded before they are drawn. No WebGL, no video.
- **The app** uses warm ivory, deep teal and saffron, with Space Grotesk for headings and IBM Plex Mono for numbers.

## 🧰 What it does

| For the supplier | |
|---|---|
| 📄 **Read the paper** | A typed invoice, a photo, a PDF, a Tally export or a pasted WhatsApp chat. Every field the AI reads must quote the words it came from, or it is dropped. |
| ⏱️ **Legal clock** | Accepted on delivery unless the buyer objects in writing within 15 days. Due by the agreed date, never after 45 days, and in 15 days with nothing in writing. |
| 💰 **Interest** | Section 16: compound with monthly rests at three times the RBI Bank Rate, 18.75% a year today, per invoice and per part payment. |
| 🗓️ **Chase plan** | A plan per buyer for the next three weeks: what to send, on which day, by which channel, with the reason in one line. |
| ✍️ **Reminders in 13 languages** | Polite, firm, interest demand, legal notice. A rewording that changes one amount or date is thrown away. |
| 🔗 **Reply link** | The buyer opens a link on their phone and promises a date, says paid with the UTR, raises a dispute or asks a question. The answer comes back to the invoice with its date. |
| 🧐 **Reply reader** | Pasted replies in English, Hindi or Hinglish: a promise, a dispute, a part payment or a denial, and whether a complaint came in time. |
| 🤝 **Settlement offer** | Waive part of the interest or split into instalments. The Act works out the schedule; the AI writes the offer. |
| ⚖️ **ODR case** | Claim text, month-by-month interest annexure and the checklist for the MSME ODR portal, with a Word download. |
| 🏦 **Cash now** | Selling the invoice on TReDS against waiting, in rupees. |
| 🛡️ **Buyer score** | How each buyer has paid before, shown as a ring. |
| ⚠️ **Warnings** | Udyam registered after the supply, and invoices nearing three years past their due date. |

| For the buyer | |
|---|---|
| 📋 **Payables check** | Every MSME bill against the 45-day limit, from a ledger CSV. |
| 💵 **Pay with the cash I have** | Which bills to pay first to cut interest and tax loss. |
| 🧾 **43B(h)** | The deduction at risk this financial year. |
| 📅 **Pay calendar and MSME-1** | The half-yearly list of dues over 45 days, ready for April and October, and a bank payment file. |

| For the CA | |
|---|---|
| 👥 **Clients** | Every client's overdue money and tax exposure in one list. Open any client and work in their books. |
| 📝 **Client note** | Written from the client's numbers only. |
| 📑 **Tax audit pack** | Form 3CD clauses 22 and 26, and the case ready for the client's signature. |

| For everyone | |
|---|---|
| 🧭 **Start** | One question per screen for each side, then the real page for your case. |
| 🎬 **Demo accounts** | Rekha, Vikram and Neha, one tap, no password, kept apart from your own page. |
| 🗺️ **Guided tours** | A different story for each side whose steps press the real buttons, a **What's left** list of open cases, and a checklist that ticks from the saved workspace. |
| 📖 **Glossary** | 37 plain-language terms with where each shows up. Book icon, the `?` key, or `/glossary`. |
| 🤖 **Munshi** | The helper in every screen, by voice or text, answering from your own numbers. |

## 🏗️ Architecture

```mermaid
flowchart LR
  subgraph Browser
    L[Landing<br>model road, 61 frames] --> ST[Start<br>one question a screen]
    L --> SI[Sign-in and demos]
    ST --> A[The app<br>supplier · buyer · CA]
    SI --> A
    R[Reply link<br>on the buyer's phone]
  end
  A -->|/api| P[Python API on Vercel<br>api/index.py]
  R -->|/api| P
  P --> LAW[law.py<br>acceptance · due date · s.16 interest · 43B h · MSME-1]
  P --> RK[risk.py<br>buyer score]
  P --> RD[reader.py<br>fields with quotes]
  P --> AD[advise.py<br>chase plan · pay-first · client note]
  P --> T[talk.py]
  T --> G[Google Gemini]
  T --> Q[Groq Llama 3.3 70B]
  P --> S[(Upstash Redis<br>accounts and workspaces)]
```

### From an invoice to a reminder

```mermaid
sequenceDiagram
  participant S as Supplier
  participant N as Niptara
  participant AI as AI model
  S->>N: invoice photo or pasted chat
  N->>N: rules read the fields
  N->>AI: masked text
  AI-->>N: fields with quotes
  N->>N: keep only quotes found in the text
  N->>N: law engine: due date, days late, interest
  S->>N: write the reminder in Tamil
  N->>AI: template with fixed numbers
  AI-->>N: reworded text
  N->>N: every ₹, % and date still there? If not, use the template
  N-->>S: message, sent from the supplier's own WhatsApp
```

### The life of an invoice

```mermaid
stateDiagram-v2
  [*] --> Delivered
  Delivered --> Accepted: no written objection in 15 days
  Delivered --> Disputed: objection in time
  Accepted --> Due: agreed date, 45 days at most
  Due --> Late: day after the due date
  Late --> Chasing: polite, firm, interest demand, notice
  Chasing --> Settled: paid with interest, or an offer
  Chasing --> Case: ODR portal, Facilitation Council
  Case --> Settled: award or settlement
  Settled --> [*]
```

### Which step next?

```mermaid
flowchart TD
  A[Invoice] --> U{Udyam registered<br>before the supply?}
  U -->|no| X[The Act may not apply.<br>Ask your CA]
  U -->|yes| B{Written objection<br>within 15 days?}
  B -->|yes| D[Disputed: settle the complaint first]
  B -->|no| C{Past the due date,<br>45 days at most?}
  C -->|no| W[Nothing yet. A polite note a week before]
  C -->|yes| L{How late?}
  L -->|1 to 14 days| P[Polite reminder]
  L -->|15 to 29 days| F[Firm reminder with interest]
  L -->|30 days or more| I[Interest demand, then legal notice]
  I --> O{Still unpaid?}
  O -->|yes| ODR[Case on the MSME ODR portal]
```

No AI decides any amount here. `niptara/law.py` is plain rules, and the same rules run the landing page, the app and the tests.

## 🌐 Live connections

| Source | Used for | If it does not answer |
|---|---|---|
| [Google Gemini](https://ai.google.dev) | Reading papers, rewording, reading replies, plans, notes, Munshi | Falls back to Groq |
| [Groq](https://groq.com), Llama 3.3 70B | Backup when Gemini is busy | Fixed rules and templates in English, Hindi and Marathi |
| [Upstash Redis](https://upstash.com) | Accounts and saved workspaces | Work stays in the browser; local SQLite on a laptop |
| [RBI](https://www.rbi.org.in/scripts/FS_PressRelease.aspx?prid=64220) | Bank Rate 6.25%, so interest at 18.75% | Set in `law.py` with its date |
| [MSME ODR portal](https://odr.msme.gov.in) | Where new cases are filed since 15 Oct 2025 | The case pack is still made |

## 🚀 Run it

```bash
git clone https://github.com/Aaru-Jain07/Niptara.git
cd Niptara
python dev_server.py     # http://localhost:8000, nothing to install
npm test                 # 30 law tests (or: python -m unittest discover -s tests)
```

**Deploy:** import the repo in Vercel and press Deploy. `vercel.json` has every setting.

**Turn on the AI and accounts (all free, none needs a card):** in Vercel, open Settings → Environment Variables, add the keys below, then redeploy. `/status` checks each one live.

| Variable | Turns on | Without it |
|---|---|---|
| `GEMINI_API_KEY` | AI reading, rewording, reply reading, Munshi | Fixed rules and templates |
| `GROQ_API_KEY` | Backup AI when Gemini is busy | Gemini only |
| `UPSTASH_REDIS_REST_URL`, `UPSTASH_REDIS_REST_TOKEN` | Accounts and saved workspaces | Work stays in the browser |
| `NIPTARA_SECRET` | Sign-in tokens that survive restarts | Made from the Upstash token |

## ✅ What is real, and what is not yet

| Works now | Not yet |
|---|---|
| Legal clock, Section 16 interest, 43B(h), MSME-1, buyer score, TReDS sums, ODR case pack | Filing the case. The supplier files it on the ODR portal |
| Templates in English, Hindi and Marathi, CSV import, three sides, tours, glossary, real court cases, demos | AI rewording in the other 10 languages needs a key |
| Reply link the buyer answers from a phone | Sending by itself. The supplier sends from their own WhatsApp or email |
| Accounts and saved work once Upstash is connected | Bank or GST data pulled in by itself |
| Seven real court cases, with the interest worked again where the source gives numbers | A pilot with real suppliers, buyers and CAs |

- The AI has not been tested on a large set of real invoices yet.
- Payments clear principal first, and each rupee that came late earns interest until it came. A CA should confirm this for part payments and broken months.
- The MSMED (Amendment) Bill 2026 passed both Houses in August 2026. Niptara will switch on its changes once they are notified.
- The businesses, people and papers in the demos and on the landing are samples. Their dates move with today.

## 📚 Rules and sources

Rules checked in December 2026. Confirm with a CA before filing.

| Rule | What it says | Where in Niptara |
|---|---|---|
| MSMED Act s.2(b) | Goods are accepted on delivery unless the buyer objects in writing within 15 days | Acceptance date; late objections flagged |
| s.15 | Pay by the agreed date, never more than 45 days after acceptance; 15 days with nothing in writing | Due date with the 45-day cap |
| s.16 | Compound interest with monthly rests at three times the RBI Bank Rate | Interest per invoice and per part payment |
| s.17, s.18 | Recovery with interest through the Facilitation Council; new cases on the MSME ODR portal since 15 Oct 2025 | Claim text, annexure, checklist |
| s.22, s.23 | Buyers disclose unpaid MSME dues; the interest is not deductible | Buyer side |
| Income Tax s.43B(h) | Late payments to micro and small suppliers are allowed only in the year they are paid | 43B(h) at risk, pay-first plan |
| MSME-1 (MCA) | Companies report dues over 45 days every half year | Ready list for April and October |
| TReDS | Companies over ₹250 crore turnover must be on TReDS | Cash now against waiting |

### Courts behind it

| Case | What it means for you | Source |
|---|---|---|
| UT of J&K v. Aibak Electric Industries, J&K HC, 2026 | A defective award still leaves the principal and Section 16 interest owed | [TaxGuru](https://taxguru.in/corporate-law/invalid-msme-arbitration-award-cannot-defeat-statutory-payment-liability-high-court.html) |
| IHBAS v. MI2C Security, Delhi HC, 2026 | Monthly-rest interest upheld, full deposit ordered | [Judgment](https://delhihighcourt.nic.in/app/showFileJudgment/68006042026OMPCOMM2862024_160930.pdf) |
| SRK Metals v. State of Assam, Gauhati HC, 2026 | Interest is still owed after the principal is paid late | [LiveLaw](https://www.livelawbiz.com/msme/msme-suppliers-interest-claim-cannot-be-denied-merely-because-principal-dues-are-paid-gauhati-high-court-545791) |
| TN Cements v. MSEFC, Supreme Court, 2025 | An unpaid award can grow many times over | [SC Observer](https://www.scobserver.in/cases/validity-of-judicial-challenges-to-msefc-awards-tamil-nadu-cements-corporation-limited-v-micro-and-small-enterprises-facilitation-council/) |
| Silpi Industries v. Kerala SRTC, Supreme Court, 2021 | Register on Udyam before you supply | [Summary](https://aranlaw.in/msme-blog/most-important-msme-samadhan-cases-ruled-by-indian-courts/) |
| Gujarat Civil Supplies v. Mahakali Foods, Supreme Court, 2022 | A buyer's contract cannot take away the Council | [Summary](https://aranlaw.in/msme-blog/most-important-msme-samadhan-cases-ruled-by-indian-courts/) |
| Sonali Power v. MSEB, Supreme Court, 2025 | Claims more than three years old can be time-barred | [Summary](https://aranlaw.in/msme-blog/most-important-msme-samadhan-cases-ruled-by-indian-courts/) |

<details><summary><b>🗃️ Files</b></summary>

```
niptara/law.py        acceptance, due date, Section 16 interest, 43B(h), MSME-1
niptara/reader.py     reads invoices and chats, keeps only fields with quotes
niptara/talk.py       Gemini, then Groq, with the number lock
niptara/advise.py     chase plan, settlement offer, pay-first plan, client note
niptara/risk.py       buyer score
niptara/cases.py      the seven court cases and their numbers
niptara/demo.py       the sample businesses, with dates that move with today
niptara/store.py      accounts and workspaces (Upstash, or SQLite on a laptop)
niptara/app.py        the API routes
api/index.py          Vercel entry point
dev_server.py         local server, nothing to install
public/index.html     landing: the model road and the seven steps
public/start.html     one question per screen
public/app.html       the app for supplier, buyer and CA
public/respond.html   the buyer's reply link
public/js/landing.js  scroll, frames, the step cards
public/img/model/     the 61 model frames (and m/ for phones)
tools/film/           Blender scripts that build and render the model
tests/test_law.py     30 tests of the law engine
```

</details>

<details><summary><b>🔌 API</b></summary>

| Route | Does |
|---|---|
| `GET /api/demo` | Sample workspace and its results |
| `POST /api/compute` | Whole workspace through the law engine |
| `POST /api/extract` | Rules and AI reading with the quote check |
| `POST /api/draft` | Message for a stage and language, numbers locked |
| `POST /api/reply` | What the buyer's reply means and the next step |
| `POST /api/odr` | Claim, annexure, checklist |
| `POST /api/buyer-check` | 43B(h), MSME-1, interest payable from a ledger CSV |
| `POST /api/ask` | Munshi |
| `POST /api/auth/signup`, `/login`, `GET/PUT /api/workspace` | Accounts |
| `GET /api/selftest` | Live check of the engine, the store and both AI providers |

</details>

## 🤝 How AI was used

We used Claude (Anthropic) to write much of the code, check rules and prepare drafts. Our team chose the problem, directed the features and tested the result. Inside the app, no AI decides money: every rupee and date comes from a fixed rule in `law.py` with its source, and a message whose numbers changed is thrown away.

**Privacy:** phone numbers, emails, PAN and bank numbers are masked before any text reaches an AI model. Work stays in the browser until you make an account.

**Not legal advice.** Check the numbers with your CA before filing.

**Credits:** the model's places are our own Blender sets; people and movement from Microsoft Rocketbox (MIT); the car from the Khronos glTF Sample Assets "Car Concept" (CC BY 4.0, logos removed); fonts Space Grotesk, IBM Plex Mono, Noto and Mukta (SIL OFL 1.1). Every business shown is a sample.
