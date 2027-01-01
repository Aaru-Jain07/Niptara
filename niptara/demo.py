"""A sample workspace for the one-click demo. The business and buyers are made up and labelled as a sample; the law,
rates and sums are real. Dates move with today, so the demo always shows live overdue invoices."""
from datetime import date, timedelta


def workspace(today=None, role='supplier'):
    if role == 'buyer':
        return buyer(today)
    if role == 'ca':
        return ca(today)
    t = today or date.today()
    D = lambda n: (t - timedelta(days=n)).isoformat()
    inv = [
        # buyer, number, amount, invoice/delivered days ago, agreed days, payments [(days ago, amount)], objection days after delivery
        ('Orion Autoparts Ltd', 'SPW/25-26/118', 480000, 150, 60, [], None),
        ('Orion Autoparts Ltd', 'SPW/25-26/131', 265000, 52, 45, [], None),
        ('Orion Autoparts Ltd', 'SPW/25-26/092', 310000, 170, 45, [(95, 310000)], None),
        ('Orion Autoparts Ltd', 'SPW/25-26/077', 190000, 220, 45, [(150, 190000)], None),
        ('Kaveri Textiles', 'SPW/25-26/124', 142500, 70, None, [(40, 60000)], None),
        ('Kaveri Textiles', 'SPW/25-26/101', 98000, 140, None, [(118, 98000)], None),
        ('MetroBuild Infra Pvt Ltd', 'SPW/25-26/127', 735000, 64, 30, [], 24),
        ('MetroBuild Infra Pvt Ltd', 'SPW/25-26/088', 420000, 190, 30, [(150, 420000)], None),
        ('Sahyadri Foods', 'SPW/25-26/133', 86400, 20, 30, [], None),
        ('Sahyadri Foods', 'SPW/25-26/109', 64000, 110, 30, [(82, 64000)], None),
        ('Nexa Power Systems Ltd', 'SPW/25-26/135', 1250000, 12, 45, [], None),
        ('Nexa Power Systems Ltd', 'SPW/25-26/097', 980000, 150, 45, [(108, 980000)], None),
    ]
    rows = []
    for i, (party, no, amt, ago, agreed, pays, obj) in enumerate(inv):
        r = {'id': 'inv%d' % (i + 1), 'party': party, 'number': no, 'amount': amt, 'invoice_date': D(ago), 'delivered_on': D(ago),
             'agreed_days': agreed, 'payments': [{'on': D(a), 'amount': p} for a, p in pays], 'source': 'sample'}
        if obj:
            r['objection_on'] = D(ago - obj)
            r['objection_note'] = 'Buyer wrote that 40 brackets were out of tolerance.'
        rows.append(r)
    buyers = {'Orion Autoparts Ltd': {'turnover_cr': 1800, 'on_treds': True, 'city': 'Pune'},
              'Kaveri Textiles': {'turnover_cr': 60, 'on_treds': False, 'city': 'Surat'},
              'MetroBuild Infra Pvt Ltd': {'turnover_cr': 420, 'on_treds': True, 'city': 'Thane'},
              'Sahyadri Foods': {'turnover_cr': 35, 'on_treds': False, 'city': 'Nashik'},
              'Nexa Power Systems Ltd': {'turnover_cr': 2600, 'on_treds': True, 'city': 'Mumbai'}}
    return {'sample': True,
            'profile': {'name': 'Shreeji Precision Works (sample)', 'udyam': 'UDYAM-MH-33-0012345', 'category': 'micro', 'activity': 'manufacturing',
                        'investment_cr': 1.8, 'turnover_cr': 7.5, 'registered_on': (t - timedelta(days=900)).isoformat(), 'city': 'Bhiwandi',
                        'lang': 'en', 'role': 'supplier', 'note': 'Sample business for the demo. Not a real company.'},
            'invoices': rows, 'buyers': buyers, 'events': [], 'flags': {}, 'shares': []}


def ledger_csv(today=None):
    """A sample purchase ledger for the buyer-side check. Dates move with today."""
    t = today or date.today()
    D = lambda n: (t - timedelta(days=n)).isoformat()
    lines = ['supplier,category,activity,invoice,invoice_date,amount,agreed_days,paid_on,paid_amount',
             'Shreeji Precision Works,micro,manufacturing,SPW/25-26/118,%s,480000,60,,' % D(150),
             'Shreeji Precision Works,micro,manufacturing,SPW/25-26/131,%s,265000,45,,' % D(52),
             'Vaibhav Castings,small,manufacturing,VC-771,%s,920000,45,%s,920000' % (D(160), D(100)),
             'Ganesh Packaging,micro,manufacturing,GP-90,%s,156000,,%s,156000' % (D(40), D(30)),
             'Rudra Steel Traders,small,trading,RST-12,%s,640000,30,,' % D(70),
             'Aarav Tooling,micro,services,AT-55,%s,88000,30,,' % D(10),
             'Sai Electricals,small,manufacturing,SE-310,%s,1240000,45,,' % D(38),
             'Kiran Plastics,medium,manufacturing,KP-19,%s,410000,45,,' % D(90)]
    return '\n'.join(lines)


def buyer(today=None):
    return {'sample': True, 'profile': {'name': 'Orion Autoparts Ltd (sample)', 'role': 'buyer', 'category': 'large', 'turnover_cr': 1800,
            'note': 'Sample buyer for the demo. Not a real company.'}, 'ledger': ledger_csv(today), 'invoices': [], 'buyers': {}, 'events': [], 'flags': {}}


def ca(today=None):
    a = workspace(today)
    b = workspace(today)
    b['profile'] = dict(b['profile'], name='Vighnaharta Packaging (sample)', udyam='UDYAM-MH-18-0067890', category='small', investment_cr=6, turnover_cr=42, city='Vasai')
    b['invoices'] = [dict(i, party=i['party'].replace('Orion Autoparts Ltd', 'Sahyadri Foods'), amount=round(i['amount'] * 0.6)) for i in b['invoices'][4:10]]
    return {'sample': True, 'profile': {'name': 'Joshi & Associates, CAs (sample)', 'role': 'ca', 'note': 'Sample CA firm for the demo.'},
            'clients': [{'id': 'c1', 'name': a['profile']['name'], 'type': 'supplier', 'workspace': a},
                        {'id': 'c2', 'name': b['profile']['name'], 'type': 'supplier', 'workspace': b},
                        {'id': 'c3', 'name': 'Orion Autoparts Ltd (sample)', 'type': 'buyer', 'workspace': buyer(today)}],
            'invoices': [], 'buyers': {}, 'events': [], 'flags': {}}
