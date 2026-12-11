#!/usr/bin/env python3
"""Gera cv-full/cv-full_EN.md a partir de cv-full/cv-full_PT.md.

Prosa traduzida à mão em _build/en_sections.py; listas (orientações, bancas,
projetos, cursos) traduzidas por regras; títulos de trabalhos no idioma original
(orientações usam o título em inglês do Lattes, quando houver).
"""
import re, sys, glob, unicodedata
import xml.etree.ElementTree as ET
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from en_sections import HAND
PT = open('cv-full/cv-full_PT.md', encoding='utf-8').read()

def norm(s):
    s = unicodedata.normalize('NFKD', s or '').encode('ascii', 'ignore').decode().lower()
    return re.sub(r'[^a-z0-9]', '', s)

# títulos em inglês das orientações (Lattes) + traduções para orientações em andamento
EN_TITLE = {}
EXTRA_EN = {
    'Análise do comportamento de motociclistas em segmentos urbanos: relação entre padrões de pilotagem e perfil do condutor':
        'Analysis of motorcyclist behaviour on urban segments: relationship between riding patterns and rider profile',
    'Avaliação de inferência causal e efeitos espaciais no comportamento de viagem':
        'Evaluation of causal inference and spatial effects on travel behaviour',
    'Comparação de métodos de previsão de alagamentos para avaliação de resiliência urbana: Estudo aplicado ao transporte público de Curitiba, PR':
        'Comparing flood prediction methods to assess urban resilience: an application to public transport in Curitiba, PR',
    'Implementação da perda de eficiência de freios de caminhões no modelo SUMO':
        'Implementing truck brake-efficiency loss in the SUMO traffic model',
    'Análise do acesso à equipamentos públicos por ônibus em cidades brasileiras':
        'Bus access to public facilities in Brazilian cities',
    'Análise de acessibilidade por ônibus em Santa Rita do Sapucaí-MG':
        'Bus accessibility in Santa Rita do Sapucaí-MG',
}
xmls = glob.glob('lattes/*.xml')
if xmls:
    r = ET.parse(xmls[0]).getroot()
    for e in r.iter():
        t, ti = e.get('TITULO') or e.get('TITULO-DO-TRABALHO'), e.get('TITULO-INGLES') or e.get('TITULO-DO-TRABALHO-INGLES')
        if t and ti and ti.strip():
            EN_TITLE[norm(t)[:60]] = ti.strip().rstrip('.')
for t, ti in EXTRA_EN.items():
    EN_TITLE[norm(t)[:60]] = ti

HEAD = {
 'Identificação e Formação': 'Identification and Education', 'Dados Pessoais': 'Personal details', 'Formação': 'Education',
 'Licenças': 'Leaves', 'Mobilidade Internacional': 'International mobility', 'Prêmios': 'Awards',
 'Formação complementar': 'Complementary training', 'Experiência Profissional': 'Professional experience',
 'Trajetória Docente e Pedagógica': 'Teaching', 'Disciplinas Ministradas': 'Courses taught', 'Graduação': 'Undergraduate',
 'Pós-graduação': 'Graduate', 'Orientações Acadêmicas': 'Supervision', 'Orientações Concluídas': 'Completed supervisions',
 'Doutorado concluído': 'PhD — completed', 'Mestrado concluído': 'MSc — completed', 'Iniciação Científica': 'Undergraduate research',
 'Trabalho de Conclusão de Curso': 'Final-year projects', 'Em andamento': 'Ongoing supervisions',
 'Doutorado em andamento': 'PhD — ongoing', 'Mestrado em andamento': 'MSc — ongoing',
 'Iniciação Científica em andamento': 'Undergraduate research — ongoing', 'Produção Científica': 'Research output',
 'Artigos completos publicados em periódicos': 'Journal articles', 'Artigos completos publicados em anais de eventos': 'Full papers in conference proceedings',
 'Resumos publicados em anais de eventos': 'Abstracts in conference proceedings', 'Repositórios livres': 'Open repositories',
 'Artigos *preprint*': '*Preprints*', 'Banco de dados': 'Datasets', 'Projetos de Pesquisa e Financiamentos': 'Research projects and funding',
 'Pesquisa e Desenvolvimento (P&D) com empresas': 'Industry R&D', 'Financiamentos com avaliação por pares': 'Peer-reviewed grants',
 'Assessoria e Consultoria': 'Consulting', 'Cooperações Técnico-Científicas': 'Technical-scientific cooperation',
 'Projetos de Extensão': 'Outreach projects', 'Gestão e Serviço': 'Leadership and service', 'Participação em Bancas': 'Examination committees',
 'Bancas de Concursos': 'Faculty hiring committees', 'Bancas de Doutorado': 'PhD examination committees',
 'Bancas de Mestrado': 'MSc examination committees', 'Exames de Qualificação de Doutorado': 'PhD qualifying exams',
 'Exames de Qualificação de Mestrado': 'MSc qualifying exams',
 'Bancas de Trabalho de Conclusão de Curso (Graduação)': 'Undergraduate final-project committees',
}
MONTHS = dict(janeiro='January', fevereiro='February', março='March', abril='April', maio='May', junho='June', julho='July',
              agosto='August', setembro='September', outubro='October', novembro='November', dezembro='December')
