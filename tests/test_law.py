import json
import unittest
from datetime import date

from niptara import app, demo, law, reader, risk, words

R = 6.25


class Law(unittest.TestCase):
    def test_cap_45_and_interest_three_months(self):
        c = law.invoice({'amount': 100000, 'delivered_on': '2026-01-01', 'agreed_days': 60}, '2026-05-16', R)
        self.assertEqual(c['due_on'], '2026-02-15')
        self.assertIn('caps credit at 45', c['terms_note'])
        self.assertEqual(c['interest_start'], '2026-02-16')
        self.assertAlmostEqual(c['interest'], 100000 * ((1 + 0.1875 / 12) ** 3 - 1), places=1)
        self.assertEqual(c['status'], 'overdue')
        self.assertEqual(c['rate'], 18.75)

    def test_no_agreement_15_days(self):
        c = law.invoice({'amount': 5000, 'delivered_on': '2026-03-01'}, '2026-03-10', R)
        self.assertEqual(c['due_on'], '2026-03-16')
        self.assertEqual(c['status'], 'due')
        self.assertEqual(c['interest'], 0)

    def test_objection(self):
        late = law.invoice({'amount': 1000, 'delivered_on': '2026-01-01', 'objection_on': '2026-01-25'}, '2026-03-01', R)
        self.assertEqual(late['accepted_on'], '2026-01-01')
        self.assertIn('after 15 days', late['acceptance_note'])
        open_ = law.invoice({'amount': 1000, 'delivered_on': '2026-01-01', 'objection_on': '2026-01-10'}, '2026-03-01', R)
        self.assertEqual(open_['status'], 'disputed')
        fixed = law.invoice({'amount': 1000, 'delivered_on': '2026-01-01', 'objection_on': '2026-01-10', 'objection_resolved_on': '2026-01-20'}, '2026-03-01', R)
        self.assertEqual(fixed['accepted_on'], '2026-01-20')

    def test_part_payment(self):
        c = law.invoice({'amount': 100000, 'delivered_on': '2026-01-01', 'agreed_days': 45,
                         'payments': [{'on': '2026-03-16', 'amount': 50000}]}, '2026-05-16', R)
        m = 0.1875 / 12
        self.assertAlmostEqual(c['interest'], 50000 * m + 50000 * ((1 + m) ** 3 - 1), places=1)
        self.assertEqual(c['outstanding'], 50000)

    def test_broken_month_simple(self):
        f, months, rest = law.factor(date(2026, 1, 31), date(2026, 3, 10), 18.75)
        self.assertEqual(months, 1)          # 31 Jan -> 28 Feb is one month
        self.assertEqual(rest, 10)

    def test_paid_on_time(self):
        c = law.invoice({'amount': 100, 'delivered_on': '2026-01-01', 'agreed_days': 30, 'payments': [{'on': '2026-01-20', 'amount': 100}]}, '2026-06-01', R)
        self.assertEqual(c['status'], 'paid on time')
        self.assertEqual(c['steps'], [])

    def test_classify(self):
        self.assertEqual(law.classify(2, 9), 'micro')
        self.assertEqual(law.classify(2, 40), 'small')
        self.assertEqual(law.classify(30, 90), 'medium')
        self.assertEqual(law.classify(200, 90), 'large')

    def test_43bh(self):
        def row(inv):
            return {'inv': inv, 'calc': law.invoice(inv, '2026-06-30', R)}
        rows = [row({'id': 'a', 'supplier_category': 'micro', 'invoice_date': '2026-02-20', 'delivered_on': '2026-02-20', 'agreed_days': 45, 'amount': 10, 'payments': [{'on': '2026-04-03', 'amount': 10}]}),
                row({'id': 'b', 'supplier_category': 'micro', 'invoice_date': '2026-02-20', 'delivered_on': '2026-02-20', 'agreed_days': 45, 'amount': 20, 'payments': [{'on': '2026-04-20', 'amount': 20}]}),
                row({'id': 'c', 'supplier_category': 'small', 'supplier_activity': 'trading', 'invoice_date': '2026-02-20', 'delivered_on': '2026-02-20', 'amount': 40, 'payments': []}),
                row({'id': 'd', 'supplier_category': 'micro', 'invoice_date': '2026-01-01', 'delivered_on': '2026-01-01', 'amount': 80, 'payments': [{'on': '2026-03-10', 'amount': 80}]}),
                row({'id': 'e', 'supplier_category': 'medium', 'invoice_date': '2026-02-20', 'delivered_on': '2026-02-20', 'amount': 160, 'payments': []})]
        t = law.tax_43bh(rows, 2025)
        self.assertEqual([r['id'] for r in t['rows']], ['b'])
        self.assertEqual(t['disallowed'], 20)

    def test_risk(self):
        good = [law.invoice({'amount': 100, 'delivered_on': '2026-01-01', 'agreed_days': 30, 'payments': [{'on': '2026-01-20', 'amount': 100}]}, '2026-06-01', R)]
        bad = [law.invoice({'amount': 100, 'delivered_on': '2026-01-01', 'agreed_days': 30}, '2026-06-01', R)]
        self.assertGreater(risk.score(good)['score'], risk.score(bad)['score'])

    def test_treds(self):
        t = law.treds(100000, 73, 10, 0.1)
        self.assertAlmostEqual(t['cash_today'], 100000 - 2000 - 100, places=2)


