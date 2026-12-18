#!/usr/bin/env python3
"""18/12/2026: registra os editais oficiais do PC-TO 2026 (Cebraspe) de Delegado e Oficial Investigador.
Fonte: Edital nº 1 – PCTO – Oficial Investigador de Polícia Civil e Edital nº 1 – PCTO – Delegado de Polícia Civil, ambos de 17/12/2026
(PDFs enviados pelo usuário em 18/12/2026; leitura do texto integral).
Grava dados/provas/edital_pcto26.json (quadro, etapas, leis e itens por disciplina) e atualiza dados/editais.json (idempotente).
Só estrutura e referências do edital; nenhuma questão. Uso: python3 -I scripts/atualizar_pcto26_edital.py"""
import json, os, sys
P = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'

PAG_OI = 'http://www.cebraspe.org.br/concursos/pc_to_26_oficial'
PAG_DEL = 'http://www.cebraspe.org.br/concursos/pc_to_26_delegado'

# disciplina do edital -> (código da base, nome no edital, questões, itens de 1º nível no conteúdo programático)
OI_QUADRO = [
    ('LP', 'Língua Portuguesa', 10, 7), ('INF', 'Informática', 17, 12), ('RLM', 'Matemática e raciocínio lógico', 10, 15),
    ('CONT', 'Contabilidade geral', 5, 11), ('EST', 'Estatística', 5, 3), ('DH', 'Direitos Humanos', 5, 6),
    ('REG', 'História e geografia do Tocantins', 4, 13), ('LI', 'Legislação especial (estatuto e Lei Orgânica)', 4, 3),
    ('DA', 'Noções de Direito administrativo', 5, 13), ('DC', 'Noções de Direito constitucional', 5, 10),
    ('DP', 'Noções de Direito penal (inclui as leis penais especiais)', 5, 21), ('DPP', 'Noções de Direito processual penal', 5, 9)]
DEL_QUADRO = [
    ('DP', 'Direito Penal e Legislação Complementar', 25, 44), ('DPP', 'Direito Processual Penal e Legislação Complementar', 15, 40),
    ('DC', 'Direito Constitucional e Legislação Complementar', 8, 24), ('DA', 'Direito Administrativo', 8, 19),
    ('LP', 'Língua Portuguesa', 8, 7), ('CRIM', 'Criminologia', 5, 3), ('DCIV', 'Direito Civil', 5, 7),
    ('INF', 'Noções de Informática', 5, 3), ('REG', 'História e Geografia do Tocantins', 4, 13), ('DEMP', 'Direito Empresarial', 4, 3),
    ('DFT', 'Direito Tributário', 4, 11), ('ML', 'Medicina Legal', 3, 7), ('DAMB', 'Direito Ambiental e Legislação Complementar', 3, 14),
    ('LI', 'Legislação Estadual', 3, 2)]

