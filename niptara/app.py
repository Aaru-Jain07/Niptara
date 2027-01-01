"""Every /api route. Same code runs on Vercel (api/index.py) and on a laptop (dev_server.py)."""
import base64
import hashlib
import hmac
import json
import os
import re
import secrets
import time
from datetime import date, timedelta

from . import advise, cases, demo, law, reader, risk, store, talk, words

VERSION = '2.0.0'
STORE = None
STORE_ERR = ''
try:
    STORE = store.open_store()
except Exception as e:
    STORE_ERR = type(e).__name__


def secret():
    s = os.environ.get('NIPTARA_SECRET') or os.environ.get('UPSTASH_REDIS_REST_TOKEN') or os.environ.get('KV_REST_API_TOKEN')
    if not s:
        global _S
        try:
            return _S
        except NameError:
            _S = secrets.token_hex(32)
            return _S
    return hashlib.sha256(('niptara|' + s).encode()).hexdigest()


def sign(email, days=30):
    exp = int(time.time()) + days * 86400
    msg = '%s|%d' % (email, exp)
    sig = hmac.new(secret().encode(), msg.encode(), hashlib.sha256).hexdigest()
    return base64.urlsafe_b64encode(('%s|%s' % (msg, sig)).encode()).decode()


def who(token):
    try:
        raw = base64.urlsafe_b64decode((token or '').encode()).decode()
        email, exp, sig = raw.rsplit('|', 2)
        good = hmac.new(secret().encode(), ('%s|%s' % (email, exp)).encode(), hashlib.sha256).hexdigest()
        if hmac.compare_digest(sig, good) and int(exp) > time.time():
            return email
    except Exception:
        pass
    return None


def pw_hash(pw, salt=None):
    salt = salt or secrets.token_hex(16)
    return salt + '$' + hashlib.pbkdf2_hmac('sha256', pw.encode(), salt.encode(), 200_000).hex()


def pw_ok(pw, stored):
    salt = stored.split('$')[0]
    return hmac.compare_digest(pw_hash(pw, salt), stored)


def today_of(ws):
    return date.today()