M = '|'.join(MONTHS)
def dates(s):
    s = re.sub(rf'(\d+) de ({M}) a (\d+) de ({M}) de (\d{{4}})', lambda m: f'{MONTHS[m[2]]} {m[1]} to {MONTHS[m[4]]} {m[3]}, {m[5]}', s)
    s = re.sub(rf'(\d+) (?:a|e) (\d+) de ({M}) de (\d{{4}})', lambda m: f'{MONTHS[m[3]]} {m[1]}–{m[2]}, {m[4]}', s)
    s = re.sub(rf'(\d+) de ({M}) de (\d{{4}})', lambda m: f'{MONTHS[m[2]]} {m[1]}, {m[3]}', s)
    s = re.sub(rf'({M}) a ({M}) de (\d{{4}})', lambda m: f'{MONTHS[m[1]]} to {MONTHS[m[2]]} {m[3]}', s)
    s = re.sub(rf'\b({M}) de (\d{{4}})', lambda m: f'{MONTHS[m[1]]} {m[2]}', s)
    return s

COMMON = [
 ('Universidade de São Paulo', 'University of São Paulo'), ('Escola de Engenharia de São Carlos', 'São Carlos School of Engineering'),
 ('(Engenharia de Transportes)', '(Transportation Engineering)'), ('(Engenharia Civil)', '(Civil Engineering)'),
 ('Estados Unidos', 'United States'), ('Holanda', 'Netherlands'), ('Austrália', 'Australia'), ('Brasil', 'Brazil'),
 ('Carga horária', 'Workload'),
]
def common(s):
    for a, b in COMMON: s = s.replace(a, b)
    return s

def r_complementar(s):
    for a, b in [('Curso de curta duração online', 'Online short course'), ('Cursos de curta duração', 'Short courses'),
                 ('Curso de curta duração', 'Short course'), ('Curso de capacitação docente', 'Faculty training course'),
                 ('Ciclo de Atividades de Desenvolvimento Docente da USP', 'USP Faculty Development Programme'),
                 ('Desenvolvimento e Capacitação Docente da USP', 'USP Faculty Development Programme'),
                 ('Pró-reitoria de Pesquisa da USP', 'USP Office of the Provost for Research'), ('Palestras online', 'Online lectures'),
                 ('Extensão universitária', 'University extension course'), ('Seminário', 'Seminar'),
                 ('Congresso ANPET (Associação Nacional de Pesquisa e Ensino em Transporte)', 'ANPET Congress'),
                 ('"_Visualização de dados_"', '"_Data visualisation_"'), ('"_Aprendizado de Máquinas_"', '"_Machine learning_"'),
                 (' em *English as a Medium of Instruction* (EMI)', ' in *English as a Medium of Instruction* (EMI)')]:
        s = s.replace(a, b)
    return dates(common(s))

