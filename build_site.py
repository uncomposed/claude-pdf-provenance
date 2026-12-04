"""Build data.json for the GitHub Pages viewer (index.html).

It reads the git history and the current files, and finds where each essay
sentence comes from in its source file, so the viewer can jump straight there.

Usage, from the repository root:  python3 -I build_site.py
"""
import difflib, json, os, re, subprocess

ROOT = os.path.dirname(os.path.abspath(__file__))
g = lambda *a: subprocess.run(['git', '-C', ROOT, *a], check=True, capture_output=True, text=True).stdout

MARGINS = ['spoken-margins/F1-margins-on-draft-1.md', 'spoken-margins/F2-margins-on-draft-2.md',
           'spoken-margins/F3-margins-on-draft-3.md', 'spoken-margins/F4-margins-on-draft-4.md',
           'spoken-margins/F5-margins-on-two-papers.md']
EDIT = 'E-fable-the-editing-session.md'
DRAFTS = 'G-fable-drafts-3-and-4.md'
LATER_FILE = 'K-opus-the-formatting-session.md'
REVISION = 'L-opus-the-revision-session.md'
ESSAY, PROV = 'essay-draft-6.md', 'provenance-draft-6.json'
# Files to search for each source, in order. The first word-for-word match wins.
SOURCE_FILES = {
    'notebook': ['D-notebook-draft.md'],
    'spoken': MARGINS + [EDIT],
    'chat2': ['B-opus-the-contention.md'],
    'claude': MARGINS + [EDIT],
    'chat1': ['A-sonnet-the-refusal.md'],
    'chat3': [REVISION],
    'opus': [REVISION],
}

def norm(s):
    return ' '.join(re.findall(r"[a-z0-9']+", s.lower().replace('\u2019', "'")))

def blocks(text):
    """Paragraphs as (first line number, raw text), since some files wrap lines."""
    out, start, buf = [], None, []
    for i, line in enumerate(text.splitlines() + ['']):
        if buf and re.match(r'\s*(?:[-*+]|\d+\.|#+|>|\|)\s', line):
            out.append((start, ' '.join(buf)))   # a list item, heading or quote starts its own block
            start, buf = None, []
        if line.strip():
            if start is None:
                start = i
            buf.append(line.strip())
        elif buf:
            out.append((start, ' '.join(buf)))
            start, buf = None, []
    return out

def coverage(s, w):
    """Share of s found, in order, in w, counting runs of 5 or more characters."""
    m = difflib.SequenceMatcher(None, s, w, autojunk=False)
    return sum(b.size for b in m.get_matching_blocks() if b.size >= 5) / max(1, len(s))

def windows(raw):
    """Runs of one to three consecutive sentences from a paragraph, shortest first."""
    sents = re.split(r'(?<=[.!?"])\s+', raw)
    for size in (1, 2, 3):
        for k in range(len(sents) - size + 1):
            yield ' '.join(sents[k:k + size])

def plain(raw):
    raw = re.sub(r'^\s*(?:[-+]|\d+\.)\s+', '', raw)
    return re.sub(r'[*_`>]', '', raw).strip()