class Words(unittest.TestCase):
    def test_inr(self):
        self.assertEqual(words.inr(1234567), '₹12,34,567')
        self.assertEqual(words.inr(480000), '₹4,80,000')

    def test_templates_keep_numbers(self):
        ws = demo.workspace(date(2026, 6, 1))
        inv = ws['invoices'][0]
        c = law.invoice(inv, date(2026, 6, 1), R)
        f = words.facts(inv, c, ws['profile'], '2026-06-01')
        for lang in ('en', 'hi', 'mr'):
            for st in words.T['en']:
                t = words.template(st, lang, f)
                self.assertIn(f['amount'], t)
                self.assertNotIn('{', t)

    def test_draft_without_ai_other_language(self):
        ws = demo.workspace(date(2026, 6, 1))
        inv = ws['invoices'][0]
        c = law.invoice(inv, date(2026, 6, 1), R)
        out = words.draft('reminder', 'ta', words.facts(inv, c, ws['profile'], '2026-06-01'), use_ai=False)
        self.assertEqual(out['lang'], 'en')
        self.assertIn('note', out)


class Reader(unittest.TestCase):
    SAMPLE = '''TAX INVOICE  Invoice No: SPW/25-26/140  Invoice Date: 12/03/2026
    Bill To: Orion Autoparts Ltd GSTIN 27AAACO1234F1Z5
    Delivered on 14 Mar 2026. Payment terms: 60 days credit.
    Grand Total: Rs. 4,80,000.00   Udyam: UDYAM-MH-33-0012345'''

    def test_read(self):
        f = reader.read(self.SAMPLE)
        self.assertEqual(f['number']['value'], 'SPW/25-26/140')
        self.assertEqual(f['invoice_date']['value'], '2026-03-12')
        self.assertEqual(f['delivered_on']['value'], '2026-03-14')
        self.assertEqual(f['amount']['value'], 480000)
        self.assertEqual(f['agreed_days']['value'], 60)
        self.assertEqual(f['party']['value'], 'Orion Autoparts Ltd')
        self.assertEqual(f['udyam']['value'], 'UDYAM-MH-33-0012345')
        for v in f.values():
            self.assertTrue(reader.quoted(self.SAMPLE, v['quote']))

    def test_lakh_words(self):
        self.assertEqual(reader.amounts('बकाया 2.5 लाख')[0][0], 250000)

    def test_extract_note_45(self):
        out = app.extract(self.SAMPLE, use_ai=False)
        self.assertTrue(any('45 days' in n for n in out['notes']))


