"""Buyer risk from the buyer's own payment history with you. Fixed weights, so the same history always gives the same score."""
from statistics import mean


def score(rows):
    """rows: law.invoice() results for one buyer. -> score 0-100 (higher is safer), grade, reasons, suggested terms."""
    done = [r for r in rows if r['status'] in ('paid on time', 'paid late')]
    open_late = [r for r in rows if r['status'] == 'overdue']
    disputed = [r for r in rows if r['status'] == 'disputed']
    reasons, s = [], 100.0
    if done:
        late_share = sum(r['status'] == 'paid late' for r in done) / len(done)
        avg_late = mean(r['days_late'] for r in done)
        s -= late_share * 30 + min(avg_late, 90) / 90 * 25
        reasons.append('paid %d of %d past invoices late' % (sum(r['status'] == 'paid late' for r in done), len(done)))
        if avg_late:
            reasons.append('about %d days late on average' % round(avg_late))
    else:
        s -= 10
        reasons.append('no paid invoices yet, so little history')
    if open_late:
        worst = max(r['days_late'] for r in open_late)
        owed = sum(r['outstanding'] for r in open_late)
        s -= min(len(open_late) * 6, 18) + min(worst, 120) / 120 * 20
        reasons.append('%d open invoice%s overdue, the oldest by %d days' % (len(open_late), '' if len(open_late) == 1 else 's', worst))
    else:
        owed = 0
    if disputed:
        s -= 8 * len(disputed)
        reasons.append('%d invoice%s under dispute' % (len(disputed), '' if len(disputed) == 1 else 's'))
    s = max(0, min(100, round(s)))
    grade = 'A' if s >= 80 else 'B' if s >= 60 else 'C' if s >= 40 else 'D'
    terms = {'A': ('standard credit up to 45 days', 0), 'B': ('keep credit within 30 days', 10),
             'C': ('ask for 25% advance and 15-day credit', 25), 'D': ('ask for 50% advance or cash on delivery', 50)}[grade]
    return {'score': s, 'grade': grade, 'reasons': reasons, 'advice': terms[0], 'advance_pct': terms[1], 'overdue': round(owed, 2)}