# (disciplina da base, número, nome, onde está no edital)
OI_LEIS = [
    ('LI', '3.461/2019', 'Estatuto dos Servidores da Polícia Civil do Tocantins', 'Legislação especial, item 1'),
    ('LI', '14.735/2023', 'Lei Orgânica Nacional das Polícias Civis (LONPC)', 'Legislação especial, item 2'),
    ('LI', '4.653/2025', 'Lei estadual de adaptação à LONPC', 'Legislação especial, item 3'),
    ('INF', '12.965/2014', 'Marco Civil da Internet (com o Decreto 8.771/2016)', 'Informática, item 12.1'),
    ('INF', '13.709/2018', 'LGPD (tratamento para segurança pública e investigação penal)', 'Informática, item 12.2'),
    ('INF', '12.737/2012', 'Delitos informáticos', 'Informática, item 12.3'),
    ('INF', 'Decreto 11.491/2023', 'Convenção de Budapeste (crime cibernético)', 'Informática, item 12.4'),
    ('DP', '8.072/1990', 'Crimes hediondos', 'Penal, item 8'),
    ('DP', '7.716/1989', 'Crimes de preconceito de raça ou de cor', 'Penal, item 9'),
    ('DP', '13.869/2019', 'Abuso de autoridade', 'Penal, item 10'),
    ('DP', '9.455/1997', 'Tortura', 'Penal, item 11'),
    ('DP', '8.069/1990', 'Estatuto da Criança e do Adolescente', 'Penal, item 12'),
    ('DP', '12.850/2013', 'Organizações criminosas', 'Penal, item 13'),
    ('DP', '9.503/1997', 'Crimes de trânsito (CTB)', 'Penal, item 14'),
    ('DP', '11.340/2006', 'Maria da Penha', 'Penal, item 15'),
    ('DP', '11.343/2006', 'Lei de Drogas', 'Penal, item 16'),
    ('DP', '14.344/2022', 'Violência doméstica contra a criança e o adolescente (Lei Henry Borel)', 'Penal, item 17'),
    ('DP', '9.605/1998', 'Crimes ambientais', 'Penal, item 18'),
    ('DP', '10.826/2003', 'Estatuto do Desarmamento', 'Penal, item 19'),
    ('DP', '12.852/2013', 'Estatuto da Juventude', 'Penal, item 20'),
    ('DPP', '7.960/1989', 'Prisão temporária', 'Processual penal, item 6'),
    ('DPP', '9.099/1995', 'Juizados Especiais Criminais', 'Processual penal, item 7'),
    ('DPP', '12.830/2013', 'Investigação criminal (delegado de polícia)', 'Processual penal, item 8')]
