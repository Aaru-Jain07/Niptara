"""Real, published delayed-payment cases. Facts are as reported by the linked source; Niptara's engine re-works the
interest where the source gives enough numbers. Nothing here is made up."""
from . import law

CASES = [
    {'id': 'aibak', 'name': 'UT of J&K v. Aibak Electric Industries', 'court': 'High Court of J&K and Ladakh', 'year': 2026,
     'facts': 'A micro supplier in Srinagar approached the Facilitation Council on 16 Jun 2020 for ₹7,65,952. The Council awarded compound interest at 12.75% a year from 31 Jan 2018 (award of 20 Apr 2021). The High Court set the award aside as defective but ordered the government to pay the admitted dues with statutory compound interest within two months.',
     'lesson': 'Even when an award falls on a technicality, the buyer still owes the principal and Section 16 interest.',
     'source': 'https://taxguru.in/corporate-law/invalid-msme-arbitration-award-cannot-defeat-statutory-payment-liability-high-court.html',
     'source_name': 'TaxGuru, Nov 2026',
     'calc': {'principal': 765952, 'rate': 12.75, 'from': '2018-01-31', 'to': '2021-04-20', 'note': '12.75% is three times the Bank Rate of 4.25% then in force.'}},
    {'id': 'mi2c', 'name': 'IHBAS v. MI2C Security and Facilities Pvt Ltd', 'court': 'Delhi High Court', 'year': 2026,
     'facts': 'A security services firm was owed ₹1,37,05,429 by a Delhi government institute for extra guards deployed from 2017. The arbitrator awarded interest at 18% a year with monthly rests under the MSMED Act (award of 26 Feb 2024). On 6 Apr 2026 the High Court dismissed the institute\'s challenge and ordered it to deposit the full sum.',
     'lesson': 'Monthly-rest interest under the MSMED Act is upheld by courts, and a buyer\'s challenge can end with a full deposit order.',
     'source': 'https://delhihighcourt.nic.in/app/showFileJudgment/68006042026OMPCOMM2862024_160930.pdf', 'source_name': 'Delhi High Court judgment, 6 Apr 2026'},
    {'id': 'srk', 'name': 'SRK Metals and Plastics v. State of Assam', 'court': 'Gauhati High Court', 'year': 2026,
     'facts': 'A UPVC pipe maker supplied rainwater harvesting systems to the PWD. The principal was paid during the case, and the state said nothing more was owed. The court held that statutory interest cannot be refused just because the principal was later paid, and gave the state two months to work it out.',
     'lesson': 'Late payment still owes interest after the principal arrives. Niptara keeps counting interest on money that came late.',
     'source': 'https://www.livelawbiz.com/msme/msme-suppliers-interest-claim-cannot-be-denied-merely-because-principal-dues-are-paid-gauhati-high-court-545791', 'source_name': 'LiveLaw, Aug 2026'},
    {'id': 'tancem', 'name': 'Tamil Nadu Cements Corporation v. MSEFC (Unicon Engineers)', 'court': 'Supreme Court (referred to a Constitution bench)', 'year': 2025,
     'facts': 'A Council award of ₹39,66,144 plus interest had grown to an execution claim of ₹5,88,88,591. TANCEM was told to deposit ₹3 crore while the Supreme Court decides how far buyers can challenge Council awards.',
     'lesson': 'Section 16 interest compounds every month, so an unpaid award can grow many times over.',
     'source': 'https://www.scobserver.in/cases/validity-of-judicial-challenges-to-msefc-awards-tamil-nadu-cements-corporation-limited-v-micro-and-small-enterprises-facilitation-council/', 'source_name': 'Supreme Court Observer'},
    {'id': 'silpi', 'name': 'Silpi Industries v. Kerala SRTC', 'court': 'Supreme Court', 'year': 2021,
     'facts': 'The supplier registered as an MSME only after the contract. The court held that the Act\'s protection needs registration before the supply.',
     'lesson': 'Register on Udyam before you supply. Niptara checks the registration date against every invoice.',
     'source': 'https://aranlaw.in/msme-blog/most-important-msme-samadhan-cases-ruled-by-indian-courts/', 'source_name': '(2021) 10 SCC 555, summary'},
    {'id': 'mahakali', 'name': 'Gujarat State Civil Supplies Corp. v. Mahakali Foods', 'court': 'Supreme Court', 'year': 2022,
     'facts': 'The buyer\'s contract had its own arbitration clause. The court held that the MSMED Act overrides it, so the supplier can still go to the Facilitation Council.',
     'lesson': 'A buyer\'s contract cannot take away your right to the Council.',
     'source': 'https://aranlaw.in/msme-blog/most-important-msme-samadhan-cases-ruled-by-indian-courts/', 'source_name': '(2023) 6 SCC 401, summary'},
    {'id': 'sonali', 'name': 'Sonali Power Equipments v. MSEB', 'court': 'Supreme Court', 'year': 2025,
     'facts': 'The court confirmed that the Limitation Act applies to Council references, so claims filed more than three years after payment fell due can be time-barred.',
     'lesson': 'Don\'t wait. Niptara warns you when an invoice is nearing three years past its due date.',
     'source': 'https://aranlaw.in/msme-blog/most-important-msme-samadhan-cases-ruled-by-indian-courts/', 'source_name': 'Supreme Court, 2025, summary'},
]

STATS = [
    {'value': '₹8.1 lakh crore', 'label': 'locked in delayed payments to small firms', 'source': 'https://www.businesstoday.in/industry/story/rs-81-lakh-crore-stuck-in-dues-msme-growth-hinges-on-dispute-reform-warns-white-paper-518307-2026-02-27', 'source_name': 'White paper via Business Today, Feb 2026'},
    {'value': '2,56,892', 'label': 'delayed-payment cases filed on MSME Samadhaan, worth ₹55,244 crore', 'source': 'https://www.tribuneindia.com/news/business/msme-bill-could-be-an-ibc-moment-for-delayed-payments-if-implemented-well-crisil-intelligence/', 'source_name': 'Samadhaan data to 14 Aug 2026'},
    {'value': '₹20,979 crore', 'label': 'still pending in those cases; 40,580 cases open for over a year', 'source': 'https://www.tribuneindia.com/news/business/msme-bill-could-be-an-ibc-moment-for-delayed-payments-if-implemented-well-crisil-intelligence/', 'source_name': 'Same data'},
    {'value': '18.75%', 'label': 'legal interest a year, compounded monthly (3 × Bank Rate 6.25%)', 'source': 'https://www.rbi.org.in/scripts/FS_PressRelease.aspx?prid=64220', 'source_name': 'RBI policy, Dec 2026'},
]


def worked():
    out = []
    for c in CASES:
        c2 = dict(c)
        k = c.get('calc')
        if k:
            f, months, rest = law.factor(law.d(k['from']), law.d(k['to']), k['rate'])
            c2['calc'] = dict(k, interest=round(k['principal'] * (f - 1), 2), total=round(k['principal'] * f, 2), months=months, rest_days=rest)
        out.append(c2)
    return out
