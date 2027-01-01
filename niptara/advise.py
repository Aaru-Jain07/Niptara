"""Advice tools: a chase plan per buyer, a settlement offer, a pay-with-this-cash plan for buyers and a CA's client note.
Every rupee and date comes from the rules below; the AI only rewrites the wording, and a rewrite that changes a number is
thrown away."""
import json
import re
from datetime import date, timedelta

from . import law, talk, words

TAX_RATE = 25.168          # per cent: 22% + 10% surcharge + 4% cess, the usual new-regime company rate (s.115BAA)
STEP_WORD = {'nudge': 'friendly note', 'reminder': 'polite reminder', 'firm': 'firm reminder that mentions interest',
             'interest': 'interest demand under Section 16', 'notice': 'legal notice', 'odr': 'case on the MSME ODR portal'}


def _nums(text):
    return set(re.findall(r'₹[\d,]+(?:\.\d+)?|\d+(?:\.\d+)?%|\d{1,2} \w{3} \d{4}', text))


def _rewrite(system, text, lang, tone=''):
    """AI rewrite of a fixed text; kept only if every ₹ amount, % and date survives."""
    if not talk.ai_on():
        return text, 'rules'
    sys_ = system + (' Write in %s%s. Keep every amount, percentage, date and invoice number exactly as written. '
                     'Return {"text": "..."}.') % (words.LANGS.get(lang, 'English'), (', tone: ' + tone) if tone else '')
    try:
        got = talk.ask(sys_, text, wait=18, good=lambda d: isinstance(d.get('text'), str) and len(d['text']) > 30)
    except Exception:
        got = None
    if got and isinstance(got.get('text'), str):
        t = got['text'].strip()
        if all(n in t for n in _nums(text)):
            return t, 'ai'
    return text, 'rules'


def plan(ws, res, lang='en', today=None):
    """Chase plan: for each buyer with money open, the next steps over 21 days with dates, in order of what is at stake."""
    t = today or date.today()
    out = []
    by = {}
    for c in res['invoices']:
        if c['outstanding'] > 0 and c['status'] != 'disputed':
            by.setdefault(c['party'], []).append(c)
    grades = {b['name']: b for b in res['buyers']}
    for name, rows in by.items():
        b = grades.get(name, {})
        steps = []
        for c in sorted(rows, key=lambda r: -r['days_late']):
            due = law.d(c['due_on']) if c.get('due_on') else None
            if not due:
                continue
            for s in law.STAGES:
                day = due + timedelta(days=s[0])
                state = 'now' if s[1] == c.get('stage') else ('next' if day > t else None)
                if state == 'now' or (state == 'next' and day <= t + timedelta(days=21)):
                    steps.append({'on': max(day, t).isoformat(), 'invoice': c['number'], 'step': s[1], 'what': STEP_WORD.get(s[1], s[2]),
                                  'amount': c['outstanding'], 'interest': c['interest'], 'now': state == 'now'})
        steps.sort(key=lambda s: (s['on'], not s['now']))
        stake = sum(r['outstanding'] + r['interest'] for r in rows)
        g = b.get('grade', 'B')
        channel = 'WhatsApp, then a call the same day' if g in ('A', 'B') else 'email with the invoice attached, copy to their accounts head'
        why = '%s owes %s with %s of interest. Grade %s: %s.' % (name, words.inr(sum(r['outstanding'] for r in rows)), words.inr(sum(r['interest'] for r in rows)), g, b.get('advice', 'usual terms'))
        late = sum(r['outstanding'] + r['interest'] for r in rows if r['days_late'] > 0)
        out.append({'late': round(late, 2), 'buyer': name, 'grade': g, 'stake': round(stake, 2), 'channel': channel, 'why': why, 'steps': steps[:6],
                    'terms': b.get('advice', ''), 'on_treds': b.get('on_treds', False)})
    out.sort(key=lambda x: (-x['late'], -x['stake']))
    by_ai = 'rules'
    if out and talk.ai_on():
        text = '\n'.join(x['why'] for x in out)
        new, by_ai = _rewrite('You are a collections advisor for an Indian small business. Rewrite each line as one short, plain sentence of advice, '
                              'one line per buyer, same order.', text, lang)
        if by_ai == 'ai':
            lines = [l.strip() for l in new.split('\n') if l.strip()]
            if len(lines) == len(out):
                for x, l in zip(out, lines):
                    x['why'] = l
            else:
                by_ai = 'rules'
    return {'buyers': out, 'by': by_ai, 'rate': res['rate']}


