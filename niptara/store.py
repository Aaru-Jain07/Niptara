"""Where workspaces are kept: Upstash Redis when its keys are set, a local SQLite file on a laptop."""
import json
import os
import sqlite3
import urllib.request

PREFIX = 'niptara:'


class Redis:
    name = 'upstash'

    def __init__(self, url, token):
        self.url, self.token = url.rstrip('/'), token

    def cmd(self, *a):
        req = urllib.request.Request(self.url, json.dumps(a).encode(), {'Authorization': 'Bearer ' + self.token, 'Content-Type': 'application/json'})
        with urllib.request.urlopen(req, timeout=8) as r:
            return json.loads(r.read())['result']

    def get(self, k):
        return self.cmd('GET', PREFIX + k)

    def set(self, k, v):
        return self.cmd('SET', PREFIX + k, v)

    def add(self, k, v):
        return self.cmd('SET', PREFIX + k, v, 'NX') == 'OK'

    def hit(self, k, secs):
        n = self.cmd('INCR', PREFIX + 'hit:' + k)
        if n == 1:
            self.cmd('EXPIRE', PREFIX + 'hit:' + k, secs)
        return n


class Lite:
    name = 'sqlite'

    def __init__(self, path):
        self.path = path
        c = self.db()
        c.execute('create table if not exists kv(k text primary key, v text)')
        c.close()

    def db(self):
        return sqlite3.connect(self.path, timeout=8, isolation_level=None)

    def run(self, sql, args):
        c = self.db()
        try:
            cur = c.execute(sql, args)
            return cur.fetchone() if sql.startswith('select') else cur.rowcount
        finally:
            c.close()

    def get(self, k):
        r = self.run('select v from kv where k=?', (k,))
        return r[0] if r else None

    def set(self, k, v):
        self.run('insert or replace into kv values(?,?)', (k, v))

    def add(self, k, v):
        return self.run('insert or ignore into kv values(?,?)', (k, v)) == 1

    def hit(self, k, secs):
        return 0


def open_store():
    env = os.environ
    url = env.get('UPSTASH_REDIS_REST_URL') or env.get('KV_REST_API_URL')
    tok = env.get('UPSTASH_REDIS_REST_TOKEN') or env.get('KV_REST_API_TOKEN')
    if url and tok:
        return Redis(url, tok)
    if env.get('VERCEL'):
        return None
    return Lite(env.get('NIPTARA_DB', 'niptara.db'))
