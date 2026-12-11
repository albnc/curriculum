#!/usr/bin/env python3
"""Compara o XML do Lattes com o CV completo (cv-full/cv-full_PT.md).

Uso:
  python3 _build/lattes_sync.py                 # relatório do que está no Lattes e falta no CV
  python3 _build/lattes_sync.py --apply         # insere os itens que faltam, em ordem cronológica

O XML (lattes/*.xml) contém dados pessoais e não é versionado.
"""
import glob, re, sys, unicodedata
import xml.etree.ElementTree as ET

MD = 'cv-full/cv-full_PT.md'
SELF = 'CUNHA, A.L.'

def norm(s):
    s = unicodedata.normalize('NFKD', s or '').encode('ascii', 'ignore').decode().lower()
    return re.sub(r'[^a-z0-9]', '', s)

def cite(name):
    """'LOURO, T. V.' ou 'Carvalho, Fernando Lima de' -> 'LOURO, T.V.' / 'CARVALHO, F.L.'"""
    name = (name or '').strip().rstrip('.')
    if ',' not in name:
        return name.upper()
    sur, ini = name.split(',', 1)
    words = [w for w in re.split(r'[\s.]+', ini) if w and w.lower() not in ('de', 'da', 'do', 'dos', 'das', 'e')]
    return f"{sur.strip().upper()}, {''.join(w[0].upper() + '.' for w in words)}"

def load(xml):
    r = ET.parse(xml).getroot()
    students = set()
    for tag in ('ORIENTACOES-CONCLUIDAS-PARA-MESTRADO', 'ORIENTACOES-CONCLUIDAS-PARA-DOUTORADO',
                'OUTRAS-ORIENTACOES-CONCLUIDAS', 'ORIENTACAO-EM-ANDAMENTO-DE-MESTRADO',
                'ORIENTACAO-EM-ANDAMENTO-DE-DOUTORADO'):
        for e in r.iter(tag):
            d = e[1]
            i = d.get('NUMERO-ID-ORIENTADO') or d.get('NUMERO-ID-ORIENTANDO')
            n = d.get('NOME-DO-ORIENTADO') or d.get('NOME-DO-ORIENTANDO')
            if i: students.add(i)
            if n: students.add(norm(n))
    return r, students

def authors(e, students):
    out = []
    for a in sorted(e.findall('AUTORES'), key=lambda a: int(a.get('ORDEM-DE-AUTORIA', '0'))):
        full, c = a.get('NOME-COMPLETO-DO-AUTOR', ''), cite(a.get('NOME-PARA-CITACAO'))
        if norm(full).startswith('andreluizbarbosanunes'):
            out.append(f'**{SELF}**')
        elif a.get('NRO-ID-CNPQ') in students or norm(full) in students:
            out.append(f'[{c}]{{.underline}}')
        else:
            out.append(c)
    return '; '.join(out)

def doi_link(doi):
    doi = (doi or '').strip()
    return f'\\\n<DOI: [{doi}](https://doi.org/{doi})>' if doi else ''