def compute(ws, today=None):
    """The whole workspace through the law engine: every invoice, buyer, total and next step."""
    today = law.d(today) or date.today()
    prof = ws.get('profile', {})
    rate = float(ws.get('bank_rate') or law.BANK_RATE)
    cat = prof.get('category') or law.classify(prof.get('investment_cr'), prof.get('turnover_cr'))
    is_covered = law.covered(cat)
    rows = []
    for inv in ws.get('invoices', []):
        c = law.invoice(inv, today, rate)
        if not is_covered:
            c['interest'], c['total_claim'], c['steps'] = 0.0, c['outstanding'], c['steps'][:3]
            c['not_covered'] = True
        c['party'] = inv.get('party')
        c['number'] = inv.get('number')
        c['stage'] = law.stage_now(c)
        rows.append({'inv': inv, 'calc': c})
    by = {}
    for r in rows:
        by.setdefault(r['inv'].get('party') or 'Unknown', []).append(r['calc'])
    buyers = []
    meta = ws.get('buyers', {})
    for name, cs in by.items():
        sc = risk.score(cs)
        m = meta.get(name, {})
        open_amt = sum(c['outstanding'] for c in cs)
        sc.update({'name': name, 'open': round(open_amt, 2), 'interest': round(sum(c['interest'] for c in cs if c['outstanding'] > 0), 2),
                   'invoices': len(cs), 'on_treds': bool(m.get('on_treds') or float(m.get('turnover_cr') or 0) > 250),
                   'treds_reason': 'must be on TReDS (turnover above ₹250 crore)' if float(m.get('turnover_cr') or 0) > 250 else ('on TReDS' if m.get('on_treds') else 'not on TReDS'),
                   'city': m.get('city', '')})
        buyers.append(sc)
    buyers.sort(key=lambda b: (-b['overdue'], b['score']))
    open_rows = [r['calc'] for r in rows if r['calc']['outstanding'] > 0]
    overdue = [c for c in open_rows if c['status'] == 'overdue']
    ageing = {'Not yet due': 0, '1-30 days late': 0, '31-60 days late': 0, '61-90 days late': 0, '90+ days late': 0}
    for c in open_rows:
        dl = c['days_late'] if c['status'] == 'overdue' else 0
        k = 'Not yet due' if c['status'] != 'overdue' else '1-30 days late' if dl <= 30 else '31-60 days late' if dl <= 60 else '61-90 days late' if dl <= 90 else '90+ days late'
        ageing[k] += c['outstanding']
    todo = sorted([c for c in open_rows if c.get('stage')], key=lambda c: (-c['days_late'], -c['outstanding']))
    lag = {}
    for name, cs in by.items():
        done = [c['days_late'] for c in cs if c['status'] in ('paid late', 'paid on time')]
        lag[name] = round(sum(done) / len(done)) if done else 30
    weeks = [{'week': (today + timedelta(days=7 * k)).isoformat(), 'amount': 0.0} for k in range(8)] + [{'week': 'later', 'amount': 0.0}]
    for r in rows:
        c = r['calc']
        if c['outstanding'] <= 0 or c['status'] == 'disputed' or not c.get('due_on'):
            continue
        exp = max(today, law.d(c['due_on']) + timedelta(days=lag.get(r['inv'].get('party') or 'Unknown', 30)))
        k = (exp - today).days // 7
        weeks[min(k, 8)]['amount'] += c['outstanding']
    reg = law.d(prof.get('registered_on'))
    warnings = []
    if reg:
        early = [r['calc']['number'] or r['calc']['id'] for r in rows if law.d(r['inv'].get('invoice_date')) and law.d(r['inv'].get('invoice_date')) < reg]
        if early:
            warnings.append('%d invoice%s dated before your Udyam registration. Courts have held that the Act protects supplies made after registration (Silpi Industries, 2021).' % (len(early), '' if len(early) == 1 else 's'))
    barred = [c for c in (r['calc'] for r in rows) if c.get('limitation')]
    if barred:
        warnings.append('%d invoice%s close to or past the 3-year limit for a Council claim.' % (len(barred), '' if len(barred) == 1 else 's'))
    paid = [r['calc'] for r in rows if r['calc']['status'] in ('paid late', 'paid on time')]
    dso = round(sum(c['days_late'] for c in paid) / len(paid)) if paid else 0
    return {'today': today.isoformat(), 'category': cat, 'covered': is_covered, 'rate': 3 * rate, 'bank_rate': rate,
            'rate_source': law.BANK_RATE_SOURCE,
            'totals': {'open': round(sum(c['outstanding'] for c in open_rows), 2), 'overdue': round(sum(c['outstanding'] for c in overdue), 2),
                       'interest': round(sum(c['interest'] for c in open_rows), 2), 'claim': round(sum(c.get('total_claim', c['outstanding']) for c in open_rows), 2),
                       'count_open': len(open_rows), 'count_overdue': len(overdue), 'avg_days_late_paid': dso,
                       'late_interest_forgone': round(sum(c['interest_paid_late'] for c in paid), 2)},
            'ageing': [{'band': k, 'amount': round(v, 2)} for k, v in ageing.items()],
            'invoices': [r['calc'] for r in rows], 'buyers': buyers,
            'todo': [{'id': c['id'], 'party': c['party'], 'number': c['number'], 'stage': c['stage'], 'days_late': c['days_late'],
                      'outstanding': c['outstanding'], 'interest': c['interest']} for c in todo[:8]],
            'registered_before': prof.get('registered_on'), 'forecast': [dict(w, amount=round(w['amount'], 2)) for w in weeks],
            'warnings': warnings}


def extract_file(b64, mime, name=''):
    """A photo or PDF: Gemini writes out the words it sees, then the same checks run on that transcript."""
    if mime not in ('application/pdf', 'image/jpeg', 'image/png', 'image/webp'):
        return {'error': 'Send a PDF, JPG, PNG or WebP file.'}
    if len(b64) > 5_500_000:
        return {'error': 'That file is over 4 MB. Send a smaller copy.'}
    if not talk.key('GEMINI_API_KEY'):
        return {'error': 'Reading photos and PDFs needs the Gemini key on the server. Paste the text instead for now.', 'needs_key': True}
    sys_ = ('You read Indian business documents (invoice, purchase order, challan, court order, WhatsApp screenshot) in any language. '
            'Return {"transcript": every word you can read, in reading order, exactly as printed, "doc_type": short label}. Do not summarise.')
    try:
        d = talk.vision(sys_, 'Transcribe this document.', b64, mime)
    except Exception as e:
        return {'error': 'The AI could not read that file just now (%s). Try again, or paste the text.' % (getattr(e, 'code', '') or type(e).__name__)}
    t = (d or {}).get('transcript') or ''
    if not t.strip():
        return {'error': 'No readable text was found in that file.'}
    out = extract(t)
    out['transcript'] = t[:20000]
    out['doc_type'] = (d or {}).get('doc_type', '')
    out['from_file'] = True
    return out