def r_orient(s):
    def title(m):
        t = EN_TITLE.get(norm(m.group(1))[:60])
        return f'**{t}**' if t and t[0].isupper() else m.group(0)
    s = re.sub(r'\*\*(.+?)\*\*', title, s)
    for a, b in [('. Tese (', '. PhD thesis ('), ('. Dissertação (', '. MSc dissertation ('), ('. Iniciação científica (', '. Undergraduate research ('),
                 ('. Trabalho de conclusão de curso (', '. Final-year project ('), ('. Curso (', '. Final-year project ('),
                 ('Bolsa: sem bolsa', 'Scholarship: none'), ('Bolsa:', 'Scholarship:'), ('(coorientação)', '(co-supervision)'),
                 ('co-orientação', 'co-supervision'), ('Convênio de duplo diploma', 'Double-degree agreement'),
                 ('Programa Unificado de Bolsas', 'USP unified scholarship programme'),
                 ('CNPq PIBIC (Programa Institucional de Bolsas de Iniciação Científica)', 'CNPq PIBIC'),
                 ('CNPq projeto do docente', "CNPq (supervisor's grant)"), ('(Engenharia Elétrica)', '(Electrical Engineering)')]:
        s = s.replace(a, b)
    return common(s)

def r_banca(s):
    s = re.sub(r'Banca de ([^.*]+?)\. \*\*', r'Candidate: \1. **', s)
    s = re.sub(r'(?<=[.*])\.\s+Candidate:', ' — Candidate:', s)
    s = re.sub(r'(?<=[.*])\s+Candidate:', ' — Candidate:', s)
    for a, b in [('Pós-graduação em Engenharia de Transportes', 'Graduate Program in Transportation Engineering'),
                 ('Pós-graduação em Engenharia Elétrica', 'Graduate Program in Electrical Engineering'),
                 ('Pós-graduação em', 'Graduate Program in'), ('Geotecnia e Transportes', 'Geotechnics and Transportation'),
                 ('Engenharia de Produção', 'Production Engineering'), ('Engenharia Civil', 'Civil Engineering'),
                 ('Engenharia de Transportes', 'Transportation Engineering'), ('Engenharia Elétrica', 'Electrical Engineering')]:
        s = s.replace(a, b)
    s = re.sub(r'Universidade Federal d[oae] ', 'Federal University of ', s)
    return common(s)

def r_concurso(s):
    for a, b in [('Membro da banca examinadora do Concurso Público de', 'Member of the examination board of the public competition for'),
                 ('Membro da Comissão Julgadora do Concurso Público para contratação de', 'Member of the selection committee of the public competition for'),
                 ('Professor Adjunto A', 'Adjunct Professor A'), ('Professor Assistente A', 'Assistant Professor A'),
                 ('Professor Adjunto', 'Adjunct Professor'), ('Professor Doutor', 'Assistant Professor (*Professor Doutor*)'),
                 ('na área de', 'in'), ('Infraestrutura e Economia dos Transportes', 'Transport Infrastructure and Economics'),
                 ('Engenharia de Transportes', 'Transportation Engineering'), ('Engenharia Civil', 'Civil Engineering'),
                 ('Faculdade de Tecnologia Universidade Estadual de Campinas', 'School of Technology, University of Campinas'),
                 ('Universidade de Brasília', 'University of Brasília'),
                 ('Faculdade de Engenharias e Arquitetura e Urbanismo e Geografia', 'Faculty of Engineering, Architecture and Urbanism and Geography'),
                 (', Infra-Estrutura de Transportes', ', Transport Infrastructure')]:
        s = s.replace(a, b)
    return dates(s)