def records(r, students):
    R = {}
    # --- produção bibliográfica
    for e in r.iter('ARTIGO-PUBLICADO'):
        b, d = e.find('DADOS-BASICOS-DO-ARTIGO'), e.find('DETALHAMENTO-DO-ARTIGO')
        vol = f" v.{d.get('VOLUME')}," if d.get('VOLUME') else ''
        pg = f" p.{d.get('PAGINA-INICIAL')}" + (f"-{d.get('PAGINA-FINAL')}" if d.get('PAGINA-FINAL') else '') if d.get('PAGINA-INICIAL') else ''
        md = f"{authors(e, students)} ({b.get('ANO-DO-ARTIGO')}) {b.get('TITULO-DO-ARTIGO')}. {d.get('TITULO-DO-PERIODICO-OU-REVISTA')}.{vol}{pg}{doi_link(b.get('DOI'))}"
        R.setdefault('Artigos completos publicados em periódicos', []).append((b.get('ANO-DO-ARTIGO'), b.get('TITULO-DO-ARTIGO'), md, None, b.get('DOI')))
    for e in r.iter('TRABALHO-EM-EVENTOS'):
        b, d = e.find('DADOS-BASICOS-DO-TRABALHO'), e.find('DETALHAMENTO-DO-TRABALHO')
        md = f"{authors(e, students)} ({b.get('ANO-DO-TRABALHO')}) {b.get('TITULO-DO-TRABALHO')}. In: {d.get('NOME-DO-EVENTO')}, {d.get('ANO-DE-REALIZACAO')}, {d.get('CIDADE-DO-EVENTO')}. {d.get('TITULO-DOS-ANAIS-OU-PROCEEDINGS')}."
        sec = 'Artigos completos publicados em anais de eventos' if b.get('NATUREZA') == 'COMPLETO' else 'Resumos publicados em anais de eventos'
        R.setdefault(sec, []).append((b.get('ANO-DO-TRABALHO'), b.get('TITULO-DO-TRABALHO'), md))
    for e in r.iter('OUTRA-PRODUCAO-BIBLIOGRAFICA'):
        b = e.find('DADOS-BASICOS-DE-OUTRA-PRODUCAO')
        url = b.get('HOME-PAGE-DO-TRABALHO', '').strip('[]')
        md = f"{authors(e, students)} ({b.get('ANO')}) {b.get('TITULO')}. <{url}>" if url else f"{authors(e, students)} ({b.get('ANO')}) {b.get('TITULO')}."
        R.setdefault('Artigos *preprint*', []).append((b.get('ANO'), b.get('TITULO'), md))
    # --- orientações
    def orient(tag, sec, kind):
        for e in r.iter(tag):
            b, d = e[0], e[1]
            nome = d.get('NOME-DO-ORIENTADO') or d.get('NOME-DO-ORIENTANDO')
            tit = b.get('TITULO') or b.get('TITULO-DO-TRABALHO')
            lid = d.get('NUMERO-ID-ORIENTADO') or d.get('NUMERO-ID-ORIENTANDO')
            who = f'[{nome}](https://lattes.cnpq.br/{lid})' if lid else nome
            bolsa = d.get('NOME-DA-AGENCIA') or 'sem bolsa'
            co = ' (coorientação)' if d.get('TIPO-DE-ORIENTACAO') == 'CO_ORIENTADOR' else ''
            inst = d.get('NOME-DA-INSTITUICAO') or d.get('NOME-INSTITUICAO') or ''
            curso = d.get('NOME-DO-CURSO') or d.get('NOME-CURSO') or ''
            k = kind or ('Iniciação científica' if b.get('NATUREZA') == 'INICIACAO_CIENTIFICA' else 'Trabalho de conclusão de curso')
            s = sec or ('Iniciação Científica' if b.get('NATUREZA') == 'INICIACAO_CIENTIFICA' else 'Trabalho de Conclusão de Curso')
            link = b.get('HOME-PAGE') or ''
            link = f'\\\nDOI: [{link.replace("https://doi.org/", "")}]({link})' if 'doi.org' in link else ''
            md = f"{who}. **{tit}**. {b.get('ANO')}. {k}{co} ({curso}) - {inst}. Bolsa: {bolsa}{link}"
            R.setdefault(s, []).append((b.get('ANO'), tit, md, nome))
    orient('ORIENTACOES-CONCLUIDAS-PARA-DOUTORADO', 'Doutorado concluído', 'Tese')
    orient('ORIENTACOES-CONCLUIDAS-PARA-MESTRADO', 'Mestrado concluído', 'Dissertação')
    orient('OUTRAS-ORIENTACOES-CONCLUIDAS', None, None)
    orient('ORIENTACAO-EM-ANDAMENTO-DE-DOUTORADO', 'Doutorado em andamento', 'Tese')
    orient('ORIENTACAO-EM-ANDAMENTO-DE-MESTRADO', 'Mestrado em andamento', 'Dissertação')
    # --- bancas
    def banca(tag, sec_of):
        for e in r.iter(tag):
            b, d = e[0], e[1]
            parts = []
            for p in e.findall('PARTICIPANTE-BANCA'):
                full = p.get('NOME-COMPLETO-DO-PARTICIPANTE-DA-BANCA', '')
                parts.append(f'**{SELF}**' if norm(full).startswith('andreluizbarbosanunes') else cite(p.get('NOME-PARA-CITACAO-DO-PARTICIPANTE-DA-BANCA')))
            nome = d.get('NOME-DO-CANDIDATO', '')
            md = f"{'; '.join(parts).rstrip('.')}. Banca de {nome}. **{b.get('TITULO')}**, {b.get('ANO')}. ({d.get('NOME-CURSO', '')}) {d.get('NOME-INSTITUICAO', '')}."
            R.setdefault(sec_of(b), []).append((b.get('ANO'), b.get('TITULO'), md, nome))
    banca('PARTICIPACAO-EM-BANCA-DE-DOUTORADO', lambda b: 'Bancas de Doutorado')
    banca('PARTICIPACAO-EM-BANCA-DE-MESTRADO', lambda b: 'Bancas de Mestrado')
    banca('PARTICIPACAO-EM-BANCA-DE-EXAME-QUALIFICACAO',
          lambda b: 'Exames de Qualificação de Doutorado' if 'doutorado' in b.get('NATUREZA', '').lower() else 'Exames de Qualificação de Mestrado')
    return R