def extract(text, use_ai=True):
    """Rules first; the AI fills gaps and is kept only where its quote is found in the text."""
    text = (text or '')[:20000]
    got = reader.read(text)
    ai_used, dropped = None, []
    if use_ai and talk.ai_on() and text.strip():
        sys_ = ('You read Indian business documents (invoice, purchase order, delivery challan, WhatsApp chat, email) in any language. '
                'Return {"fields": {name: {"value": ..., "quote": exact words copied from the text}}} for any of: number, invoice_date (YYYY-MM-DD), '
                'delivered_on (YYYY-MM-DD), amount (number in rupees), agreed_days (integer credit days), party (the buyer), gstin, udyam, '
                'promise_date (YYYY-MM-DD, a date the buyer promised to pay), objection (what the buyer complained about, if any), '
                'doc_type. Only include a field if the text states it. quote must be copied character for character.')
        try:
            d = talk.ask(sys_, text, wait=20, good=lambda d: isinstance(d.get('fields'), dict))
        except Exception:
            d = None
        if d and isinstance(d.get('fields'), dict):
            ai_used = True
            for k, v in d['fields'].items():
                if not isinstance(v, dict) or v.get('value') in (None, ''):
                    continue
                if not reader.quoted(text, str(v.get('quote', ''))):
                    dropped.append(k)
                    continue
                if k in got and str(got[k]['value']) == str(v['value']):
                    got[k]['by'] = 'rules + AI agree'
                elif k in got:
                    got[k]['ai_says'] = v['value']
                    got[k]['by'] = 'rules (AI read it differently)'
                else:
                    got[k] = {'value': v['value'], 'quote': v.get('quote'), 'by': 'AI, quote checked'}
    notes = []
    if 'agreed_days' in got:
        try:
            if int(got['agreed_days']['value']) > 45:
                notes.append('The paper says %s days, but Section 15 caps credit to micro and small suppliers at 45 days.' % got['agreed_days']['value'])
        except (TypeError, ValueError):
            pass
    if 'udyam' in got and not reader.udyam_ok(str(got['udyam']['value'])):
        notes.append('The Udyam number does not look complete.')
    return {'fields': got, 'ai': bool(ai_used), 'dropped': dropped, 'notes': notes}


REPLY_KINDS = ['promise to pay', 'quality dispute', 'asks for documents', 'part payment', 'denies receiving', 'cash flow excuse', 'no real answer', 'paid']


def read_reply(text, calc):
    """What did the buyer say, and what should the supplier do next? Rules give a first guess; the AI refines it."""
    t = reader.norm(text).lower()
    rule = 'no real answer'
    for k, pat in (('paid', r'\b(paid|transferred|utr|neft|rtgs|imps)\b|भुगतान कर दिया'), ('denies receiving', r'\b(not received|never received|no delivery|no record)\b|नहीं मिला'),
                   ('quality dispute', r'\b(defect|damage|rejected|quality|tolerance|short)\b|दिक्कत|खराब|खराबी'), ('asks for documents', r'\b(send|share).{0,20}(copy|challan|invoice|po|grn|ledger)\b'),
                   ('part payment', r'\b(part|partial|half)\b'), ('promise to pay', r'\b(will pay|by (?:mon|tue|wed|thu|fri|sat|sun)|next week|release|process(?:ed)? payment|kal|parso)\b|अगले हफ्ते|दे देंगे'),
                   ('cash flow excuse', r'\b(funds|cash|tight|waiting for (?:our )?client)\b')):
        if re.search(pat, t):
            rule = k
            break
    out = {'kind': rule, 'by': 'rules', 'quote': '', 'promise_date': None}
    if talk.ai_on() and text.strip():
        sys_ = ('You help an Indian micro or small supplier read a buyer\'s reply about an unpaid invoice. Return {"kind": one of %s, '
                '"quote": the exact words that show it, "promise_date": YYYY-MM-DD or null, "summary": one plain sentence}.') % json.dumps(REPLY_KINDS)
        try:
            d = talk.ask(sys_, text[:6000], wait=16, good=lambda d: d.get('kind') in REPLY_KINDS)
        except Exception:
            d = None
        if d and d.get('kind') in REPLY_KINDS and reader.quoted(text, str(d.get('quote', ''))):
            out.update({'kind': d['kind'], 'by': 'AI, quote checked', 'quote': d['quote'], 'summary': d.get('summary', ''), 'promise_date': d.get('promise_date')})
    nxt = {
        'paid': 'Ask for the UTR number and match it with your bank statement before you mark the invoice paid.',
        'promise to pay': 'Note the promised date. If it passes, send the interest demand the next day; the promise does not stop interest under Section 16.',
        'quality dispute': 'Check the dates: an objection raised more than 15 days after delivery does not stop the clock under Section 2(b). If it was in time, fix or credit-note the disputed part and claim the rest.',
        'asks for documents': 'Send the invoice, delivery challan or e-way bill and PO today, and note that the due date does not move.',
        'part payment': 'Record the part payment. Interest keeps running on the balance, and the rupees that came late still earned interest until they came.',
        'denies receiving': 'Share proof of delivery (signed challan, e-way bill, transporter receipt). Without proof, a Council case is hard.',
        'cash flow excuse': 'Offer a short written payment plan, or sell the invoice on TReDS if the buyer is on it. Interest still runs.',
        'no real answer': 'Move to the next step on the ladder.'}[out['kind']]
    late = calc.get('days_late', 0)
    out['next'] = nxt
    if out['kind'] == 'quality dispute' and calc.get('acceptance_note', '').startswith('objection came after'):
        out['next'] = 'This objection came more than 15 days after delivery, so the goods count as accepted and the clock keeps running. ' + out['next']
    out['days_late'] = late
    return out


