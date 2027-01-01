"""Reads an invoice, order or chat by rules first. The AI's reading (talk.py) is only kept where it quotes the source."""
import re
from datetime import date

MONTHS = {m: i + 1 for i, m in enumerate(['jan', 'feb', 'mar', 'apr', 'may', 'jun', 'jul', 'aug', 'sep', 'oct', 'nov', 'dec'])}
HI_NUM = {'हज़ार': 1e3, 'हजार': 1e3, 'लाख': 1e5, 'करोड़': 1e7, 'करोड': 1e7, 'thousand': 1e3, 'lakh': 1e5, 'lakhs': 1e5, 'lac': 1e5, 'crore': 1e7, 'crores': 1e7, 'k': 1e3}
GSTIN = re.compile(r'\b\d{2}[A-Z]{5}\d{4}[A-Z][1-9A-Z]Z[0-9A-Z]\b')
UDYAM = re.compile(r'\bUDYAM-[A-Z]{2}-\d{2}-\d{7}\b', re.I)
DEV = str.maketrans('०१२३४५६७८९', '0123456789')


def norm(t):
    return re.sub(r'\s+', ' ', (t or '').translate(DEV)).strip()


def to_date(s):
    s = s.strip().lower()
    m = re.match(r'(\d{1,2})[./-](\d{1,2})[./-](\d{2,4})$', s)
    if m:
        dd, mm, yy = int(m[1]), int(m[2]), int(m[3])
        yy += 2000 if yy < 100 else 0
        try:
            return date(yy, mm, dd)
        except ValueError:
            return None
    m = re.match(r'(\d{4})-(\d{2})-(\d{2})$', s)
    if m:
        try:
            return date(int(m[1]), int(m[2]), int(m[3]))
        except ValueError:
            return None
    m = re.match(r'(\d{1,2})(?:st|nd|rd|th)?\s+([a-z]{3})[a-z]*,?\s+(\d{4})$', s)
    if m and m[2] in MONTHS:
        try:
            return date(int(m[3]), MONTHS[m[2]], int(m[1]))
        except ValueError:
            return None
    return None


DATE_RX = r'(\d{1,2}[./-]\d{1,2}[./-]\d{2,4}|\d{4}-\d{2}-\d{2}|\d{1,2}(?:st|nd|rd|th)?\s+[A-Za-z]{3,9},?\s+\d{4})'
AMT_RX = re.compile(r'(?:₹|rs\.?|inr|rupees)\s*([\d,]+(?:\.\d{1,2})?)\s*(lakhs?|lac|crores?|thousand|हज़ार|हजार|लाख|करोड़?)?|([\d,]+(?:\.\d{1,2})?)\s*(lakhs?|lac|crores?|हज़ार|हजार|लाख|करोड़?)', re.I)


def amounts(t):
    found = []
    for m in AMT_RX.finditer(t):
        num, unit = (m[1], m[2]) if m[1] else (m[3], m[4])
        try:
            v = float(num.replace(',', ''))
        except ValueError:
            continue
        if unit:
            v *= HI_NUM.get(unit.lower(), HI_NUM.get(unit, 1))
        found.append((v, m[0]))
    return found


def labelled(t, labels):
    for lab in labels:
        m = re.search(lab + r'\s*[:#.\-]*\s*' + DATE_RX, t, re.I)
        if m:
            return to_date(m[1]), m[0]
    return None, None


def read(text):
    """-> fields, each with the exact words it came from."""
    t = norm(text)
    out = {}

    def put(k, v, q):
        if v not in (None, ''):
            out[k] = {'value': v, 'quote': q, 'by': 'rules'}

    m = re.search(r'(?:invoice|inv|bill|tax invoice)\s*(?:no|number|#)\.?\s*[:#\-]?\s*([A-Z0-9][A-Z0-9/\-]{1,24})', t, re.I)
    if m:
        put('number', m[1], m[0])
    dt, q = labelled(t, [r'invoice date', r'inv\.? date', r'bill date', r'dated', r'date'])
    put('invoice_date', dt and dt.isoformat(), q)
    dt, q = labelled(t, [r'delivered on', r'delivery date', r'date of delivery', r'received on', r'goods received', r'dispatch(?:ed)? on'])
    put('delivered_on', dt and dt.isoformat(), q)
    m = re.search(r'(?:total|grand total|amount payable|invoice value|net amount|balance due)\s*[:\-]?\s*((?:₹|rs\.?|inr)?\s*[\d,]+(?:\.\d{1,2})?)', t, re.I)
    if m:
        a = amounts(m[1] if re.search(r'₹|rs|inr', m[1], re.I) else '₹' + m[1])
        if a:
            put('amount', round(a[0][0], 2), m[0])
    if 'amount' not in out:
        a = amounts(t)
        if a:
            best = max(a, key=lambda x: x[0])
            put('amount', round(best[0], 2), best[1])
    m = re.search(r'(?:within|in|net|credit(?: period)?(?: of)?|payment terms?[:\s]*)\s*(\d{1,3})\s*days', t, re.I) or re.search(r'(\d{1,3})\s*days?\s*(?:credit|payment|from)', t, re.I)
    if m:
        put('agreed_days', int(m[1]), m[0])
    m = re.search(r'(?:bill to|billed to|buyer|to|customer|ग्राहक)\s*[:\-]\s*([A-Za-z][A-Za-z0-9&.,\' ]{2,60}?)(?=\s+(?:GSTIN|Address|Invoice|Date|Ph|Tel|\d)|,|$)', t, re.I)
    if m:
        put('party', m[1].strip(' ,.'), m[0])
    g = GSTIN.findall(t)
    if g:
        put('gstin', g[-1], g[-1])
    u = UDYAM.search(t)
    if u:
        put('udyam', u[0].upper(), u[0])
    return out


def quoted(source, quote):
    """True when the quote really appears in the source (spacing and digit scripts ignored)."""
    q = norm(quote).lower()
    return bool(q) and q in norm(source).lower()


def udyam_ok(num):
    return bool(UDYAM.fullmatch((num or '').strip()))


def csv_rows(text):
    import csv
    import io
    rows = list(csv.DictReader(io.StringIO(text.strip())))
    return [{(k or '').strip().lower(): (v or '').strip() for k, v in r.items()} for r in rows]