def sections(text):
    """{prefixo do título: (início, fim)} para cada seção com lista numerada."""
    out, heads = {}, [(m.start(), m.end(), m.group(2)) for m in re.finditer(r'^(#{2,4}) (.+)$', text, re.M)]
    for i, (s, e, t) in enumerate(heads):
        end = heads[i + 1][0] if i + 1 < len(heads) else len(text)
        out[re.sub(r'\s*\(.*$', '', t).strip()] = (e, end)
    return out

def year_of(item):
    m = re.search(r'\((\d{4})\)|[\s,.](\d{4})[.,]', item)
    return int(m.group(1) or m.group(2)) if m else 0

def insert(text, span, md, year):
    s, e = span
    body = text[s:e]
    items = list(re.finditer(r'^\d+\.\s', body, re.M))
    pos = None
    for it in items:
        nxt = body.find('\n\n', it.start())
        if year_of(body[it.start():nxt if nxt > 0 else len(body)]) < int(year or 0):
            pos = s + it.start(); break
    block = f'1. {md}\n\n'
    if pos is None:  # vai para o fim da lista
        last = items[-1] if items else None
        pos = s + (body.find('\n\n', last.start()) + 2 if last and body.find('\n\n', last.start()) > 0 else len(body))
        block = f'1. {md}\n\n'
    return text[:pos] + block + text[pos:]

def main():
    apply = '--apply' in sys.argv
    xml = sorted(glob.glob('lattes/*.xml'))[-1]
    r, students = load(xml)
    text = open(MD, encoding='utf-8').read()
    total = 0
    for sec, recs in records(r, students).items():
        secs = sections(text)
        if sec not in secs:
            print(f'[seção não encontrada no CV] {sec} ({len(recs)} itens no Lattes)'); continue
        s, e = secs[sec]
        body = norm(text[s:e])
        whole = norm(text)
        def found(x):
            if len(x) > 4 and x[4] and x[4].lower() in text.lower():      # DOI em qualquer parte do CV
                return True
            if len(x) > 3 and x[3]:                                       # orientações e bancas: nome ou título na seção
                return norm(x[3]) in body or norm(x[1])[:30] in body
            return norm(x[1])[:30] in whole                               # produção: título em qualquer parte do CV
        miss = [x for x in recs if not found(x)]
        print(f'{sec}: {len(recs)} no Lattes · {len(miss)} ausentes no CV')
        for x in sorted(miss, key=lambda x: x[0] or ''):
            print(f'   + {x[0]} {x[1][:80]}')
            if apply:
                text = insert(text, sections(text)[sec], x[2], x[0])
        total += len(miss)
    if apply and total:
        open(MD, 'w', encoding='utf-8').write(text)
        print(f'\n{total} itens inseridos em {MD}. Revise e ajuste os textos.')

if __name__ == '__main__':
    main()