def locate(sentence, files, final):
    """Where the sentence first appears word for word, else the closest one to three sentences.
    Returns file, first line of the paragraph, score (1.0 = word for word), and the matched text."""
    s = norm(re.sub(r'\[\d+\]', '', sentence))
    for f in files:
        for start, raw in blocks(final[f]):
            if s in norm(raw):
                hit = next((w for w in windows(raw) if s in norm(w)), raw)
                return f, start, 1.0, plain(hit)
    best = (files[0], None, 0.0, '')
    words = set(s.split())
    for f in files:
        for start, raw in blocks(final[f]):
            if len(words & set(norm(raw).split())) < max(2, len(words) // 3):
                continue
            for w in windows(raw):
                nw = norm(w)
                r = difflib.SequenceMatcher(None, s, nw, autojunk=False).ratio()
                if len(nw) > 1.5 * len(s):   # a long spoken sentence that contains it
                    r = max(r, 0.9 * coverage(s, nw))
                if r > best[2] + 0.02:
                    best = (f, start, round(r, 2), plain(w))
    return best

# Where Claude Fable 5.2 first wrote each of its own sentences in the editing session (Appendix E).
# Keyed by the sentence's number in draft 4; provenance-draft-6.json maps those to draft 6.
# Checked against the full conversation record, which includes the text Fable wrote into each
# draft through its document tool. That draft text is not in the transcript, which shows only
# the chat; drafts 3 and 4 are in Appendix G. "wrote" is the message that first wrote it; "draft" the message that put the final
# wording into a draft, when that was a later message.
FABLE = {
    15: {'wrote': 21, 'how': 'wrote it straight into draft 3'},
    30: {'wrote': 23, 'how': 'proposed it in the chat', 'draft': 25},
    31: {'wrote': 23, 'how': 'proposed it in the chat, as "that\'s going away"', 'draft': 25},
    46: {'wrote': 21, 'how': "wrote it straight into draft 3, condensing the author's spoken margin on draft 1"},
    49: {'wrote': 25, 'how': 'wrote it into draft 4, as "I got my PDF anyway, and ChatGPT handed over four links the moment I asked"', 'draft': 33},
    50: {'wrote': 31, 'how': "proposed it in the chat after the author's second screenshot", 'draft': 33},
    58: {'wrote': 23, 'how': 'proposed it in the chat', 'draft': 25},
}

# Changes to the essay after the editing session, made in the formatting session (Appendix K).
# "ask" is the author's message asking for the change; "did" is Claude's message that made it.
# Keyed by the sentence's number in draft 4.
COMMA = {'what': 'the serial comma was added, after the author added one himself in the LessWrong draft', 'ask': 30, 'did': 31}
LATER = {
    4: [{'what': 'the full stop became a colon, joining the next sentence to it', 'ask': 55, 'did': 58}],
    5: [{'what': "joined to the sentence before it with a colon, and the second 'for' dropped", 'ask': 55, 'did': 58}],
    20: [COMMA, {'what': "'ever more difficult to navigate' was hyphenated", 'ask': 59, 'did': 60}],
    33: [COMMA],
    36: [COMMA, {'what': "'red team' became 'red-team'", 'ask': 59, 'did': 60}],
    38: [COMMA],
    40: [{'what': "'They' became 'It', to agree with 'the USA'", 'ask': 59, 'did': 60}],
    47: [{'what': 'the author added the serial comma himself in the LessWrong draft, and Claude copied it here', 'ask': 30, 'did': 31}],
    48: [{'what': 'made a section header, without its full stop', 'ask': 67, 'did': 68}],
}

# Changes made in the revision session (Appendix L), also keyed by the sentence's number in draft 4.
REVISED = {
    40: [{'what': "'It' changed back to the author's 'They', since 'It' could be read as Claude", 'ask': 44, 'did': 45}],
    43: [{'what': "'about 20 times out of 30', the author's placeholder, became the study's figures, 22 times out of 32", 'ask': 54, 'did': 55}],
    44: [{'what': "'evaluated' added, since the study compared Claude only with three OpenAI models", 'ask': 36, 'did': 37}],
    47: [{'what': "'happily' became 'dutifully'", 'ask': 36, 'did': 37}],
    53: [{'what': "'Draw a straight line, and' added, from the author's 'imagination straight line extrapolation'", 'ask': 36, 'did': 37}],
}

def message_lines(text):
    """Message number -> (line of its heading, speaker, time) in a transcript."""
    out = {}
    for i, line in enumerate(text.splitlines()):
        m = re.match(r'## (Author|Claude) \(message (\d+), [\d-]+ (\d\d:\d\d) UTC\)', line)
        if m:
            out[int(m.group(2))] = (i, m.group(1), m.group(3))
    return out

commits = []
for h in g('rev-list', '--reverse', 'HEAD').split():
    subject = g('log', '-1', '--format=%s', h).strip()
    body = g('log', '-1', '--format=%b', h).strip()
    body = '\n'.join(l for l in body.splitlines() if not l.startswith('Co-Authored-By'))
    files = []
    for line in g('show', '--name-status', '--format=', h).splitlines():
        status, path = line.split('\t', 1)
        entry = {'path': path, 'status': status}
        if path.lower().endswith(('.md', '.json')) and path != 'data.json':
            parent = g('rev-list', '--parents', '-n1', h).split()[1:]
            if status == 'A' or not parent:
                entry['added'] = g('show', f'{h}:{path}')
            elif status != 'D':
                diff = g('diff', '--unified=0', parent[0], h, '--', path)
                entry['added'] = '\n'.join(l[1:] for l in diff.splitlines()
                                           if l.startswith('+') and not l.startswith('+++'))
        files.append(entry)
    commits.append({'hash': h[:7], 'subject': subject, 'body': body, 'files': files})

final = {}
for path in g('ls-files').splitlines():
    if path.endswith(('.md', '.json')) and path != 'data.json':
        final[path] = open(os.path.join(ROOT, path), encoding='utf-8').read()

prov = json.loads(final[PROV])
from4 = {x['draft4']: x['n'] for x in prov['sentences'] if 'draft4' in x}
locs, weak = {}, []
for x in prov['sentences']:
    f, line, score, hit = locate(x['text'], SOURCE_FILES[x['source']], final)
    if score < 0.6:
        line, hit = None, ''
    locs[x['n']] = {'file': f, 'line': line, 'score': score, 'hit': hit}
    if score < 0.75:
        weak.append((x['n'], x['source'], score, x['text'][:60]))

# Sentences Claude Opus 5.5 condensed from the author's words in draft 6 match their source too loosely
# for locate(). Each is pinned to the passage it came from: draft 6 sentence -> (file, words in it).
F1, F5 = MARGINS[0], MARGINS[4]
ANCHORS = {
    16: (F1, 'only providing a link'), 17: (F1, 'only providing a link'),
    24: (REVISION, 'Claude really did say it would point you to the Pentagon Papers'),
    25: (F1, 'Pentagon Papers and the Snowden report'), 27: (F1, 'Pentagon Papers and the Snowden report'),
    28: (F1, 'Pentagon Papers and the Snowden report'), 29: (F1, 'Pentagon Papers and the Snowden report'),
    65: (F1, 'I buy with my own money'),
    72: (F1, 'in both of these situations, ChatGPT did the right thing'),
    73: (F1, 'in both of these situations, ChatGPT did the right thing'),
    92: (F5, 'who is enforcing domestic law'), 93: (F5, 'who is enforcing domestic law'),
    94: (F5, 'who is enforcing domestic law'),
}
for n, (f, words) in ANCHORS.items():
    hits = [(start, raw) for start, raw in blocks(final[f]) if words in raw]
    assert len(hits) == 1, (n, f, words, len(hits))
    locs[n].update(file=f, line=hits[0][0], score=min(locs[n]['score'], 0.99), hit=words)

ML = message_lines(final[EDIT])
prov_text = {x['n']: x['text'] for x in prov['sentences']}
for n4, f in FABLE.items():
    n = from4[n4]
    def msg(k):
        line, who, when = ML[k]
        return {'msg': k, 'line': line, 'who': who, 'when': when}
    w = f['wrote']
    prompt = max(k for k, v in ML.items() if k < w and v[1] == 'Author')
    entry = {'file': EDIT, 'how': f['how'], 'wrote': msg(w), 'prompt': msg(prompt)}
    if 'draft' in f:
        d = f['draft']
        entry['draft'] = msg(d)
        entry['draft_prompt'] = msg(max(k for k, v in ML.items() if k < d and v[1] == 'Author'))
    f2, line, score, hit = locate(prov_text[n], [DRAFTS], final)
    s = re.sub(r'\[\d+\]', '', prov_text[n]).strip()
    if score == 1.0:
        hit = s if s in hit else re.split(r'(?<=[.!?\]])\s+', hit)[0]
    if score == 1.0:
        entry['in_draft'] = {'file': DRAFTS, 'line': line, 'hit': hit}
    else:
        print('not word for word in', DRAFTS, ':', n, score)
    locs[n]['fable'] = entry

SESSIONS = {LATER_FILE: 'the formatting session (Appendix K)', REVISION: 'the revision session (Appendix L)'}
for file, table, key in ((LATER_FILE, LATER, from4.get), (REVISION, REVISED, from4.get)):
    KL = message_lines(final[file])
    for k, changes in table.items():
        n = key(k)
        if n is None:
            continue
        for c in changes:
            def kmsg(m):
                line, who, when = KL[m]
                return {'msg': m, 'line': line, 'who': who, 'when': when}
            assert KL[c['ask']][1] == 'Author' and KL[c['did']][1] == 'Claude', (n, c)
            locs[n].setdefault('later', {'changes': []})['changes'].append(
                {'file': file, 'session': SESSIONS[file], 'what': c['what'], 'ask': kmsg(c['ask']), 'did': kmsg(c['did'])})

json.dump({'commits': commits, 'final': final, 'locs': locs, 'essay': ESSAY, 'prov': PROV},
          open(os.path.join(ROOT, 'data.json'), 'w', encoding='utf-8'))
print(len(commits), 'commits,', len(final), 'text files,', len(locs), 'sentences located')
for w in weak:
    print('weak match:', w)