def odr_pack(ws, inv_id, today=None):
    today = law.d(today) or date.today()
    inv = next((i for i in ws.get('invoices', []) if i.get('id') == inv_id), None)
    if not inv:
        return None
    rate = float(ws.get('bank_rate') or law.BANK_RATE)
    c = law.invoice(inv, today, rate)
    prof = ws.get('profile', {})
    months = []
    if c.get('interest_start') and c['outstanding'] > 0:
        start = law.d(c['interest_start'])
        r = c['rate'] / 100
        bal = c['outstanding']
        m = 0
        while law.add_months(start, m + 1) <= today and m < 60:
            a = law.add_months(start, m)
            b = law.add_months(start, m + 1)
            i = bal * r / 12
            months.append({'from': a.isoformat(), 'to': b.isoformat(), 'opening': round(bal, 2), 'interest': round(i, 2), 'closing': round(bal + i, 2)})
            bal += i
            m += 1
        last = law.add_months(start, m)
        days = (today - last).days
        if days > 0:
            i = bal * r * days / 365
            months.append({'from': last.isoformat(), 'to': today.isoformat(), 'opening': round(bal, 2), 'interest': round(i, 2), 'closing': round(bal + i, 2), 'days': days})
    f = words.facts(inv, c, prof, today.isoformat())
    checks = [
        ('Udyam registration certificate', bool(prof.get('udyam')), 'Registered before the supply, as the Supreme Court held in Silpi Industries (2021).' if prof.get('registered_on') and inv.get('invoice_date') and prof['registered_on'] <= inv['invoice_date'] else 'Check the registration date is before the invoice date.'),
        ('Copy of invoice %s' % (inv.get('number') or inv_id), True, ''),
        ('Purchase order or written agreement showing credit days', inv.get('agreed_days') not in (None, ''), 'Without it, 15 days applies.'),
        ('Proof of delivery (signed challan, e-way bill or GRN)', bool(inv.get('delivered_on')), ''),
        ('Ledger statement of the buyer account', True, ''),
        ('Reminders and notice sent, with dates', bool([e for e in ws.get('events', []) if e.get('invoice') == inv_id]), 'Niptara keeps these dates for you.'),
        ('Buyer PAN, GSTIN and registered address', bool(inv.get('gstin')), ''),
    ]
    claim = ('STATEMENT OF CLAIM (draft)\n\nClaimant: %s, %s enterprise, Udyam %s\nRespondent: %s\n\n'
             '1. The claimant supplied goods or services under invoice %s dated %s for %s.\n'
             '2. The goods or services were accepted on %s (%s).\n'
             '3. Under Section 15 of the MSMED Act, 2006, payment was due on %s (%s).\n'
             '4. %s remains unpaid as on %s, %d days after the due date.\n'
             '5. Under Section 16, compound interest with monthly rests at three times the RBI Bank Rate (%s%% a year) is payable from %s. '
             'Interest up to %s is %s, worked out month by month in Annexure A.\n'
             '6. The claimant asks the Council to direct payment of %s with further interest under Section 16 until the date of payment.\n') % (
        prof.get('name', ''), prof.get('category', 'micro'), prof.get('udyam', ''), inv.get('party', ''), inv.get('number') or inv_id,
        words.fdate(inv.get('invoice_date')), words.inr(inv.get('amount', 0)), words.fdate(c.get('accepted_on')), c.get('acceptance_note', ''),
        words.fdate(c.get('due_on')), c.get('terms_note', ''), words.inr(c['outstanding']), words.fdate(today.isoformat()), c.get('days_late', 0),
        f['rate'], words.fdate(c.get('interest_start')), words.fdate(today.isoformat()), words.inr(c['interest']), words.inr(c.get('total_claim', 0)))
    return {'invoice': inv, 'calc': c, 'annexure': months, 'checks': [{'item': a, 'ready': b, 'note': n} for a, b, n in checks],
            'claim': claim, 'portal': 'https://odr.msme.gov.in',
            'portal_note': 'Since 15 Oct 2025, new delayed-payment cases by micro and small enterprises are filed on the MSME ODR portal. You file it yourself; Niptara prepares the papers.'}


