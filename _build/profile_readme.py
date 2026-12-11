#!/usr/bin/env python3
"""Atualiza o README do perfil do GitHub (repositório albnc/albnc) a partir do CV.

Uso:  python3 _build/profile_readme.py ../albnc/README.md

Só o conteúdo entre marcadores <!-- AUTO:nome --> ... <!-- /AUTO:nome --> é reescrito;
o resto do README é texto livre. Blocos: glance, projects, publications, group.
Fontes: data/numbers.yaml, cv-short/cv-short_EN.md e cv-full/cv-full_EN.md.
"""
import re, sys

def numbers():
    n = {}
    for line in open('data/numbers.yaml', encoding='utf-8'):
        m = re.match(r'^(\w+):\s*"?(.*?)"?\s*$', line)
        if m: n[m.group(1)] = m.group(2)
    return n

def fill(text, n):
    return re.sub(r'{{(\w+)}}', lambda m: n.get(m.group(1), m.group(0)), text)

def section(md, title):
    m = re.search(rf'^#+ {re.escape(title)}(?: \(\d+\))?\s*$', md, re.M)
    if not m: return ''
    nxt = re.search(r'^#+ ', md[m.end():], re.M)
    return md[m.end(): m.end() + nxt.start() if nxt else len(md)]

def items(body):
    return [x.strip() for x in re.split(r'\n(?=\d+\.\s)', '\n' + body) if re.match(r'\d+\.\s', x.strip())]

def glance(n):
    return f'''| Journal articles | Conference papers | PhD supervised | MSc supervised | Researchers mentored | Funding raised |
|:--:|:--:|:--:|:--:|:--:|:--:|
| **{n['artigos']}** | **{n['anais']}** | **{n['dout_concl']}** (+{n['dout_and']} ongoing) | **{n['mest_concl']}** (+{n['mest_and']} ongoing) | **{n['orient_total']}** | **{n['captacao_total_en']}** |'''

def projects(short):
    body = section(short, 'Selected projects and funding')
    out = []
    import datetime
    year = datetime.date.today().year
    for per, txt in re.findall(r'^(\d{4} – (\d{4}))\n: (.+)$', body, re.M) and \
            [(a, c) for a, b, c in re.findall(r'^(\d{4} – (\d{4}))\n: (.+)$', body, re.M) if int(b) >= year]:
        out.append(f'- `{per}` {txt}')
    return '\n'.join(out)

def publications(short):
    body = section(short, 'Selected publications')
    pubs = [re.sub(r'^\d+\.\s+', '', x) for x in items(body)]
    pubs = [re.sub(r'\[([^\]]+)\]\{\.underline\}', r'<ins>\1</ins>', p) for p in pubs]
    return '<ins>Underlined</ins>: supervised students.\n\n' + '\n'.join(f'{i}. {p}' for i, p in enumerate(pubs, 1))

def person(item, done):
    item = re.sub(r'^\d+\.\s+', '', item)
    m = re.match(r'(\[[^\]]+\]\([^)]*\)|[^.]+)\. \*\*(.+?)\*\*\.?\s*(.*)', item, re.S)
    if not m: return item
    who, title, rest = m.groups()
    who = re.sub(r'\]\(\)', ']', who)
    year = re.search(r'\b(20\d{2})\.', rest)
    doi = re.search(r'DOI: \[[^\]]+\]\(([^)]+)\)', rest)
    t = f'[*{title}*]({doi.group(1)})' if doi else f'*{title}*'
    co = ' (co-supervision)' if 'co-supervision' in rest else ''
    return f'- {who}' + (f' ({year.group(1)})' if done and year else '') + f': {t}{co}'

def group(full, n):
    out = ['**Current members**', '']
    for title, label in [('PhD — ongoing', 'PhD'), ('MSc — ongoing', 'MSc'), ('Undergraduate research — ongoing', 'Undergraduate research')]:
        its = items(section(full, title))
        if its:
            out.append(f'*{label}*'); out.append('')
            out += [person(i, False) for i in its]; out.append('')
    out += ['<details>', f"<summary><b>Alumni</b> — {n['dout_concl']} PhD, {n['mest_concl']} MSc, "
            f"{n['ic_concl']} undergraduate research and {n['tcc_concl']} final-year projects</summary>", '']
    for title, label in [('PhD — completed', 'PhD'), ('MSc — completed', 'MSc')]:
        out.append(f'*{label}*'); out.append('')
        out += [person(i, True) for i in items(section(full, title))]; out.append('')
    out += ['Undergraduate research and final-year projects are listed in the '
            '[full CV](https://github.com/albnc/curriculum/blob/main/pdf/ALCunha_CV-Full_EN.pdf).', '', '</details>']
    return '\n'.join(out)

def main():
    target = sys.argv[1]
    n = numbers()
    short = fill(open('cv-short/cv-short_EN.md', encoding='utf-8').read(), n)
    full = open('cv-full/cv-full_EN.md', encoding='utf-8').read()
    blocks = {'glance': glance(n), 'projects': projects(short), 'publications': publications(short), 'group': group(full, n)}
    text = open(target, encoding='utf-8').read()
    for k, v in blocks.items():
        text, c = re.subn(rf'(<!-- AUTO:{k} -->).*?(<!-- /AUTO:{k} -->)', lambda m: f'{m.group(1)}\n\n{v}\n\n{m.group(2)}', text, flags=re.S)
        print(f'{k}: {"ok" if c else "marcador não encontrado"}')
    open(target, 'w', encoding='utf-8').write(text)

if __name__ == '__main__':
    main()