PROJ = [('_Papel:_ Pesquisador Associado', '_Role:_ Associate researcher'), ('_Papel:_ Pesquisador Colaborador', '_Role:_ Collaborating researcher'),
        ('_Papel:_ Responsável', '_Role:_ Principal investigator'), ('_Papel:_ Coordenador', '_Role:_ Coordinator'),
        ('_Papel:_ Investigador Principal', '_Role:_ Principal investigator'), ('_Papel:_ Pesquisador', '_Role:_ Researcher'),
        ('_Papel:_ Docente.', '_Role:_ Lecturer'), ('_Valor:_', '_Amount:_'), ('_Financiador:_', '_Funder:_'), ('_Contratante:_', '_Client:_'),
        ('Processo', 'Grant'), ('Bolsa de Produtividade em Pesquisa', 'Research Productivity Fellowship'), ('Grupos Consolidados de Pesquisa', 'Consolidated Research Groups'),
        ('Auxílio Universal', 'Universal grant'), ('Croácia', 'Croatia'),
        ('Gêmeos digitais prescritivos e IA generativa para cidades com escassez de dados', 'Prescriptive digital twins and generative AI for data-scarce cities'),
        ('Mobilidade Cognitiva em Engenharia de Transportes: IA Generativa e Gêmeos Digitais Prescritivos', 'Cognitive mobility in transportation engineering: generative AI and prescriptive digital twins'),
        ('CCD Sustentabilidade e Inovação em Infraestrutura Rodoviária', 'Science Center for Development on Sustainability and Innovation in Road Infrastructure'),
        ('Reciclagem de Pavimentos como Pilar da Descarbonização — Centros de Ciência para o Desenvolvimento (CCD)', 'Pavement recycling as a pillar of decarbonisation — FAPESP Science Centers for Development (CCD)'),
        ('Inteligência Artificial Recriando Ambientes (IARA)', 'IARA — Artificial Intelligence Recreating Environments'),
        ('Programa de Centros de Pesquisa Aplicada (CEPID)', 'FAPESP Applied Research Centers (CEPID)'),
        ('Repensando a modelagem de tráfego em redes de transportes para a nova geração de cidades inteligentes e conectadas', 'Rethinking traffic modelling in transport networks for the new generation of smart and connected cities'),
        ('Inteligência Artificial: desenvolvimento de ferramentas para mobilidade urbana', 'Artificial intelligence: tools for urban mobility'),
        ('Uma abordagem baseada em grafos para análise espaço-temporal de redes viárias', 'A graph-based approach to the spatio-temporal analysis of road networks'),
        ('Professor Visitante Junior', 'Junior Visiting Professor'),
        ('Método baseado em imagem para detecção de eixos e classificação de caminhões', 'Image-based method for axle detection and truck classification'),
        ('Estudos voltados à promoção da mobilidade urbana sustentável e segura', 'Studies to promote sustainable and safe urban mobility'),
        ('Redesenho e Validação da Rampa de Escape na BR-116 (Via Dutra)', 'Redesign and validation of the truck escape ramp on BR-116 (Via Dutra)'),
        ('Análise do comportamento da frota de caminhões na nova pista descendente da Serra das Araras/RJ', 'Truck fleet behaviour on the new downhill carriageway of Serra das Araras/RJ'),
        ('Avaliação da Rampa de Escape na BR-116 (Via Dutra)', 'Assessment of the truck escape ramp on BR-116 (Via Dutra)'),
        ('Análise da localização de áreas de escape no trecho da Serra das Araras/RJ', 'Location of escape ramps on the Serra das Araras section/RJ'),
        ('Otimização da Localização de Rampas de Escape na BR-376', 'Optimal location of truck escape ramps on BR-376'),
        ('Supervisão de ensaios de homologação na área de escape para caminhões no km 667 da BR-376/PR', 'Supervision of certification tests of the truck escape ramp at km 667 of BR-376/PR'),
        ('Desenvolvimento de estudos e pesquisas em temas de infraestrutura de transportes e regulação', 'Studies and research on transport infrastructure and regulation'),
        ('Convênio de Pesquisa entre ARTESP e USP', 'Research agreement between ARTESP and USP'),
        ('ARTESP (Agência de Transporte do Estado de São Paulo)', 'ARTESP (São Paulo State Transport Agency)'),
        ('Desenvolvimento de um Manual de Capacidade para rodovias paulistas', 'A capacity manual for São Paulo highways'),
        ('Termo de Cooperação Técnico-Científica ARTESP–USP/EESC para adaptação do HCM às condições brasileiras', 'ARTESP–USP/EESC cooperation to adapt the HCM to Brazilian conditions'),
        ('Projeto Cidade que Educa: Conexões Urbanas Interligando Ciência, Mobilidade e Natureza', '"Cidade que Educa" (Educating City): urban connections linking science, mobility and nature'),
        ('Extensão universitária com escolas, poder público e associações de moradores para qualificar espaços públicos urbanos.', 'University outreach with schools, local government and residents’ associations to improve urban public spaces.'),
        ('Curso de Capacitação em Infraestrutura de Transportes e Gestão de Projetos', 'Training course on transport infrastructure and project management'),
        ('Curso de Capacitação em Infraestrutura de Transportes', 'Training course on transport infrastructure'),
        ('Convênio USP–Ministério de Obras Públicas e Comunicações do Paraguai (MOPC).', 'Agreement between USP and the Ministry of Public Works and Communications of Paraguay (MOPC).'),
        ('no Programa de Recursos para Desenvolvimento Tecnológico (RDT) da ANTT', 'ANTT RDT programme')]