def buyer_check(csv_text, today=None):
    today = law.d(today) or date.today()
    rows = []
    for i, r in enumerate(reader.csv_rows(csv_text or '')):
        try:
            amt = float((r.get('amount') or '0').replace(',', ''))
        except ValueError:
            continue
        inv = {'id': r.get('invoice') or 'row%d' % (i + 1), 'party': r.get('supplier'), 'amount': amt, 'invoice_date': r.get('invoice_date'),
               'delivered_on': r.get('delivered_on') or r.get('invoice_date'), 'agreed_days': r.get('agreed_days') or None,
               'supplier_category': (r.get('category') or 'micro').lower(), 'supplier_activity': (r.get('activity') or 'manufacturing').lower(),
               'payments': [{'on': r['paid_on'], 'amount': float((r.get('paid_amount') or amt) or amt)}] if r.get('paid_on') else []}
        try:
            c = law.invoice(inv, today)
        except (ValueError, TypeError):
            continue
        rows.append({'inv': inv, 'calc': c})
    fy = law.fy_of(today)
    tx = law.tax_43bh(rows, fy, today)
    prev = law.tax_43bh(rows, fy - 1)
    m1 = law.msme1(rows, today)
    interest = round(sum(r['calc']['interest'] for r in rows if r['inv']['supplier_category'] in ('micro', 'small')), 2)
    due_soon = []
    for r in rows:
        c = r['calc']
        if c['outstanding'] > 0 and c['status'] == 'due' and c.get('days_to_due', 99) <= 10 and r['inv']['supplier_category'] in ('micro', 'small'):
            due_soon.append({'supplier': r['inv']['party'], 'id': r['inv']['id'], 'due_on': c['due_on'], 'amount': c['outstanding']})
    return {'rows': len(rows), 'this_year': tx, 'last_year': prev, 'msme1': m1, 'interest_payable': interest,
            'interest_note': 'Section 23: this interest is not a deductible expense.', 'pay_soon': due_soon,
            'suppliers': [{'supplier': r['inv']['party'], 'id': r['inv']['id'], 'category': r['inv']['supplier_category'], 'activity': r['inv']['supplier_activity'],
                           'due_on': r['calc']['due_on'], 'status': r['calc']['status'], 'outstanding': r['calc']['outstanding'], 'interest': r['calc']['interest']} for r in rows]}