class App(unittest.TestCase):
    def test_demo_compute(self):
        code, out = app.route('GET', '/api/demo', b'')
        self.assertEqual(code, 200)
        r = out['result']
        self.assertGreater(r['totals']['interest'], 0)
        self.assertTrue(r['todo'])
        self.assertEqual(len(r['buyers']), 5)
        disputed = [c for c in r['invoices'] if c['status'] == 'disputed']
        self.assertEqual(disputed, [])      # MetroBuild's objection came 24 days after delivery: too late to stop the clock

    def test_odr_and_buyer_check(self):
        ws = demo.workspace()
        code, pack = app.route('POST', '/api/odr', json.dumps({'workspace': ws, 'invoice': 'inv1'}).encode())
        self.assertEqual(code, 200)
        self.assertTrue(pack['annexure'])
        self.assertAlmostEqual(pack['annexure'][-1]['closing'] - pack['calc']['outstanding'], pack['calc']['interest'], delta=1.0)
        code, bc = app.route('POST', '/api/buyer-check', json.dumps({'csv': demo.ledger_csv()}).encode())
        self.assertEqual(code, 200)
        self.assertEqual(bc['rows'], 8)
        self.assertEqual([r['id'] for r in bc['this_year']['rows']], ['SPW/25-26/118', 'SPW/25-26/131'])

    def test_reply_rules(self):
        r = app.read_reply('Sir 40 pcs rejected due to quality issue, will pay balance next week', {'acceptance_note': 'objection came after 15 days, so it does not stop the clock', 'days_late': 20})
        self.assertEqual(r['kind'], 'quality dispute')
        self.assertIn('15', r['next'])

    def test_auth_token(self):
        t = app.sign('a@b.in')
        self.assertEqual(app.who(t), 'a@b.in')
        self.assertIsNone(app.who(t[:-3] + 'AAA'))


class V2(unittest.TestCase):
    def test_cases_worked(self):
        from niptara import cases
        c = cases.worked()[0]['calc']
        self.assertEqual(c['months'], 38)
        self.assertAlmostEqual(c['interest'], 765952 * ((1 + 0.1275 / 12) ** 38 * (1 + 0.1275 * 20 / 365) - 1), places=1)
        self.assertTrue(all(x['source'].startswith('https://') for x in cases.CASES))

    def test_roles_and_forecast(self):
        for role in ('supplier', 'buyer', 'ca'):
            code, out = app.route('GET', '/api/demo?role=' + role, b'')
            self.assertEqual(code, 200)
            self.assertEqual(out['workspace']['profile']['role'], role)
        r = app.compute(demo.workspace())
        self.assertEqual(len(r['forecast']), 9)
        self.assertAlmostEqual(sum(w['amount'] for w in r['forecast']), sum(c['outstanding'] for c in r['invoices'] if c['outstanding'] > 0 and c['status'] != 'disputed'), places=0)

    def test_brief_rules(self):
        b = app.brief(demo.workspace())
        self.assertEqual(b['by'], 'rules')
        self.assertTrue(b['bullets'])

    def test_limitation(self):
        c = law.invoice({'amount': 100, 'delivered_on': '2022-01-01'}, '2026-06-01', R)
        self.assertIn('time-barred', c['limitation'])

    def test_share_without_store(self):
        old, app.STORE = app.STORE, None
        try:
            code, out = app.route('POST', '/api/share', json.dumps({'snapshot': {'number': 'x', 'seller': 'y'}}).encode())
            self.assertEqual(code, 503)
        finally:
            app.STORE = old

    def test_extract_file_needs_key(self):
        out = app.extract_file('aGVsbG8=', 'image/png')
        self.assertTrue(out.get('needs_key') or out.get('error'))


if __name__ == '__main__':
    unittest.main()


class V3(unittest.TestCase):
    def test_plan_orders_late_money_first(self):
        from niptara import advise
        ws = demo.workspace()
        p = advise.plan(ws, app.compute(ws))
        self.assertEqual(p['buyers'][0]['buyer'], 'Orion Autoparts Ltd')
        self.assertTrue(any(s['now'] for s in p['buyers'][0]['steps']))

    def test_settle_instalments_add_up(self):
        from niptara import advise
        ws = demo.workspace()
        r = advise.settle(ws, 'inv1', 'instalments', 3)
        self.assertEqual(len(r['schedule']), 3)
        self.assertGreater(r['total'], r['full_claim'])          # interest keeps running on the unpaid part
        w = advise.settle(ws, 'inv1', 'waive', waive_pct=50)
        self.assertAlmostEqual(w['given_up'], r['interest'] / 2, delta=1)

    def test_paycash_stays_within_cash(self):
        from niptara import advise
        chk = app.buyer_check(demo.ledger_csv())
        r = advise.paycash(chk, 800000)
        self.assertLessEqual(sum(x['amount'] for x in r['pay']), 800000)
        self.assertTrue(all(x['covered'] for x in r['pay']))

    def test_client_note_numbers(self):
        from niptara import advise
        ca = demo.workspace(role='ca')
        buyer = next(c for c in ca['clients'] if c['type'] == 'buyer')
        chk = app.buyer_check(buyer['workspace']['ledger'])
        n = advise.client_note(buyer, check=chk)
        self.assertIn(words.inr(chk['this_year']['disallowed']), n['text'])