def r_proj(s):
    for a, b in PROJ: s = s.replace(a, b)
    return re.sub(r'R\$ ([\d.]+)', lambda m: 'BRL ' + m[1].replace('.', ','), s)

COURSES = [(': Carga horária de disciplinas na graduação por semestre (2014-2026).', ': Undergraduate teaching load per semester (2014–2026).'),(': Carga horária de disciplinas na pós-graduação por ano (2014-2026).', ': Graduate teaching load per year (2015–2026).'),
 ('Estágio Supervisionado em Engenharia Civil', 'Supervised Internship in Civil Engineering'), ('Trabalho de Conclusão de Curso I', 'Final-Year Project I'),
 ('Projeto Final de Curso II', 'Final-Year Project II'), ('Estágio Supervisionado', 'Supervised Internship'), ('Desenho', 'Technical Drawing'),
 ('Aeroportos, Portos e Vias Navegáveis', 'Airports, Ports and Waterways'), ('Fundamentos de Engenharia de Transportes', 'Fundamentals of Transportation Engineering'),
 ('Ferramentas computacionais aplicadas à Engenharia Civil', 'Computational Tools for Civil Engineering'), ('Engenharia de Tráfego e Simulação de Tráfego Rodoviário', 'Traffic Engineering and Highway Traffic Simulation'),
 ('Engenharia de Tráfego', 'Traffic Engineering'), ('Logística e Transportes', 'Logistics and Transport'), ('Transporte Aéreo', 'Air Transport'),
 ('Logística em obras civis', 'Logistics in Civil Construction'), ('atualmente', 'currently'), ('cancelada e criada a', 'replaced by'),
 ('início do oferecimento 2º semestre de 2026', 'first offered in the 2nd semester of 2026'),
 ('Tecnologia dos Transportes', 'Transport Technology'), ('Tópicos Avançados de Engenharia de Tráfego', 'Advanced Topics in Traffic Engineering'),
 ('Estatística Aplicada à Engenharia de Transportes', 'Statistics Applied to Transportation Engineering'),
 ('Análise de Dados Multivariados Aplicados à Engenharia de Transportes', 'Multivariate Data Analysis in Transportation Engineering'),
 ('Pesquisa Bibliográfica para Planejamento e Operação de Sistemas de Transportes', 'Literature Research for Transportation Systems Planning and Operation'),
 ('Laboratório de Análise de Dados com Software Livre R.', 'Data Analysis Laboratory with R.'),
 ('oferecimento cancelado, pois a linguagem R foi incorporada a disciplina STT5900', 'discontinued; R was incorporated into STT5900'),
 ('(1º semestre)', '(1st semester)'), ('(2º semestre)', '(2nd semester)'),
 ('Os códigos e nomes das disciplinas oferecidas e ministradas pelo docente foram:', 'Courses taught (code and title):'),
 ('As disciplinas oferecidas pelo docente na pós-graduação foram:', 'Graduate courses taught:'),
 ('A tabela abaixo resume a carga horária (h/semana) e o oferecimento a cada semestre de 2014 a 2026.', 'The table below summarises the weekly teaching load per semester from 2014 to 2026.'),
 ('A tabela abaixo resume a carga horário semanal em disciplinas da pós-graduação desde o início do credenciamento do docente em 2015 até 2026.', 'The table below summarises the weekly graduate teaching load since accreditation in 2015.'),
 ('|   Sem.    |     Ano     | Disciplinas                           |  h/semana  |', '|   Sem.    |    Year     | Courses                               |  h/week    |'),
 ('|    Ano    | Disciplinas                                          | h/semana  |', '|   Year    | Courses                                              |  h/week   |'),
 ('*Afastamento na Univ. of Melbourne*', '*Leave at the Univ. of Melbourne*'), ('**22 sem.**', '**22 sem.**'),
 ('oferecimentos', 'offerings'), ('disciplinas', 'courses'), ('|    1º     |', '|    1st    |'), ('|    2º     |', '|    2nd    |'),

 ]
def r_courses(s):
    for a, b in COURSES: s = s.replace(a, b)
    return s