def munshi(question, ws, lang='en', history=None):
    """The robot helper. It answers from the workspace numbers and the law notes only."""
    res = compute(ws)
    brief = {'totals': res['totals'], 'rate': res['rate'], 'category': res['category'], 'covered': res['covered'],
             'buyers': [{k: b[k] for k in ('name', 'grade', 'score', 'open', 'overdue', 'interest', 'advice', 'treds_reason')} for b in res['buyers']],
             'overdue': [{k: c.get(k) for k in ('number', 'party', 'outstanding', 'days_late', 'interest', 'due_on', 'stage', 'total_claim')} for c in res['invoices'] if c['status'] == 'overdue']}
    q = (question or '').strip()[:800]
    if talk.ai_on() and q:
        sys_ = ('You are Munshi, the helper inside Niptara, an app that helps Indian micro and small businesses get paid on time. '
                'Answer in %s, in 2 to 4 short plain sentences. Use ONLY numbers from DATA; never invent amounts or dates. Law you may use: '
                'MSMED Act s.15 (pay within agreed days, max 45, or 15 if no agreement), s.16 (compound interest, monthly rests, 3x RBI Bank Rate; now %s%% a year), '
                's.17, s.18 (refer to Facilitation Council; since 15 Oct 2025 filed on the MSME ODR portal), Income-tax s.43B(h) (buyer deducts late payments only when paid), '
                'TReDS (sell invoices to financiers; companies over Rs 250 crore turnover must be on it). If unsure, say so. Not legal advice. '
                'Return {"answer": "...", "numbers_used": ["..."]}.') % (words.LANGS.get(lang, 'English'), res['rate'])
        try:
            d = talk.ask(sys_, 'DATA: %s\n\nQUESTION: %s' % (json.dumps(brief, ensure_ascii=False), q), wait=20, good=lambda d: isinstance(d.get('answer'), str))
            if d and isinstance(d.get('answer'), str):
                return {'answer': d['answer'], 'by': 'ai'}
        except Exception:
            pass
    t = res['totals']
    top = res['buyers'][0] if res['buyers'] else None
    ans = ('You have %s open across %d invoices. %s is overdue, and interest under Section 16 adds %s. ' % (
        words.inr(t['open']), t['count_open'], words.inr(t['overdue']), words.inr(t['interest'])))
    if top:
        ans += 'Chase %s first: grade %s, %s overdue.' % (top['name'], top['grade'], words.inr(top['overdue']))
    return {'answer': ans, 'by': 'rules', 'note': 'The AI is off, so this is a fixed summary.' if not talk.ai_on() else ''}


def brief(ws, lang='en'):
    """Today's plan in a few lines. The AI writes it from the engine's numbers; without AI a fixed summary is used."""
    res = compute(ws)
    t = res['totals']
    todo = res['todo'][:5]
    facts = {'totals': t, 'rate': res['rate'], 'todo': todo, 'buyers': [{k: b[k] for k in ('name', 'grade', 'overdue', 'advice', 'on_treds')} for b in res['buyers'][:5]],
             'forecast': res['forecast'], 'warnings': res['warnings']}
    if talk.ai_on():
        sys_ = ('You are the collections advisor inside Niptara for an Indian micro or small business. Write today\'s plan in %s as 3 to 5 short bullet '
                'points, most urgent first: who to chase, with what step, what money is expected in the next 4 weeks, and any legal warning. Use ONLY '
                'numbers from DATA, written exactly as rupees with Indian commas. Plain words, no greeting. Return {"bullets": ["..."], "headline": "one sentence"}.') % words.LANGS.get(lang, 'English')
        try:
            d = talk.ask(sys_, 'DATA: ' + json.dumps(facts, ensure_ascii=False), wait=20, good=lambda d: isinstance(d.get('bullets'), list) and d['bullets'])
            if d and isinstance(d.get('bullets'), list):
                return {'headline': d.get('headline', ''), 'bullets': [str(b) for b in d['bullets'][:5]], 'by': 'ai'}
        except Exception:
            pass
    b = []
    for x in todo[:3]:
        b.append('%s: %s on %s (%s, %s late).' % (x['party'], {'nudge': 'send a friendly note', 'reminder': 'send a polite reminder', 'firm': 'send a firm reminder', 'interest': 'send the interest demand', 'notice': 'send the legal notice', 'odr': 'build the ODR case'}.get(x['stage'], 'follow up'),
                                                x['number'], words.inr(x['outstanding']), '%d days' % x['days_late'] if x['days_late'] else 'not yet'))
    nxt = sum(w['amount'] for w in res['forecast'][:4])
    b.append('About %s is likely to come in over the next 4 weeks, going by how each buyer has paid before.' % words.inr(nxt))
    b.extend(res['warnings'][:1])
    return {'headline': '%s overdue, with %s of interest owed by law.' % (words.inr(t['overdue']), words.inr(t['interest'])), 'bullets': b, 'by': 'rules'}