def settle(ws, inv_id, kind='instalments', n=3, waive_pct=0, lang='en', today=None):
    """A settlement offer worked out by the rules: waive part of the interest, or split into monthly instalments that
    keep Section 16 interest running on what is still unpaid."""
    t = today or date.today()
    inv = next((i for i in ws.get('invoices', []) if i.get('id') == inv_id), None)
    if not inv:
        return {'error': 'That invoice is not in this workspace.'}
    c = law.invoice(inv, t, ws.get('bank_rate'))
    rate = c['rate']
    full = c['outstanding'] + c['interest']
    prof = ws.get('profile') or {}
    if kind == 'waive':
        p = max(0.0, min(100.0, float(waive_pct or 0)))
        pay = round(c['outstanding'] + c['interest'] * (1 - p / 100), 2)
        sched = [{'on': (t + timedelta(days=7)).isoformat(), 'amount': pay}]
        given = round(full - pay, 2)
        text = ('We can close invoice %s if %s is paid by %s. This is the principal of %s plus %s of the %s interest owed under Section 16 '
                '(%s of the interest waived). If it is not paid by then, the full claim of %s stands.') % (
            c.get('number') or inv.get('number'), words.inr(pay), words.fdate(sched[0]['on']), words.inr(c['outstanding']),
            words.inr(c['interest'] * (1 - p / 100)), words.inr(c['interest']), '%g%%' % p, words.inr(full))
    else:
        n = max(2, min(12, int(n or 3)))
        r = rate / 100 / 12
        emi = full * r / (1 - (1 + r) ** -n) if r else full / n
        bal, sched = full, []
        for k in range(1, n + 1):
            intr = bal * r
            pay = emi if k < n else bal + intr
            bal = bal + intr - pay
            sched.append({'on': law.add_months(t, k).isoformat(), 'amount': round(pay, 2), 'interest': round(intr, 2)})
        pay = round(sum(s['amount'] for s in sched), 2)
        given = 0.0
        text = ('We can accept invoice %s in %d monthly instalments of %s, the first on %s. Interest under Section 16 keeps running at %s%% a year '
                'on the unpaid part, so the total is %s. If an instalment is missed, the full balance falls due at once.') % (
            c.get('number') or inv.get('number'), n, words.inr(sched[0]['amount']), words.fdate(sched[0]['on']), '%g' % rate, words.inr(pay))
    text = 'Dear %s,\n\n%s\n\nRegards,\n%s' % (inv.get('party', 'Sir/Madam'), text, prof.get('name', ''))
    msg, by = _rewrite('You write a settlement offer from an Indian small business to its buyer. Polite, firm, short. Do not add new terms.', text, lang)
    return {'invoice': c.get('number') or inv.get('number'), 'buyer': inv.get('party'), 'kind': kind, 'full_claim': round(full, 2),
            'outstanding': c['outstanding'], 'interest': c['interest'], 'rate': rate, 'schedule': sched, 'total': pay,
            'given_up': given, 'message': msg, 'by': by}


