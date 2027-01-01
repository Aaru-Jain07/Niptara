"""Asks an AI for JSON: Gemini first, its lighter models next, Groq last. Keys stay on the server.
Personal numbers (phone, email, PAN, bank account) are masked before any text leaves the server."""
import json
import os
import re
import time
import urllib.error
import urllib.request

key = lambda n: (os.environ.get(n) or '').strip()
ai_on = lambda: bool(key('GEMINI_API_KEY') or key('GROQ_API_KEY'))
PASS = (KeyError, IndexError, ValueError, TypeError, OSError)

MASKS = [(re.compile(r'[\w.+-]+@[\w-]+\.[\w.]+'), '[email]'), (re.compile(r'(?<!\d)(?:\+?91[\s-]?)?[6-9]\d{9}(?!\d)'), '[phone]'),
         (re.compile(r'\b[A-Z]{5}\d{4}[A-Z]\b'), '[PAN]'), (re.compile(r'(?<!\d)\d{11,18}(?!\d)'), '[account]')]


def mask(t):
    for rx, rep in MASKS:
        t = rx.sub(rep, t)
    return t


def gemini(model, system, user, left):
    body = {'contents': [{'role': 'user', 'parts': [{'text': user}]}], 'systemInstruction': {'parts': [{'text': system}]},
            'generationConfig': {'temperature': 0.2, 'responseMimeType': 'application/json', 'thinkingConfig': {'thinkingBudget': 0} if '-2.5-' in model else {'thinkingLevel': 'low'}}}
    req = urllib.request.Request('https://generativelanguage.googleapis.com/v1beta/models/%s:generateContent' % model, json.dumps(body).encode(),
                                 {'Content-Type': 'application/json', 'x-goog-api-key': key('GEMINI_API_KEY')})
    with urllib.request.urlopen(req, timeout=left) as r:
        out = json.loads(r.read())
    return ''.join(p.get('text', '') for p in out['candidates'][0]['content']['parts'] if not p.get('thought'))


def groq(model, system, user, left):
    body = {'model': model, 'temperature': 0.2, 'max_completion_tokens': 4000, 'response_format': {'type': 'json_object'},
            'messages': [{'role': 'system', 'content': system + ' Answer with one JSON object only.'}, {'role': 'user', 'content': user}]}
    if 'qwen' in model:
        body['reasoning_effort'] = 'none'
    req = urllib.request.Request('https://api.groq.com/openai/v1/chat/completions', json.dumps(body).encode(),
                                 {'Content-Type': 'application/json', 'Authorization': 'Bearer ' + key('GROQ_API_KEY'), 'User-Agent': 'niptara/1.0'})
    with urllib.request.urlopen(req, timeout=left) as r:
        out = json.loads(r.read())
    return re.sub(r'(?s)^.*</think>', '', out['choices'][0]['message']['content'])


MORE_GEMINI = ['gemini-3.8-flash', 'gemini-3.7-flash', 'gemini-3.6-flash', 'gemini-3.5-flash', 'gemini-3-flash-preview', 'gemini-2.5-flash', 'gemini-flash-lite-latest', 'gemini-2.5-flash-lite']
GROQ = ['llama-3.3-70b-versatile', 'qwen/qwen3-32b']
rest = {}


def line_up():
    g = [(gemini, m) for m in dict.fromkeys([key('GEMINI_MODEL') or 'gemini-flash-latest', *MORE_GEMINI]) if rest.get(m, 0) < time.time()] if key('GEMINI_API_KEY') else []
    q = [(groq, m) for m in dict.fromkeys([key('GROQ_MODEL') or GROQ[0], *GROQ]) if rest.get(m, 0) < time.time()] if key('GROQ_API_KEY') else []
    return g[:4] + q[:2]


def ask(system, user, wait=22, good=None, via=None):
    L = line_up()
    if not L:
        return None
    user = mask(user)
    end, last, weak = time.time() + wait, None, None
    has_groq = any(f is groq for f, _ in L)
    for i, (use, model) in enumerate(L):
        left = end - time.time()
        keep = min(9, wait * .4) if use is gemini and has_groq else 0
        if left - keep < 3:
            if keep:
                continue
            break
        try:
            said = use(model, system, user, min(left - keep, 13) if i < len(L) - 1 else left)
            data = json.loads(re.sub(r'^\s*```(?:json)?|```\s*$', '', said))
            if not isinstance(data, dict):
                data = {'items': data}
            if via is not None:
                via.append(model)
            if good and not good(data):
                weak = weak or data
                continue
            return data
        except PASS as e:
            last = e
            if getattr(e, 'code', 0) in (404, 429):
                rest[model] = time.time() + (3600 if e.code == 404 else 60)
            print('niptara ai', model, getattr(e, 'code', '') or type(e).__name__)
    if weak is not None:
        return weak
    if last:
        raise last
    return None


def works():
    out = {}
    for name, f in (('gemini', gemini), ('groq', groq)):
        who = [x for x in line_up() if x[0] is f]
        if not who:
            out[name] = 'no key'
            continue
        try:
            use, model = who[0]
            json.loads(use(model, 'Return {"ok":true} as JSON.', 'ok?', 15))
            out[name] = 'yes (%s)' % model
        except urllib.error.HTTPError as e:
            out[name] = {400: 'the key or request is wrong', 401: 'the key is wrong', 403: 'the key is not allowed', 404: 'that model is gone', 429: 'free limit used up for now'}.get(e.code, 'answered %d' % e.code)
        except Exception as e:
            out[name] = 'no answer: ' + type(e).__name__
    return out


def vision(system, text, b64, mime, wait=40):
    """Gemini reads a photo or PDF. Returns JSON or None. Groq is not used here: it cannot read PDFs."""
    if not key('GEMINI_API_KEY'):
        return None
    last = None
    for model in [m for m in dict.fromkeys([key('GEMINI_MODEL') or 'gemini-flash-latest', *MORE_GEMINI]) if rest.get(m, 0) < time.time()][:3]:
        body = {'contents': [{'role': 'user', 'parts': [{'inline_data': {'mime_type': mime, 'data': b64}}, {'text': mask(text)}]}],
                'systemInstruction': {'parts': [{'text': system}]},
                'generationConfig': {'temperature': 0, 'responseMimeType': 'application/json'}}
        req = urllib.request.Request('https://generativelanguage.googleapis.com/v1beta/models/%s:generateContent' % model, json.dumps(body).encode(),
                                     {'Content-Type': 'application/json', 'x-goog-api-key': key('GEMINI_API_KEY')})
        try:
            with urllib.request.urlopen(req, timeout=wait) as r:
                out = json.loads(r.read())
            said = ''.join(p.get('text', '') for p in out['candidates'][0]['content']['parts'] if not p.get('thought'))
            return json.loads(re.sub(r'^\s*```(?:json)?|```\s*$', '', said))
        except PASS as e:
            last = e
            if getattr(e, 'code', 0) in (404, 429):
                rest[model] = time.time() + (3600 if e.code == 404 else 60)
    if last:
        raise last
    return None
