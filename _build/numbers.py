#!/usr/bin/env python3
"""Conta os itens do CV completo e gera data/numbers.yaml (fonte única dos números).

- Lê cv-full/cv-full_PT.md e conta os itens numerados de cada seção.
- Junta com data/manual.yaml (captação, citações etc.).
- Atualiza o número entre parênteses nos títulos das seções do CV completo (PT e EN).
Os demais documentos usam {{chave}} no texto, substituída na compilação (_build/filters.lua).
"""
import re

SECTIONS = {  # chave: (título PT, título EN)
    'artigos':     ('Artigos completos publicados em periódicos', 'Journal articles'),
    'anais':       ('Artigos completos publicados em anais de eventos', 'Full papers in conference proceedings'),
    'resumos':     ('Resumos publicados em anais de eventos', 'Abstracts in conference proceedings'),
    'preprints':   ('Artigos *preprint*', '*Preprints*'),
    'datasets':    ('Banco de dados', 'Datasets'),
    'dout_concl':  ('Doutorado concluído', 'PhD — completed'),
    'mest_concl':  ('Mestrado concluído', 'MSc — completed'),
    'ic_concl':    ('Iniciação Científica', 'Undergraduate research'),
    'tcc_concl':   ('Trabalho de Conclusão de Curso', 'Final-year projects'),
    'dout_and':    ('Doutorado em andamento', 'PhD — ongoing'),
    'mest_and':    ('Mestrado em andamento', 'MSc — ongoing'),
    'ic_and':      ('Iniciação Científica em andamento', 'Undergraduate research — ongoing'),
    'concursos':   ('Bancas de Concursos', 'Faculty hiring committees'),
    'bancas_dout': ('Bancas de Doutorado', 'PhD examination committees'),
    'bancas_mest': ('Bancas de Mestrado', 'MSc examination committees'),
    'qual_dout':   ('Exames de Qualificação de Doutorado', 'PhD qualifying exams'),
    'qual_mest':   ('Exames de Qualificação de Mestrado', 'MSc qualifying exams'),
}

def split(text):
    heads = [(m.start(), m.end(), m.group(2).strip()) for m in re.finditer(r'^(#{1,4}) (.+)$', text, re.M)]
    for i, (s, e, t) in enumerate(heads):
        yield s, e, t, text[e:(heads[i + 1][0] if i + 1 < len(heads) else len(text))]

def base(title):
    return re.sub(r'\s*\(\d*\)\s*$', '', title).strip()

def count(text):
    n = {}
    for _, _, t, body in split(text):
        for k, (pt, _) in SECTIONS.items():
            if base(t) == pt:
                n[k] = len(re.findall(r'^\d+\.\s', body, re.M))
    tcc = re.search(r'Bancas de Trabalho de Conclusão de Curso.*?\n(\|.*?)(?:\n\n|\Z)', text, re.S)
    n['bancas_tcc'] = sum(int(x) for x in re.findall(r'^\|\s*\d{4}\s*\|\s*(\d+)\s*\|', tcc.group(1), re.M)) if tcc else 0
    return n

def retitle(path, n, lang):
    text = open(path, encoding='utf-8').read()
    idx = 0 if lang == 'PT' else 1
    def fix(m):
        t = base(m.group(2))
        for k, names in SECTIONS.items():
            if t == names[idx] and k in n:
                return f'{m.group(1)} {t} ({n[k]})'
        return m.group(0)
    new = re.sub(r'^(#{2,4}) (.+)$', fix, text, flags=re.M)
    # renumera as listas de cada seção (1, 2, 3...) para leitura no GitHub
    out, k = [], 0
    for line in new.split('\n'):
        if re.match(r'^#{1,6} ', line):
            k = 0
        m = re.match(r'^(\d+)\.(\s+)', line)
        if m:
            k += 1
            line = f'{k}.' + line[len(m.group(1)) + 1:]
        out.append(line)
    new = '\n'.join(out)
    if new != text:
        open(path, 'w', encoding='utf-8').write(new)

def main():
    n = count(open('cv-full/cv-full_PT.md', encoding='utf-8').read())
    n['dout_total'] = n['dout_concl'] + n['dout_and']
    n['mest_total'] = n['mest_concl'] + n['mest_and']
    n['ic_total'] = n['ic_concl'] + n['ic_and']
    n['dissert_teses_concl'] = n['dout_concl'] + n['mest_concl']
    n['orient_concl'] = n['dout_concl'] + n['mest_concl'] + n['ic_concl'] + n['tcc_concl']
    n['orient_and'] = n['dout_and'] + n['mest_and'] + n['ic_and']
    n['orient_total'] = n['orient_concl'] + n['orient_and']
    n['bancas_pos'] = n['bancas_dout'] + n['bancas_mest'] + n['qual_dout'] + n['qual_mest']
    manual = open('data/manual.yaml', encoding='utf-8').read()
    with open('data/numbers.yaml', 'w', encoding='utf-8') as f:
        f.write('# GERADO por _build/numbers.py — não edite. Valores manuais em data/manual.yaml.\n')
        for k in sorted(n):
            f.write(f'{k}: {n[k]}\n')
        f.write('\n' + '\n'.join(l for l in manual.splitlines() if l and not l.startswith('#')) + '\n')
    retitle('cv-full/cv-full_PT.md', n, 'PT')
    try:
        retitle('cv-full/cv-full_EN.md', n, 'EN')
    except FileNotFoundError:
        pass
    print(' '.join(f'{k}={v}' for k, v in sorted(n.items())))

if __name__ == '__main__':
    main()