DEL_LEIS = [
    ('LI', '3.461/2019', 'Estatuto da Polícia Civil do Tocantins', 'Legislação estadual, item 1'),
    ('LI', '2.314/2010', 'Quadro próprio de Delegados de Polícia Civil do Tocantins', 'Legislação estadual, item 2'),
    ('LI', '4.948/2025', 'Quadro de Delegados (alteração)', 'Legislação estadual, item 2'),
    ('DC', '13.675/2018', 'Sistema Único de Segurança Pública (SUSP)', 'Constitucional, legislação complementar 2'),
    ('DC', '12.830/2013', 'Investigação criminal pelo delegado de polícia', 'Constitucional, legislação complementar 3'),
    ('DC', '14.735/2023', 'Lei Orgânica Nacional das Polícias Civis', 'Constitucional, legislação complementar 4'),
    ('DC', '13.964/2019', 'Pacote Anticrime (investigação e garantias)', 'Constitucional, legislação complementar 5'),
    ('DAMB', '9.605/1998', 'Crimes e infrações administrativas ambientais', 'Ambiental, legislação complementar 2'),
    ('DAMB', 'Decreto 6.514/2008', 'Apuração de infrações ambientais', 'Ambiental, legislação complementar 2'),
    ('DP', '8.072/1990', 'Crimes hediondos', 'Penal, legislação complementar 10'),
    ('DP', '7.716/1989', 'Preconceito', 'Penal, legislação complementar 8'),
    ('DP', '8.069/1990', 'ECA', 'Penal, legislação complementar 9'),
    ('DP', '8.078/1990', 'Crimes contra as relações de consumo', 'Penal, legislação complementar 11'),
    ('DP', '8.137/1990', 'Crimes contra a ordem tributária e econômica', 'Penal, legislação complementar 11 e 12'),
    ('DP', '9.099/1995', 'Juizados Especiais Criminais', 'Penal, legislação complementar 13'),
    ('DP', '9.296/1996', 'Interceptação telefônica', 'Penal, legislação complementar 15'),
    ('DP', '9.455/1997', 'Tortura', 'Penal, legislação complementar 16'),
    ('DP', '9.503/1997', 'Crimes de trânsito (CTB)', 'Penal, legislação complementar 17'),
    ('DP', '9.605/1998', 'Crimes ambientais', 'Penal, legislação complementar 18'),
    ('DP', '9.613/1998', 'Lavagem de dinheiro', 'Penal, legislação complementar 20'),
    ('DP', '9.807/1999', 'Proteção a vítimas e testemunhas', 'Penal, legislação complementar 21'),
    ('DP', '10.741/2003', 'Estatuto da Pessoa Idosa', 'Penal, legislação complementar 22'),
    ('DP', '10.826/2003', 'Estatuto do Desarmamento', 'Penal, legislação complementar 23'),
    ('DP', '11.340/2006', 'Maria da Penha', 'Penal, legislação complementar 25'),
    ('DP', '11.343/2006', 'Lei de Drogas (dispositivos penais)', 'Penal, legislação complementar 26'),
    ('DP', '12.850/2013', 'Organizações criminosas', 'Penal, legislação complementar 27'),
    ('DP', '13.260/2016', 'Terrorismo', 'Penal, legislação complementar 30'),
    ('DP', '13.869/2019', 'Abuso de autoridade', 'Penal, legislação complementar 31'),
    ('DP', '14.344/2022', 'Violência doméstica contra a criança e o adolescente', 'Penal, legislação complementar 32'),
    ('DP', '4.737/1965', 'Crimes eleitorais (com 6.091/1974 e 9.504/1997)', 'Penal, legislação complementar 5'),
    ('DP', 'Decreto-Lei 3.688/1941', 'Contravenções penais (com o Decreto-Lei 6.259/1944)', 'Penal, legislação complementar 2'),
    ('DP', '1.521/1951', 'Economia popular', 'Penal, legislação complementar 3'),
    ('DP', '2.889/1956', 'Genocídio', 'Penal, legislação complementar 4'),
    ('DP', '5.553/1968', 'Documentos de identificação pessoal', 'Penal, legislação complementar 6'),
    ('DP', '6.766/1979', 'Parcelamento do solo urbano', 'Penal, legislação complementar 7'),
    ('DP', '9.263/1996', 'Planejamento familiar', 'Penal, legislação complementar 14'),
    ('DP', '9.609/1998', 'Propriedade intelectual (software)', 'Penal, legislação complementar 19'),
    ('DP', '11.101/2005', 'Crimes falimentares', 'Penal, legislação complementar 24'),
    ('DP', '12.984/2014', 'Discriminação de portadores de HIV ou aids', 'Penal, legislação complementar 28'),
    ('DP', '13.146/2015', 'Crimes da Lei Brasileira de Inclusão', 'Penal, legislação complementar 29'),
    ('DP', '14.597/2023', 'Lei Geral do Esporte (crimes)', 'Penal, legislação complementar 33'),
    ('DPP', '7.960/1989', 'Prisão temporária', 'Processual penal, legislação complementar 1'),
    ('DPP', '8.072/1990', 'Crimes hediondos (aspectos processuais)', 'Processual penal, legislação complementar 2'),
    ('DPP', '9.099/1995', 'Juizados Especiais Criminais (aspectos processuais)', 'Processual penal, legislação complementar 3'),
    ('DPP', '9.296/1996', 'Interceptação telefônica, telemática e ambiental', 'Processual penal, legislação complementar 4'),
    ('DPP', '9.613/1998', 'Lavagem de dinheiro (aspectos processuais)', 'Processual penal, legislação complementar 5'),
    ('DPP', '9.807/1999', 'Proteção a vítimas e testemunhas ameaçadas', 'Processual penal, legislação complementar 6'),
    ('DPP', '11.340/2006', 'Maria da Penha (aspectos processuais)', 'Processual penal, legislação complementar 7'),
    ('DPP', '11.343/2006', 'Lei de Drogas (aspectos processuais)', 'Processual penal, legislação complementar 8'),
    ('DPP', '12.037/2009', 'Identificação criminal', 'Processual penal, legislação complementar 9'),
    ('DPP', '12.850/2013', 'Organização criminosa', 'Processual penal, legislação complementar 10'),
    ('DPP', '13.431/2017', 'Criança e adolescente vítima ou testemunha de violência', 'Processual penal, legislação complementar 11'),
    ('DPP', '13.869/2019', 'Abuso de autoridade (aspectos processuais)', 'Processual penal, legislação complementar 12'),
    ('DPP', '13.964/2019', 'Pacote Anticrime (aspectos processuais)', 'Processual penal, legislação complementar 13'),
    ('DPP', '14.344/2022', 'Lei Henry Borel', 'Processual penal, legislação complementar 14')]


def q(cods): return [dict(cod=c, nome=n, q=k, itens=i) for c, n, k, i in cods]
def leis(l): return [dict(disc=d, num=n, nome=nm, item=it) for d, n, nm, it in l]


