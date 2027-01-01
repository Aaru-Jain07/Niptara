"""The law, as fixed rules. Every rupee and date in Niptara comes from here, never from the AI.

MSMED Act, 2006:
  s.2(b)  day of acceptance: actual acceptance, or the day of delivery when the buyer raises no written objection within 15 days
  s.15    pay by the agreed date (never more than 45 days from acceptance); with no agreement, within 15 days
  s.16    compound interest with monthly rests, at three times the Bank Rate notified by the RBI, from the day after the due date
  s.17    the amount due is the principal plus that interest
  s.18    either side may refer the dispute to the Facilitation Council (now filed on the MSME ODR portal)
  s.22    buyers must show unpaid dues to micro and small suppliers in their annual accounts
  s.23    the s.16 interest is not a deductible expense for the buyer
Income-tax Act s.43B(h): a buyer deducts a payment to a micro or small supplier only in the year it is paid, unless it
was paid within the s.15 time.
"""
from datetime import date, timedelta
import calendar

BANK_RATE = 6.25                  # per cent. RBI Bank Rate after the MPC meeting of 2-4 Dec 2026 (minutes of 18 Dec 2026)
BANK_RATE_SOURCE = 'RBI monetary policy, 4 Dec 2026: repo 6.00%, MSF and Bank Rate 6.25%'
MAX_AGREED = 45
NO_AGREEMENT = 15
OBJECTION_WINDOW = 15

# Classification from 1 April 2025 (crore rupees): investment, turnover
LIMITS = (('micro', 2.5, 10), ('small', 25, 100), ('medium', 125, 500))


def d(x):
    if isinstance(x, date):
        return x
    if not x:
        return None
    return date.fromisoformat(str(x)[:10])


def classify(investment_cr, turnover_cr):
    """-> micro, small, medium or large. A firm is in the first class whose both limits it stays within."""
    inv, tur = float(investment_cr or 0), float(turnover_cr or 0)
    for name, a, b in LIMITS:
        if inv <= a and tur <= b:
            return name
    return 'large'


def covered(category, activity='manufacturing'):
    """Sections 15-16 protect micro and small suppliers. Traders' Udyam is for priority lending only, so the buyer-side
    tax rule (43B(h)) leaves them out."""
    return category in ('micro', 'small')


def add_months(day, n):
    m = day.month - 1 + n
    y, m = day.year + m // 12, m % 12 + 1
    return date(y, m, min(day.day, calendar.monthrange(y, m)[1]))


def acceptance(inv):
    """Day of acceptance under s.2(b)."""
    if inv.get('accepted_on'):
        return d(inv['accepted_on']), 'accepted in writing'
    deliv = d(inv.get('delivered_on') or inv.get('invoice_date'))
    obj = d(inv.get('objection_on'))
    if obj and obj <= deliv + timedelta(days=OBJECTION_WINDOW):
        fixed = d(inv.get('objection_resolved_on'))
        if fixed:
            return fixed, 'objection raised in time, then removed'
        return None, 'objection raised in time and still open'
    if obj:
        return deliv, 'objection came after 15 days, so it does not stop the clock'
    return deliv, 'no written objection within 15 days, so accepted on delivery'


def due_date(inv):
    acc, why = acceptance(inv)
    if acc is None:
        return None, None, why, None
    agreed = inv.get('agreed_days')
    if agreed not in (None, ''):
        agreed = int(agreed)
        days = min(agreed, MAX_AGREED)
        note = 'agreed %d days' % agreed + (' but the law caps credit at 45 days' if agreed > MAX_AGREED else '')
    else:
        days, note = NO_AGREEMENT, 'no written agreement, so 15 days'
    return acc, acc + timedelta(days=days), why, note


def factor(start, end, rate):
    """Growth of one rupee from start to end at rate% a year, compounded at monthly rests. Whole months compound; the
    broken part of a month adds simple interest for its days."""
    if end <= start:
        return 1.0, 0, 0
    r = rate / 100.0
    months, cur = 0, start
    while add_months(start, months + 1) <= end:
        months += 1
    cur = add_months(start, months)
    rest = (end - cur).days
    return (1 + r / 12) ** months * (1 + r * rest / 365), months, rest


def money(x):
    return round(float(x) + 1e-9, 2)


