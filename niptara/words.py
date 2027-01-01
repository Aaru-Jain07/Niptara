"""Messages to the buyer. Fixed templates carry the facts; the AI may only reword them, and every number must survive."""
import re
from . import talk

def inr(x):
    x = round(float(x))
    s = str(abs(x))
    if len(s) > 3:
        head, tail = s[:-3], s[-3:]
        head = re.sub(r'(\d)(?=(\d{2})+$)', r'\1,', head)
        s = head + ',' + tail
    return ('-' if x < 0 else '') + '₹' + s


def fdate(iso):
    if not iso:
        return ''
    y, m, d = iso.split('-')
    return '%d %s %s' % (int(d), ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'][int(m) - 1], y)


T = {
 'en': {
  'nudge': "Hello {buyer},\n\nA quick note that invoice {no} for {amount} falls due on {due}. Please let us know if you need anything from our side to release it on time.\n\nThank you,\n{seller}",
  'reminder': "Hello {buyer},\n\nInvoice {no} for {amount} was due on {due} and is now {late} days overdue. Could you please share the payment date?\n\nThank you,\n{seller}",
  'firm': "Dear {buyer},\n\nInvoice {no} for {amount} is {late} days past its due date of {due}. We are a {category} enterprise registered under Udyam ({udyam}). Under Section 16 of the MSMED Act, 2006, interest of {rate}% a year, compounded monthly, runs on late payments. It stands at {interest} today.\n\nPlease clear the invoice this week so no further interest builds up.\n\nRegards,\n{seller}",
  'interest': "Dear {buyer},\n\nSub: Payment with interest under Sections 16 and 17 of the MSMED Act, 2006 - invoice {no}\n\nInvoice {no} for {amount} was due on {due}. It is unpaid after {late} days. Under Section 16, compound interest with monthly rests at three times the RBI Bank Rate ({rate}% a year) is payable from {start}. As of {today} the amount due under Section 17 is {total}: principal {outstanding} and interest {interest}.\n\nWe request payment of {total} within 7 days.\n\nRegards,\n{seller}\nUdyam: {udyam}",
  'notice': "LEGAL NOTICE UNDER THE MSMED ACT, 2006\n\nTo: {buyer}\nFrom: {seller} (Udyam {udyam}, {category} enterprise)\nDate: {today}\n\n1. We supplied goods or services under invoice {no} for {amount}, accepted on {accepted}.\n2. Payment was due on {due} under Section 15. It remains unpaid after {late} days.\n3. Under Section 16, compound interest with monthly rests at {rate}% a year is payable from {start}. As of {today}, {interest} of interest has accrued, and the amount due under Section 17 is {total}.\n4. Please pay {total}, with interest continuing until payment, within 15 days of this notice. Otherwise we will refer the matter to the Micro and Small Enterprises Facilitation Council under Section 18 through the MSME ODR portal, without further notice.\n\n{seller}",
 },
 'hi': {
  'nudge': "नमस्ते {buyer},\n\nयाद दिलाना था कि इनवॉइस {no} ({amount}) की भुगतान तिथि {due} है। समय पर भुगतान के लिए हमारी ओर से कुछ चाहिए तो बताइए।\n\nधन्यवाद,\n{seller}",
  'reminder': "नमस्ते {buyer},\n\nइनवॉइस {no} ({amount}) का भुगतान {due} को होना था, और अब {late} दिन हो गए हैं। कृपया भुगतान की तारीख बताइए।\n\nधन्यवाद,\n{seller}",
  'firm': "आदरणीय {buyer},\n\nइनवॉइस {no} ({amount}) अपनी तिथि {due} से {late} दिन ऊपर हो चुका है। हम उद्यम ({udyam}) में पंजीकृत {category} उद्यम हैं। MSMED अधिनियम, 2006 की धारा 16 के तहत देर से भुगतान पर {rate}% सालाना, हर महीने चक्रवृद्धि ब्याज लगता है। आज यह {interest} है।\n\nकृपया इसी हफ्ते भुगतान कर दें ताकि ब्याज और न बढ़े।\n\nसादर,\n{seller}",
  'interest': "आदरणीय {buyer},\n\nविषय: MSMED अधिनियम, 2006 की धारा 16 और 17 के तहत ब्याज सहित भुगतान - इनवॉइस {no}\n\nइनवॉइस {no} ({amount}) की भुगतान तिथि {due} थी और {late} दिन बाद भी भुगतान नहीं हुआ है। धारा 16 के तहत {start} से RBI बैंक दर के तीन गुना ({rate}% सालाना) पर मासिक चक्रवृद्धि ब्याज देय है। {today} तक धारा 17 के तहत कुल देय राशि {total} है: मूलधन {outstanding} और ब्याज {interest}।\n\nकृपया 7 दिनों के भीतर {total} का भुगतान करें।\n\nसादर,\n{seller}\nउद्यम: {udyam}",
  'notice': "MSMED अधिनियम, 2006 के तहत कानूनी नोटिस\n\nप्रति: {buyer}\nप्रेषक: {seller} (उद्यम {udyam}, {category} उद्यम)\nदिनांक: {today}\n\n1. हमने इनवॉइस {no} ({amount}) के तहत माल या सेवाएँ दीं, जो {accepted} को स्वीकार हुईं।\n2. धारा 15 के तहत भुगतान {due} तक होना था, जो {late} दिन बाद भी बकाया है।\n3. धारा 16 के तहत {start} से {rate}% सालाना मासिक चक्रवृद्धि ब्याज देय है। {today} तक {interest} ब्याज बन चुका है, और धारा 17 के तहत कुल देय {total} है।\n4. इस नोटिस के 15 दिनों के भीतर {total} (भुगतान तक चालू ब्याज सहित) चुकाएँ। अन्यथा हम धारा 18 के तहत MSME ODR पोर्टल के माध्यम से सूक्ष्म एवं लघु उद्यम सुविधा परिषद को मामला भेजेंगे।\n\n{seller}",
 },
 'mr': {
  'nudge': "नमस्कार {buyer},\n\nइनव्हॉइस {no} ({amount}) ची देय तारीख {due} आहे, याची आठवण करून देत आहोत. वेळेवर पेमेंटसाठी आमच्याकडून काही हवे असल्यास कळवा.\n\nधन्यवाद,\n{seller}",
  'reminder': "नमस्कार {buyer},\n\nइनव्हॉइस {no} ({amount}) चे पेमेंट {due} रोजी देय होते, आणि आता {late} दिवस झाले आहेत. कृपया पेमेंटची तारीख कळवा.\n\nधन्यवाद,\n{seller}",
  'firm': "आदरणीय {buyer},\n\nइनव्हॉइस {no} ({amount}) ची देय तारीख {due} होऊन {late} दिवस झाले आहेत. आम्ही उद्यम ({udyam}) मध्ये नोंदणीकृत {category} उद्योग आहोत. MSMED कायदा, 2006 च्या कलम 16 नुसार उशिरा पेमेंटवर {rate}% वार्षिक, दरमहा चक्रवाढ व्याज लागते. आज ते {interest} आहे.\n\nकृपया याच आठवड्यात पेमेंट करा, म्हणजे व्याज वाढणार नाही.\n\nआपला,\n{seller}",
  'interest': "आदरणीय {buyer},\n\nविषय: MSMED कायदा, 2006 च्या कलम 16 आणि 17 नुसार व्याजासह पेमेंट - इनव्हॉइस {no}\n\nइनव्हॉइस {no} ({amount}) ची देय तारीख {due} होती आणि {late} दिवसांनंतरही पेमेंट झालेले नाही. कलम 16 नुसार {start} पासून RBI बँक दराच्या तिप्पट ({rate}% वार्षिक) दरमहा चक्रवाढ व्याज देय आहे. {today} पर्यंत कलम 17 नुसार एकूण देय रक्कम {total} आहे: मुद्दल {outstanding} आणि व्याज {interest}.\n\nकृपया 7 दिवसांत {total} चे पेमेंट करा.\n\nआपला,\n{seller}\nउद्यम: {udyam}",
  'notice': "MSMED कायदा, 2006 अंतर्गत कायदेशीर नोटीस\n\nप्रति: {buyer}\nप्रेषक: {seller} (उद्यम {udyam}, {category} उद्योग)\nदिनांक: {today}\n\n1. आम्ही इनव्हॉइस {no} ({amount}) अंतर्गत माल किंवा सेवा दिल्या, ज्या {accepted} रोजी स्वीकारल्या गेल्या.\n2. कलम 15 नुसार पेमेंट {due} पर्यंत देय होते, ते {late} दिवसांनंतरही थकीत आहे.\n3. कलम 16 नुसार {start} पासून {rate}% वार्षिक दरमहा चक्रवाढ व्याज देय आहे. {today} पर्यंत {interest} व्याज झाले आहे, आणि कलम 17 नुसार एकूण देय {total} आहे.\n4. या नोटीसपासून 15 दिवसांत {total} (पेमेंटपर्यंत सुरू असलेल्या व्याजासह) भरा. अन्यथा आम्ही कलम 18 नुसार MSME ODR पोर्टलद्वारे सूक्ष्म व लघु उद्योग सुविधा परिषदेकडे प्रकरण पाठवू.\n\n{seller}",
 }
}
CAT = {'en': {'micro': 'micro', 'small': 'small'}, 'hi': {'micro': 'सूक्ष्म', 'small': 'लघु'}, 'mr': {'micro': 'सूक्ष्म', 'small': 'लघु'}}
LANGS = {'en': 'English', 'hi': 'Hindi', 'mr': 'Marathi', 'bn': 'Bengali', 'te': 'Telugu', 'ta': 'Tamil', 'gu': 'Gujarati', 'ur': 'Urdu',
         'kn': 'Kannada', 'or': 'Odia', 'ml': 'Malayalam', 'pa': 'Punjabi', 'as': 'Assamese'}


def facts(inv, calc, profile, today):
    return {'buyer': inv.get('party', 'Sir/Madam'), 'no': inv.get('number') or inv.get('id'), 'amount': inr(inv.get('amount', 0)),
            'due': fdate(calc.get('due_on')), 'late': str(calc.get('days_late', 0)), 'seller': profile.get('name', ''),
            'udyam': profile.get('udyam', ''), 'category': profile.get('category', 'micro'), 'rate': ('%.2f' % calc['rate']).rstrip('0').rstrip('.'),
            'interest': inr(calc.get('interest', 0)), 'total': inr(calc.get('total_claim', calc.get('outstanding', 0))),
            'outstanding': inr(calc.get('outstanding', 0)), 'start': fdate(calc.get('interest_start')), 'today': fdate(today),
            'accepted': fdate(calc.get('accepted_on'))}


def template(stage, lang, f):
    base = T.get(lang) or T['en']
    f2 = dict(f)
    f2['category'] = CAT.get(lang, CAT['en']).get(f['category'], f['category'])
    return base[stage].format(**f2)


def numbers(text):
    return sorted(set(re.findall(r'₹[\d,]+|\d+(?:\.\d+)?%', text)))


def draft(stage, lang, f, tone='', use_ai=True):
    """-> {'text', 'by', 'lang', 'checked'}. The template is always correct; the AI version is kept only if every amount,
    rate and date from the template is still in it."""
    base_lang = lang if lang in T else 'en'
    text = template(stage, base_lang, f)
    out = {'text': text, 'by': 'template', 'lang': base_lang, 'checked': True}
    if not use_ai or not talk.ai_on():
        if lang != base_lang:
            out['note'] = '%s needs the AI to be switched on, so this is in English.' % LANGS.get(lang, lang)
        return out
    want = set(numbers(text)) | {f['due'], f['today']} - {''}
    sys_ = ('You rewrite a payment message for an Indian small business. Keep every fact, amount, rate, date, invoice number and '
            'section number exactly as given, written the same way (₹ with Indian commas, dates as given). Do not add facts, threats '
            'or promises. Write in %s, natural and polite%s. Return {"text": "..."}.') % (LANGS.get(lang, 'English'), (', tone: ' + tone) if tone else '')
    try:
        got = talk.ask(sys_, text, wait=18, good=lambda d: isinstance(d.get('text'), str) and len(d['text']) > 40)
    except Exception:
        got = None
    if got and isinstance(got.get('text'), str):
        t = got['text'].strip()
        missing = [w for w in want if w and w not in t]
        if not missing:
            return {'text': t, 'by': 'ai', 'lang': lang, 'checked': True}
        out['note'] = 'The AI version dropped %s, so the checked version is shown.' % ', '.join(missing[:3])
    return out