DADOS = {
    'fonte': 'Editais nº 1 do PC-TO de 17/12/2026 (Cebraspe), PDFs enviados pelo usuário em 18/12/2026',
    'oi': dict(
        id='PCTO26_OI', cargo='Oficial Investigador de Polícia Civil', banca='Cebraspe', pagina=PAG_OI,
        edital='Edital nº 1 – PCTO – Oficial Investigador de Polícia Civil, de 17/12/2026',
        requisitos='Graduação em qualquer área e CNH categoria B', salario=7917.97, taxa=220.0, jornada=40,
        vagas=dict(ampla=226, pcd=33, negros=32, indigenas=16, quilombolas=16, total=323),
        datas=dict(inscricao_inicio='2027-01-11', inscricao_fim='2027-02-01', pagamento='2027-02-26', locais='2027-04-12', prova='2027-04-25',
                   gabarito_preliminar='2027-04-30', resultado_objetiva='2027-05-24'),
        objetiva=dict(questoes=80, pontos=80, alternativas=5, minimo=40, duracao='4h30 (objetiva e discursiva no mesmo turno, manhã)',
                      aprovados=dict(ampla=1130, pcd=165, negros=160, indigenas=80, quilombolas=80)),
        discursiva=dict(pontos=20, minimo=10, formato='uma redação sobre tema do cargo, até 15 linhas'),
        etapas=['Prova objetiva (80 pontos, eliminatória e classificatória)', 'Prova discursiva (20 pontos)', 'Exames médicos', 'Teste de aptidão física',
                'Avaliação psicológica', 'Investigação social', 'Curso de formação (ESPOL/TO)'],
        quadro=q(OI_QUADRO), leis=leis(OI_LEIS)),
    'del': dict(
        id='PCTO26_DEL', cargo='Delegado de Polícia Civil', banca='Cebraspe', pagina=PAG_DEL,
        edital='Edital nº 1 – PCTO – Delegado de Polícia Civil, de 17/12/2026',
        requisitos='Bacharelado em Direito, três anos de atividade jurídica ou policial e CNH categoria B', salario=21901.70, taxa=320.0, jornada=40,
        vagas=dict(ampla=49, pcd=7, negros=7, indigenas=3, quilombolas=3, total=69),
        datas=dict(inscricao_inicio='2027-01-11', inscricao_fim='2027-02-01', pagamento='2027-02-26', locais='2027-04-05', prova='2027-04-18',
                   gabarito_preliminar='2027-04-23', resultado_objetiva='2027-05-19'),
        objetiva=dict(questoes=100, pontos=100, alternativas=5, minimo=50, duracao='5h, turno da manhã',
                      aprovados=dict(ampla=245, pcd=35, negros=35, indigenas=15, quilombolas=15)),
        discursiva=dict(pontos=100, minimo=50, formato='2 questões de até 15 linhas (15 pontos cada) e 1 peça prático-profissional de até 60 linhas (70 pontos); 3h30, turno da tarde',
                        materias='Direito Constitucional, Penal e legislação complementar, Processual Penal e legislação complementar, Administrativo'),
        oral=dict(pontos=10, formato='até 40 minutos, 10 por disciplina: Administrativo, Constitucional, Penal e Processual Penal'), titulos=dict(pontos=25),
        etapas=['Prova objetiva (100 pontos, mínimo 50)', 'Prova discursiva (100 pontos, mínimo 50)', 'Exames médicos', 'Teste de aptidão física', 'Avaliação psicológica',
                'Investigação social', 'Prova oral (10 pontos)', 'Avaliação de títulos (25 pontos)', 'Curso de formação'],
        quadro=q(DEL_QUADRO), leis=leis(DEL_LEIS)),
}
assert sum(x['q'] for x in DADOS['oi']['quadro']) == 80 and sum(x['q'] for x in DADOS['del']['quadro']) == 100
json.dump(DADOS, open(P + 'dados/provas/edital_pcto26.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

# ---------------- editais.json
fn = P + 'dados/editais.json'
E = json.load(open(fn, encoding='utf-8'))
lista = [x for x in E['editais'] if x['id'] not in ('PCTO26', 'PCTO26_DEL', 'PCTO26_OI')]
ant = next(x for x in E['editais'] if x['id'] in ('PCTO26', 'PCTO26_DEL'))
POR = {'LP': 'LP', 'INF': 'INF', 'RLM': 'RLM', 'CONT': 'CONT', 'EST': 'EST', 'DH': 'DH', 'REG': 'REG_LEG', 'LI': 'LI', 'DA': 'DA', 'DC': 'DC', 'DP': 'DP', 'DPP': 'DPP'}


def entrada(k, grupo, painel, obs, disc_map):
    d = DADOS[k]
    return {
        'id': d['id'], 'uf': 'TO', 'orgao': 'PC-TO', 'cargo': d['cargo'], 'grupo_cargo': grupo, 'ano': 2026, 'banca': 'Cebraspe',
        'status': 'edital_publicado',
        'vagas': {'total': d['vagas']['total'], 'imediatas': d['vagas']['total'], 'ampla': d['vagas']['ampla'], 'pcd': d['vagas']['pcd'],
                  'negros': d['vagas']['negros'], 'indigenas': d['vagas']['indigenas'], 'quilombolas': d['vagas']['quilombolas']},
        'salario_inicial': d['salario'], 'taxa': d['taxa'],
        'datas': {'inscricao_inicio': d['datas']['inscricao_inicio'], 'inscricao_fim': d['datas']['inscricao_fim'], 'prova_objetiva': d['datas']['prova'],
                  'prova_discursiva': d['datas']['prova'], 'gabarito_preliminar': d['datas']['gabarito_preliminar']},
        'prova': {'objetiva_questoes': d['objetiva']['questoes'], 'alternativas': 5, 'por_disciplina': {disc_map.get(x['cod'], x['cod']): x['q'] for x in d['quadro']},
                  'discursiva': d['discursiva']['formato'] + f" ({d['discursiva']['pontos']} pontos)"},
        'fonte_oficial': True, 'fontes': [d['pagina']], 'pagina_banca': d['pagina'],
        'observacao': obs, 'ultima_verificacao': '2026-12-18', 'cargos_painel': painel,
        'edital_oficial': {'confirmado': True, 'url': d['pagina'], 'nota': d['edital'] + '. Lido no PDF enviado pelo usuário em 18/12/2026.'},
        'caderno': {'status': 'nao_aplicada', 'url': '', 'nota': f"Prova marcada para {d['datas']['prova'][8:]}/{d['datas']['prova'][5:7]}/{d['datas']['prova'][:4]}."},
        'ressalvas': ['Datas sujeitas a alteração por edital (nota do cronograma). Perito Oficial Criminal: edital não conferido nesta rodada.'],
    }


lista.append(entrada('del', 'delegado', ['delegado'],
    'Edital nº 1 de 17/12/2026 (Cebraspe). Objetiva de 100 questões de múltipla escolha (5 opções, 100 pontos, mínimo 50, 5 h); discursiva de 100 pontos (2 questões e 1 peça); prova oral (10) e títulos (25). 69 vagas, sem cadastro de reserva no edital. Substitui o registro PCTO26 (antes sem banca).',
    {}))
lista.append(entrada('oi', 'investigador_agente', ['oficial_investigador'],
    'Edital nº 1 de 17/12/2026 (Cebraspe). Objetiva de 80 questões de múltipla escolha (5 opções, 80 pontos, mínimo 40, 4h30 com a discursiva); discursiva de 20 pontos (redação de até 15 linhas, mínimo 10). 323 vagas, sem cadastro de reserva no edital. Legislação penal especial está dentro de Direito Penal; "Legislação especial" é o estatuto e a Lei Orgânica.',
    POR))
# posição: logo depois do registro antigo
idx = next(i for i, x in enumerate(E['editais']) if x['id'] in ('PCTO26', 'PCTO26_DEL'))
novos = lista[-2:]; base = lista[:-2]
E['editais'] = base[:idx] + novos + base[idx:]
E['_meta']['verificacao_rodada'] = '2026-12-18'
json.dump(E, open(fn, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('ok', [x['id'] for x in E['editais']][:6])