def invoice(inv, today=None, bank_rate=None):
    """Everything the law says about one invoice on a given day."""
    today = d(today) or date.today()
    rate = 3 * float(bank_rate or BANK_RATE)
    amt = float(inv.get('amount') or 0)
    pays = sorted(({'on': d(p['on']), 'amount': float(p['amount'])} for p in inv.get('payments', []) if p.get('amount')), key=lambda p: p['on'])
    acc, due, why, note = due_date(inv)
    paid = sum(p['amount'] for p in pays)
    out = {'id': inv.get('id'), 'amount': money(amt), 'paid': money(paid), 'outstanding': money(max(amt - paid, 0)),
           'accepted_on': acc and acc.isoformat(), 'acceptance_note': why, 'due_on': due and due.isoformat(),
           'terms_note': note, 'rate': rate, 'interest': 0.0, 'interest_paid_late': 0.0, 'days_late': 0,
           'status': 'disputed' if due is None else 'open', 'steps': []}
    if due is None:
        return out
    start = due + timedelta(days=1)          # interest runs from the day after the due date
    interest, left = 0.0, amt
    for p in pays:                            # each payment clears principal; the rupees it cleared earned interest until it came
        part = min(p['amount'], left)
        left -= part
        if p['on'] >= start:
            f, _, _ = factor(start, p['on'], rate)
            interest += part * (f - 1)
    late_paid = interest
    if left > 0.005 and today >= start:
        f, m, rest = factor(start, today, rate)
        interest += left * (f - 1)
        out['months'], out['rest_days'] = m, rest
    last = pays[-1]['on'] if pays else None
    if left <= 0.005:
        out['status'] = 'paid late' if last and last >= start else 'paid on time'
        out['days_late'] = max((last - due).days, 0) if last else 0
    else:
        out['days_late'] = max((today - due).days, 0)
        out['status'] = 'overdue' if today > due else 'due'
        out['days_to_due'] = (due - today).days
    out['interest'] = money(interest)
    out['interest_paid_late'] = money(late_paid)
    out['total_claim'] = money(left + interest)
    out['interest_start'] = start.isoformat()
    if left > 0.005:
        yrs = (today - due).days / 365.25
        if yrs >= 3:
            out['limitation'] = 'More than 3 years past the due date: a Council claim may be time-barred (Sonali Power, 2025).'
        elif yrs >= 2.5:
            out['limitation'] = 'Nearly 3 years past the due date. File soon: claims can become time-barred after 3 years.'
    out['steps'] = ladder(out)
    return out


STAGES = [  # (from days late, key, label)
    (-3, 'nudge', 'Friendly note before the due date'),
    (1, 'reminder', 'Polite reminder'),
    (8, 'firm', 'Firm reminder that mentions interest'),
    (31, 'interest', 'Interest demand under Section 16'),
    (61, 'notice', 'Legal notice'),
    (76, 'odr', 'File on the MSME ODR portal'),
]


def ladder(row):
    if row['status'] in ('paid on time', 'paid late', 'disputed'):
        return []
    late = row['days_late'] if row['status'] == 'overdue' else -row.get('days_to_due', 99)
    steps = []
    for frm, k, label in STAGES:
        steps.append({'key': k, 'label': label, 'from': frm, 'state': 'now' if late >= frm else 'later'})
    now = [s for s in steps if s['state'] == 'now']
    for s in now[:-1]:
        s['state'] = 'passed'
    return steps


def stage_now(row):
    s = [x for x in row.get('steps', []) if x['state'] == 'now']
    return s[0]['key'] if s else None


def fy_of(day):
    return day.year if day.month >= 4 else day.year - 1          # FY 2025-26 -> 2025


def tax_43bh(rows, fy_start_year, today=None):
    """Buyer side. Which purchases from micro and small suppliers lose their deduction for this financial year?"""
    fy_end = date(fy_start_year + 1, 3, 31)
    out, total = [], 0.0
    for r in rows:
        inv = r['inv']
        if not covered(inv.get('supplier_category', 'micro')) or inv.get('supplier_activity') == 'trading':
            continue
        booked = d(inv.get('invoice_date'))
        if not booked or fy_of(booked) != fy_start_year:
            continue
        calc = r['calc']
        due = d(calc.get('due_on'))
        pays = sorted(d(p['on']) for p in inv.get('payments', []))
        last = pays[-1] if pays and calc['outstanding'] <= 0.005 else None
        in_time = last is not None and due is not None and last <= due
        paid_in_year = last is not None and last <= fy_end
        if in_time or paid_in_year:
            continue
        if last is None and today is not None and due is not None and d(today) <= due:
            continue                          # still unpaid but not yet late: it can still be paid in time
        unpaid_at_end = float(inv.get('amount') or 0) - sum(float(p['amount']) for p in inv.get('payments', []) if d(p['on']) <= fy_end)
        amt = max(unpaid_at_end, 0)
        if amt > 0:
            total += amt
            out.append({'id': inv.get('id'), 'supplier': inv.get('party'), 'amount': money(amt), 'due_on': calc.get('due_on'),
                        'reason': 'not paid by %s and not paid before 31 Mar %d' % (calc.get('due_on'), fy_start_year + 1)})
    return {'fy': '%d-%02d' % (fy_start_year, (fy_start_year + 1) % 100), 'disallowed': money(total), 'rows': out}


def msme1(rows, today=None):
    """Companies file MSME-1 every half year, listing dues to micro and small suppliers unpaid after 45 days."""
    today = d(today) or date.today()
    out = []
    for r in rows:
        c = r['calc']
        acc = d(c.get('accepted_on'))
        if c['outstanding'] > 0 and acc and (today - acc).days > 45:
            out.append({'id': r['inv'].get('id'), 'supplier': r['inv'].get('party'), 'outstanding': c['outstanding'],
                        'days': (today - acc).days, 'interest': c['interest']})
    half = 'Apr-Sep (file by 31 Oct)' if 4 <= today.month <= 9 else 'Oct-Mar (file by 30 Apr)'
    return {'period': half, 'rows': out}


def treds(amount, days_left, discount_rate=10.5, fee_pct=0.1):
    """Sell the invoice on TReDS today: the financier pays now, minus discount for the days left and a small fee."""
    days_left = max(int(days_left), 1)
    disc = amount * discount_rate / 100 * days_left / 365
    fee = amount * fee_pct / 100
    return {'cash_today': money(amount - disc - fee), 'discount': money(disc), 'fee': money(fee), 'days': days_left,
            'rate': discount_rate}