def paycash(check, cash, today=None):
    """Buyer side: with this much cash today, which MSME bills to pay first. Cost of waiting a month = Section 16 interest
    for covered suppliers + the tax on a 43B(h) deduction that moves to next year if the bill is still unpaid on 31 March."""
    t = today or date.today()
    fy_end = date(t.year if t.month < 4 else t.year + 1, 3, 31)
    months_left = max(1, round((fy_end - t).days / 30.44))
    rows = []
    for s in check.get('suppliers', []):
        amt = s.get('outstanding') or 0
        if amt <= 0:
            continue
        covered = s.get('category') in ('micro', 'small') and s.get('activity') != 'trading'
        due = law.d(s['due_on']) if s.get('due_on') else t
        monthly = amt * (3 * law.BANK_RATE / 100 / 12) if covered and due <= t + timedelta(days=30) else 0.0
        tax = amt * TAX_RATE / 100 if covered and due <= fy_end else 0.0
        cost = monthly + tax / months_left
        rows.append({'supplier': s['supplier'], 'id': s.get('id'), 'amount': round(amt, 2), 'due_on': s.get('due_on'), 'covered': covered,
                     'late': s.get('status') == 'overdue', 'interest_month': round(monthly, 2), 'tax_at_risk': round(tax, 2),
                     'score': cost / amt if amt else 0})
    rows.sort(key=lambda r: (-r['score'], r['due_on'] or ''))
    left, pay, later = float(cash or 0), [], []
    for r in rows:
        if r['amount'] <= left + 0.005 and r['score'] > 0:
            pay.append(r)
            left -= r['amount']
        else:
            later.append(r)
    saved = sum(r['interest_month'] for r in pay)
    tax = sum(r['tax_at_risk'] for r in pay)
    note = ('Pay these %d bills now. That stops %s of interest a month and keeps %s of 43B(h) deductions in this financial year '
            '(tax effect about %s at %s%%).') % (len(pay), words.inr(saved), words.inr(sum(r['amount'] for r in pay if r['tax_at_risk'])), words.inr(tax), '%g' % TAX_RATE) if pay else \
        'This cash does not fully cover any bill that carries MSME interest or a 43B(h) risk. Pay the top bill in part, or add cash.'
    return {'cash': float(cash or 0), 'pay': pay, 'later': later, 'left': round(left, 2), 'interest_saved_month': round(saved, 2),
            'tax_protected': round(tax, 2), 'note': note, 'fy_end': fy_end.isoformat(), 'tax_rate': TAX_RATE}


def client_note(client, res=None, check=None, lang='en', firm=''):
    """A CA's short note to a client, from the numbers only."""
    name = (client.get('profile') or {}).get('name') or client.get('name', 'Client')
    if check is not None:
        y = check['this_year']
        text = ('Dear %s,\n\nWe checked your purchase ledger against the MSMED Act. %s of payments to micro and small suppliers are past the '
                'legal due date in FY %s. If they are still unpaid on 31 March, that amount is not allowed as a deduction this year under '
                'section 43B(h). Interest of %s is owed to those suppliers under Section 16, and it is not deductible (Section 23). '
                '%d bills fall due in the next 10 days. Please pay the late bills first, and we will prepare the MSME-1 list for %s.\n\nRegards,\n%s') % (
            name, words.inr(y['disallowed']), y['fy'], words.inr(check['interest_payable']), len(check['pay_soon']), check['msme1']['period'], firm or 'Your CA')
    else:
        T = res['totals']
        odr = [c for c in res['invoices'] if c.get('stage') == 'odr']
        text = ('Dear %s,\n\nYou have %s overdue across %d invoices, and buyers owe you %s of interest under Section 16 at %s%% a year. '
                '%s Reminders for the rest are ready in the app for you to send.\n\nRegards,\n%s') % (
            name, words.inr(T['overdue']), T['count_overdue'], words.inr(T['interest']), '%g' % res['rate'],
            ('%d invoice%s can now go to the MSME ODR portal; the case file is ready for your signature.' % (len(odr), '' if len(odr) == 1 else 's')) if odr else 'No invoice needs a case yet.',
            firm or 'Your CA')
    msg, by = _rewrite('You are a chartered accountant in India writing a short note to a client. Plain, warm, exact.', text, lang)
    return {'text': msg, 'by': by, 'client': name}