SUMMARY = '''
The author has supervised {{orient_total}} researchers at all levels:

- **PhD**: {{dout_total}} in total ({{dout_concl}} completed, {{dout_and}} ongoing)
- **MSc**: {{mest_total}} in total ({{mest_concl}} completed, {{mest_and}} ongoing)
- **Undergraduate research**: {{ic_total}} in total ({{ic_concl}} completed, {{ic_and}} ongoing)
- **Final-year projects**: {{tcc_concl}} completed.

**Main theses and dissertations supervised**

AI and computer vision
: Novel applications of deep learning and large multimodal models (LMMs) for automatic truck axle detection and vehicle classification.

Infrastructure resilience
: Graph-theoretic measures of urban network vulnerability to extreme flood events.

Sustainable mobility
: The impact of e-bikes on spatial equity and job accessibility in metropolitan areas (double-degree PhD with the University of Twente, completed in 2026).

**Alumni placement**

Alumni hold positions at national regulatory agencies (ANTT and ARTESP), leading transportation consultancies, transport companies (LATAM) and the financial sector.

'''
TCC = '''
So far the author has served on {{bancas_tcc}} final-year project committees in Civil Engineering at USP-EESC. The table below summarises them by year.

'''

# ------------------------------------------------------------------ montagem
parts = re.split(r'^(#{1,4} .+)$', PT.split('---', 2)[2], flags=re.M)
out = []
head = '''---
title: André Luiz Barbosa Nunes da Cunha
subtitle: Associate Professor · Transportation Engineering, AI and Intelligent Systems
affiliation: University of São Paulo (USP) · São Carlos School of Engineering (EESC) · Department of Transportation Engineering (STT)
contact: "[alcunha@usp.br](mailto:alcunha@usp.br) · [ORCID](https://orcid.org/0000-0002-0520-0621) · [Lattes](http://lattes.cnpq.br/7996696632908127) · [Google Scholar](https://scholar.google.com.br/citations?user=HI0CQJMAAAAJ)"
doctype: Full CV
footer: A. L. B. N. da Cunha
lang: en-US
---

<!-- Gerado a partir de cv-full_PT.md (traduções em _build/en_sections.py). Títulos de trabalhos ficam no idioma original. -->
'''
out.append(head)
cur_top = None
for i in range(1, len(parts), 2):
    h, body = parts[i], parts[i + 1]
    m = re.match(r'^(#{1,4}) (.+?)(?:\s*\((\d+)\))?\s*$', h)
    lvl, t, n = m.group(1), m.group(2).strip(), m.group(3)
    ten = HEAD.get(t, t)
    out.append(f'{lvl} {ten}' + (f' ({n})' if n else ''))
    if lvl == '#': cur_top = t
    if HAND.get(t):
        body = '\n' + HAND[t].strip('\n') + '\n\n'
    elif t == 'Formação complementar':
        body = r_complementar(body)
    elif t in ('Graduação', 'Pós-graduação'):
        body = r_courses(body)
    elif t == 'Orientações Acadêmicas':
        body = SUMMARY
    elif t in ('Doutorado concluído', 'Mestrado concluído', 'Iniciação Científica', 'Trabalho de Conclusão de Curso',
               'Doutorado em andamento', 'Mestrado em andamento', 'Iniciação Científica em andamento'):
        body = r_orient(body)
    elif t == 'Produção Científica':
        body = '\nAuthors supervised by A. L. Cunha are [underlined]{.underline}.\n\n'
    elif t == 'Repositórios livres':
        body = '\nPreliminary results and work in progress are released as *preprints*; some were later submitted to international journals that accept them, and one was published in *Transportation Research Part D*. Students are also encouraged to release their datasets for benchmarking and dissemination, a common practice in computing that the group has adopted.\n\n'
    elif cur_top == 'Projetos de Pesquisa e Financiamentos':
        body = r_proj(body)
    elif t == 'Bancas de Concursos':
        body = r_concurso(body)
    elif t.startswith('Bancas de Trabalho'):
        tb = body[body.index('|'):]
        tb = tb.replace('|    Ano    | Nº de bancas | Instituições |', '|   Year    | Committees   | Institution  |')
        tb = re.sub(r'^: Participação em bancas.*$', ': Final-year project committees in Civil Engineering (USP-EESC), by year.', tb, flags=re.M)
        body = TCC + tb
    elif cur_top == 'Participação em Bancas':
        body = r_banca(body)
    out.append(body if body.startswith('\n') else '\n' + body)
open('cv-full/cv-full_EN.md', 'w', encoding='utf-8').write('\n'.join(x.rstrip('\n') + '\n' if not x.startswith('#') else x for x in out))