def route(method, path, body, ip='', auth=''):
    p = path.split('?')[0].rstrip('/')
    try:
        data = json.loads(body or b'{}') if body else {}
    except ValueError:
        return 400, {'error': 'That request was not valid JSON.'}
    if STORE and p.startswith('/api/') and method == 'POST' and p in ('/api/auth/login', '/api/auth/signup', '/api/extract', '/api/ask', '/api/draft', '/api/reply'):
        try:
            if STORE.hit('%s:%s' % (p, ip), 60) > 40:
                return 429, {'error': 'Too many tries in a minute. Wait a little and try again.'}
        except Exception:
            pass
    if p == '/api/health':
        return 200, {'ok': True, 'version': VERSION, 'ai': talk.ai_on(), 'store': STORE.name if STORE else 'none'}
    if p == '/api/selftest':
        out = {'version': VERSION, 'bank_rate': law.BANK_RATE, 'store': 'none'}
        if STORE:
            try:
                STORE.set('selftest', str(time.time()))
                out['store'] = STORE.name + ' yes'
            except Exception as e:
                out['store'] = STORE.name + ' no: ' + type(e).__name__
        elif STORE_ERR:
            out['store'] = 'error: ' + STORE_ERR
        out['ai'] = talk.works()
        ws = demo.workspace()
        r = compute(ws)
        out['engine'] = 'yes (%d invoices, %s interest)' % (len(r['invoices']), words.inr(r['totals']['interest']))
        out['secret'] = 'set' if os.environ.get('NIPTARA_SECRET') else 'derived from the store key' if (os.environ.get('UPSTASH_REDIS_REST_TOKEN') or os.environ.get('KV_REST_API_TOKEN')) else 'temporary (set NIPTARA_SECRET)'
        return 200, out
    if p == '/api/rates':
        return 200, {'bank_rate': law.BANK_RATE, 'interest_rate': 3 * law.BANK_RATE, 'source': law.BANK_RATE_SOURCE, 'limits': law.LIMITS}
    if p == '/api/demo':
        role = (path.split('role=')[1].split('&')[0] if 'role=' in path else 'supplier')
        ws = demo.workspace(role=role)
        return 200, {'workspace': ws, 'result': compute(ws), 'ledger': demo.ledger_csv()}
    if p == '/api/cases':
        return 200, {'cases': cases.worked(), 'stats': cases.STATS, 'bank_rate': law.BANK_RATE, 'rate_source': law.BANK_RATE_SOURCE}
    if p == '/api/plan' and method == 'POST':
        ws = data.get('workspace') or {}
        return 200, advise.plan(ws, compute(ws), data.get('lang', 'en'))
    if p == '/api/settle' and method == 'POST':
        out = advise.settle(data.get('workspace') or {}, data.get('invoice'), data.get('kind', 'instalments'), data.get('n', 3), data.get('waive_pct', 0), data.get('lang', 'en'))
        return (404 if out.get('error') else 200), out
    if p == '/api/paycash' and method == 'POST':
        chk = buyer_check(data.get('csv', ''))
        return 200, advise.paycash(chk, data.get('cash', 0))
    if p == '/api/client-note' and method == 'POST':
        cl = data.get('client') or {}
        w = cl.get('workspace') or {}
        if cl.get('type') == 'buyer':
            return 200, advise.client_note(cl, check=buyer_check(w.get('ledger', '')), lang=data.get('lang', 'en'), firm=data.get('firm', ''))
        return 200, advise.client_note(cl, res=compute(w), lang=data.get('lang', 'en'), firm=data.get('firm', ''))
    if p == '/api/brief' and method == 'POST':
        return 200, brief(data.get('workspace') or {}, data.get('lang', 'en'))
    if p == '/api/extract-file' and method == 'POST':
        out = extract_file(data.get('data', ''), data.get('mime', ''), data.get('name', ''))
        return (400 if out.get('error') else 200), out
    if p == '/api/share' and method == 'POST':
        if not STORE:
            return 503, {'error': 'Sharing a link with the buyer needs the database keys on the server.'}
        snap = data.get('snapshot') or {}
        if not snap.get('number') or not snap.get('seller'):
            return 400, {'error': 'Nothing to share.'}
        sid = secrets.token_urlsafe(9)
        rec = {'snapshot': {k: snap.get(k) for k in ('number', 'seller', 'buyer', 'amount', 'outstanding', 'interest', 'total_claim', 'due_on', 'accepted_on', 'days_late', 'rate', 'udyam', 'category')},
               'at': time.time(), 'answers': []}
        STORE.set('share:' + sid, json.dumps(rec, ensure_ascii=False))
        return 200, {'id': sid}
    m = re.fullmatch(r'/api/share/([\w-]{6,20})(/answer)?', p)
    if m:
        if not STORE:
            return 503, {'error': 'This link needs the database keys on the server.'}
        raw = STORE.get('share:' + m.group(1))
        if not raw:
            return 404, {'error': 'This link has expired or does not exist.'}
        rec = json.loads(raw)
        if m.group(2) and method == 'POST':
            kind = data.get('kind')
            if kind not in ('promise', 'dispute', 'paid', 'question'):
                return 400, {'error': 'Choose an answer.'}
            if len(rec['answers']) >= 20:
                return 429, {'error': 'This link has had enough answers.'}
            ans = {'kind': kind, 'date': (data.get('date') or '')[:10], 'note': (data.get('note') or '')[:600], 'utr': (data.get('utr') or '')[:40],
                   'name': (data.get('name') or '')[:80], 'at': time.time()}
            rec['answers'].append(ans)
            STORE.set('share:' + m.group(1), json.dumps(rec, ensure_ascii=False))
            return 200, {'saved': True}
        return 200, rec
    if p == '/api/compute' and method == 'POST':
        return 200, compute(data.get('workspace') or {}, data.get('today'))
    if p == '/api/extract' and method == 'POST':
        return 200, extract(data.get('text', ''), data.get('ai', True))
    if p == '/api/draft' and method == 'POST':
        ws = data.get('workspace') or {}
        inv = next((i for i in ws.get('invoices', []) if i.get('id') == data.get('invoice')), None)
        if not inv:
            return 404, {'error': 'That invoice is not in this workspace.'}
        c = law.invoice(inv, date.today(), ws.get('bank_rate'))
        stage = data.get('stage') or law.stage_now(c) or 'reminder'
        if stage == 'odr':
            stage = 'notice'
        if stage not in words.T['en']:
            stage = 'reminder'
        f = words.facts(inv, c, ws.get('profile', {}), date.today().isoformat())
        out = words.draft(stage, data.get('lang', 'en'), f, data.get('tone', ''), data.get('ai', True))
        out['stage'] = stage
        return 200, out
    if p == '/api/reply' and method == 'POST':
        ws = data.get('workspace') or {}
        inv = next((i for i in ws.get('invoices', []) if i.get('id') == data.get('invoice')), {}) or {}
        c = law.invoice(inv, date.today(), ws.get('bank_rate')) if inv else {}
        return 200, read_reply(data.get('text', ''), c)
    if p == '/api/odr' and method == 'POST':
        out = odr_pack(data.get('workspace') or {}, data.get('invoice'))
        return (200, out) if out else (404, {'error': 'That invoice is not in this workspace.'})
    if p == '/api/buyer-check' and method == 'POST':
        return 200, buyer_check(data.get('csv', ''))
    if p == '/api/treds' and method == 'POST':
        return 200, law.treds(float(data.get('amount') or 0), int(data.get('days') or 30), float(data.get('rate') or 10.5), float(data.get('fee') or 0.1))
    if p == '/api/ask' and method == 'POST':
        return 200, munshi(data.get('question', ''), data.get('workspace') or demo.workspace(), data.get('lang', 'en'))
    if p in ('/api/auth/signup', '/api/auth/login') and method == 'POST':
        email = (data.get('email') or '').strip().lower()
        pw = data.get('password') or ''
        if not re.fullmatch(r'[^@\s]+@[^@\s]+\.[^@\s]+', email) or len(pw) < 8:
            return 400, {'error': 'Use a real email and a password of at least 8 characters.'}
        if not STORE:
            return 503, {'error': 'Accounts need the database keys. Use the demo, or the app will keep your work in this browser only.', 'local': True}
        k = 'user:' + hashlib.sha256(email.encode()).hexdigest()
        if p.endswith('signup'):
            if not STORE.add(k, json.dumps({'email': email, 'pw': pw_hash(pw), 'name': (data.get('name') or '')[:80], 'at': time.time()})):
                return 409, {'error': 'An account with this email already exists. Sign in instead.'}
            return 200, {'token': sign(email), 'email': email, 'new': True}
        raw = STORE.get(k)
        if not raw or not pw_ok(pw, json.loads(raw)['pw']):
            return 401, {'error': 'That email and password do not match.'}
        return 200, {'token': sign(email), 'email': email, 'new': False}
    if p == '/api/workspace':
        email = who(auth)
        if not email:
            return 401, {'error': 'Please sign in again.'}
        if not STORE:
            return 503, {'error': 'No database keys set.'}
        k = 'ws:' + hashlib.sha256(email.encode()).hexdigest()
        if method == 'GET':
            raw = STORE.get(k)
            return 200, {'workspace': json.loads(raw) if raw else None}
        if method in ('PUT', 'POST'):
            ws = data.get('workspace')
            if not isinstance(ws, dict):
                return 400, {'error': 'Nothing to save.'}
            raw = json.dumps(ws, ensure_ascii=False)
            if len(raw) > 900_000:
                return 413, {'error': 'This workspace is too big to save in one go.'}
            STORE.set(k, raw)
            return 200, {'saved': True, 'at': time.time()}
    return 404, {'error': 'No such route.'}
