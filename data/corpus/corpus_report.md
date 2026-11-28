# F9a: relatório do corpus (gerado por `python -m src.corpus.build clean`)

> Limpeza **só por remoção** (validado: o texto limpo é subsequência do bruto). Nada foi resumido, reescrito ou completado. As regras estão em `data/corpus/corpus_spec.yaml`; o texto bruto em `data/corpus/raw/`, o limpo em `data/corpus/clean/`, o índice em `corpus_index.csv`. **Os autores validam o texto limpo (sobretudo o Manual) antes da F9b.**

| Fonte | Bruto (car. / palavras) | Limpo (car. / palavras) | Mantido |
|---|---|---|---|
| caped | 25062 / 2553 | 9681 / 1329 | 39% |
| dipece | 15096 / 1209 | 1285 / 171 | 9% |
| dipece_canais | 15169 / 1185 | 1830 / 192 | 12% |
| acolhe | 3417 / 354 | 1145 / 176 | 34% |
| acolhe_estudante | 8719 / 1018 | 6501 / 835 | 75% |
| acolhe_ararangua | 29516 / 3760 | 26578 / 3531 | 90% |
| acolhe_urgencia | 16905 / 2125 | 13957 / 1848 | 83% |
| manual_estudante | 22708 / 3095 | 19558 / 2852 | 86% |
| prae_psicologia | 7192 / 707 | 1582 / 201 | 22% |
| prae_atend_indiv | 5672 / 498 | 654 / 81 | 12% |
| prae_bolsa | 5785 / 493 | 922 / 97 | 16% |
| prae_isencao_ru | 5525 / 474 | 415 / 50 | 8% |
| prae_guia_pdf | 94011 / 12270 | 88693 / 11552 | 94% |
| sig | 16135 / 1341 | 2181 / 281 | 14% |

## O que foi removido, por fonte

**caped** — CAPed/CTS – Coordenadoria de Assuntos Pedagógicos (UFSC Araranguá)

- link de banner (imagem «MEI pode prestar serviços»): 1 linhas, 124 caracteres
- cabeçalho, menus e breadcrumbs do site: 243 linhas, 8417 caracteres
- equipe: nomes, cargos e e-mail pessoal de servidores: 22 linhas, 902 caracteres
- documentos importantes (links para códigos de ética) e pesquisa de satisfação do teletrabalho dos servidores (datada, sem relação com apoio ao estudante): 20 linhas, 1720 caracteres
- acesso rápido, portal de atendimento (TI/infraestrutura/servidores) e eventos futuros datados: 139 linhas, 3793 caracteres
- rodapé do site (CMS, última atualização, idiomas, plugin): 10 linhas, 409 caracteres
- emojis/pictogramas decorativos: 0 linhas, 5 caracteres
- linhas só com marcadores vazios («-», «|», «#»): 2 linhas, 2 caracteres

**dipece** — DIPECE/CTS – Divisão de Permanência Estudantil e Combate à Evasão (UFSC Araranguá)

- link de banner (imagem «MEI pode prestar serviços»): 1 linhas, 124 caracteres
- cabeçalho, menus e breadcrumbs do site: 241 linhas, 8350 caracteres
- cartões de navegação «Acesso Rápido:» (Atendimento, Eventos, Outros Canais, Relatórios, Sugestões): 32 linhas, 618 caracteres
- acesso rápido, portal de atendimento, eventos futuros datados, endereços do campus (repetidos; mantidos só em caped) e rodapé do site: 179 linhas, 4714 caracteres
- emojis/pictogramas decorativos: 0 linhas, 2 caracteres

**dipece_canais** — DIPECE/CTS – Outros canais de apoio (UFSC Araranguá)

- link de banner (imagem «MEI pode prestar serviços»): 1 linhas, 124 caracteres
- cabeçalho, menus e breadcrumbs do site: 243 linhas, 8454 caracteres
- acesso rápido, portal de atendimento, eventos futuros datados, endereços do campus e rodapé do site: 179 linhas, 4760 caracteres

**acolhe** — Acolhe UFSC – Promovendo saúde mental na universidade

- links de logótipos do rodapé (SETIC, páginas): 1 linhas, 23 caracteres
- links de logótipos do rodapé (SETIC, páginas): 1 linhas, 25 caracteres
- cabeçalho, menus, links de acesso rápido e breadcrumbs do site: 72 linhas, 1420 caracteres
- links de navegação por perfil (graduação, servidores, educação básica) colados numa linha: 1 linhas, 260 caracteres
- rede social (Instagram): 14 linhas, 391 caracteres
- rodapé do site (CMS, última atualização): 4 linhas, 150 caracteres

**acolhe_estudante** — Acolhe UFSC – Estudantes de Graduação e Pós-Graduação (mapeamento de trabalhos em saúde mental)

- links de logótipos do rodapé (SETIC, páginas): 1 linhas, 23 caracteres
- links de logótipos do rodapé (SETIC, páginas): 1 linhas, 25 caracteres
- cabeçalho, menus, links de acesso rápido e breadcrumbs do site: 79 linhas, 1627 caracteres
- rede social (Instagram) e links do rodapé de navegação: 14 linhas, 391 caracteres
- rodapé do site (CMS, última atualização): 4 linhas, 150 caracteres

**acolhe_ararangua** — Acolhe UFSC – Serviços para Estudantes de Graduação e Pós-Graduação | Araranguá

- links de logótipos do rodapé (SETIC, páginas): 1 linhas, 23 caracteres
- links de logótipos do rodapé (SETIC, páginas): 1 linhas, 25 caracteres
- cabeçalho, menus, links de acesso rápido e breadcrumbs do site: 81 linhas, 1779 caracteres
- nome de pessoa (responsável de um clube) e e-mail pessoal: 1 linhas, 34 caracteres
- e-mail pessoal (rótulo com erro de grafia «E-mial»): 1 linhas, 33 caracteres
- frase-rótulo que ficaria sem endereço após a remoção de e-mails de conta gmail: 0 linhas, 86 caracteres
- e-mails de contas gmail (não institucionais) [bateraaaca@gmail.com, intervencao.perfeccionismo@gmail.com, protocolo.unificado@gmail.com]: 0 linhas, 85 caracteres
- fotografias do campus (apenas links de imagens e legendas) e rede social (Instagram) e links do rodapé de navegação: 28 linhas, 706 caracteres
- rodapé do site (CMS, última atualização): 4 linhas, 150 caracteres
- rótulos «E-mail:» que ficaram sem endereço: 1 linhas, 1 caracteres

**acolhe_urgencia** — Acolhe UFSC – Urgência e Emergência (por campus)

- links de logótipos do rodapé (SETIC, páginas): 1 linhas, 23 caracteres
- links de logótipos do rodapé (SETIC, páginas): 1 linhas, 25 caracteres
- cabeçalho, menus, links de acesso rápido e breadcrumbs do site: 79 linhas, 1611 caracteres
- nomes de diretores e gerentes de hospitais (pessoas), com os e-mails de cargo que acompanham essas linhas: 2 linhas, 94 caracteres
- nomes de diretores e gerentes de hospitais (pessoas): 1 linhas, 41 caracteres
- nomes de diretores e gerentes de hospitais (pessoas): 1 linhas, 74 caracteres
- nomes de diretores e gerentes de hospitais (pessoas): 3 linhas, 173 caracteres
- nomes de diretores e gerentes de hospitais (pessoas): 2 linhas, 122 caracteres
- nomes de diretores e gerentes de hospitais (pessoas): 3 linhas, 230 caracteres
- rede social (Instagram) e links do rodapé de navegação: 14 linhas, 391 caracteres
- rodapé do site (CMS, última atualização): 4 linhas, 150 caracteres

**manual_estudante** — Manual do Estudante – Procedimentos e fluxos acadêmicos da Graduação (PROGRAD/UFSC)

- marcadores «[página N]» inseridos na extração: 18 linhas, 0 caracteres
- cabeçalhos de página do PDF (número + título corrente): 16 linhas, 0 caracteres
- hífens de translineação do PDF (palavra reunida; nada acrescentado): 32 linhas, 32 caracteres
- sumário (índice) do PDF, que repete os títulos das seções: 45 linhas, 1200 caracteres

**prae_psicologia** — PRAE – Setor de Psicologia Educacional (UFSC)

- cabeçalho, menus e breadcrumbs do site: 167 linhas, 4032 caracteres
- atividade datada (roda de conversa com ingressantes 2026/1): 8 linhas, 590 caracteres
- versão em inglês, contatos repetidos em todas as páginas PRAE (mantidos só em prae_bolsa) e rodapé do site: 46 linhas, 983 caracteres
- linhas só com marcadores vazios («-», «|», «#»): 1 linhas, 1 caracteres

**prae_atend_indiv** — PRAE – Atendimento individual (Psicologia Educacional)

- cabeçalho, menus e breadcrumbs do site: 167 linhas, 4035 caracteres
- versão em inglês, contatos repetidos em todas as páginas PRAE (mantidos só em prae_bolsa) e rodapé do site: 46 linhas, 983 caracteres

**prae_bolsa** — PRAE – Bolsa Estudantil UFSC

- links de logótipos do rodapé (SETIC, páginas): 1 linhas, 23 caracteres
- links de logótipos do rodapé (SETIC, páginas): 1 linhas, 25 caracteres
- cabeçalho, menus e breadcrumbs do site: 167 linhas, 4028 caracteres
- edital datado (Edital 04/2023/PRAE): 4 linhas, 108 caracteres
- versão em inglês: 20 linhas, 395 caracteres
- e-mails sem rótulo no bloco «Contatos» do rodapé PRAE (o papel não consta da fonte; só PAI e o telefone do DPE, rotulados, ficam) [dacof.prae@contato.ufsc.br, dgme.prae@contato.ufsc.br, prae@contato.ufsc.br, psicologia.prae@contato.ufsc.br, ru@contato.ufsc.br]: 0 linhas, 120 caracteres
- rodapé do site (CMS, última atualização): 4 linhas, 152 caracteres

**prae_isencao_ru** — PRAE – Isenção do Restaurante Universitário

- cabeçalho, menus e breadcrumbs do site: 167 linhas, 4046 caracteres
- edital datado (Edital nº 05/2023/PRAE), versão em inglês, contatos repetidos em todas as páginas PRAE (mantidos só em prae_bolsa) e rodapé do site: 48 linhas, 1064 caracteres

**prae_guia_pdf** — Guia de Serviços para Estudantes de Graduação da UFSC (PIAPE/PROGRAD, edição 2024)

- marcadores «[página N]» inseridos na extração: 71 linhas, 0 caracteres
- números de página impressos no PDF (linha isolada no fim da página): 66 linhas, 66 caracteres
- sumário do PDF (repete os títulos das seções; p. 4): 38 linhas, 1288 caracteres
- referências bibliográficas (p. 70) e página final vazia (p. 71): 18 linhas, 910 caracteres
- nomes da equipe de organização (servidores; p. 3): 4 linhas, 95 caracteres
- etiquetas laterais de navegação do layout (Canva), com o título de outra seção: «3.1 Serviços Público de Saúde em / Florianópolis»: 38 linhas, 893 caracteres
- etiquetas laterais de navegação do layout: «3.5 Serv / Mulher»: 6 linhas, 48 caracteres
- etiquetas laterais de navegação do layout: «3.3 Atendi / Clínicas-Esc»: 4 linhas, 48 caracteres
- etiqueta lateral de navegação do layout: «5. Bibliotecas» (pp. 19 e 20): 2 linhas, 30 caracteres
- etiqueta lateral de navegação do layout, partida em duas linhas (p. 20): «2.6 Serviços de Atendimento / para Pessoas Lgbtqia+ na UFSC»: 2 linhas, 58 caracteres
- etiqueta lateral de navegação do layout, partida em três linhas (p. 39): «3.5 / Serv / Mulher»: 3 linhas, 16 caracteres
- e-mails de contas de consumo (gmail/outlook) de coletivos, ligas e projetos: não são e-mails institucionais de setor e podem ser pessoais [acontecelgbti@gmail.com, atendimento.adeh@gmail.com, biblioteca.continente@gmail.com, cmdpdfloripa@outlook.com, coletivomaestudantes@gmail.com, coletivooridepsicologia@gmail.com, colnegromagali@gmail.com, contato.arcoiris@gmail.com, cremvfloripa@gmail.com, dietacetogenicahuufsc@gmail.com, emaj.ccj.ufsc@gmail.com, estrelaguiasc@gmail.com, estudosdegenero@gmail.com, fundacaoculturalbadesc@gmail.com, ge.amanhecer@gmail.com, giramundoludico@gmail.com, lancaufsc@gmail.com, lappsilu@gmail.com, nepedielabsfac@gmail.com, nucleodeneuropsiesaude@gmail.com, nurrevi.amadas@gmail.com, psicologia.intercultural@gmail.com]: 0 linhas, 571 caracteres
- e-mail com nome de pessoa (esni.soares@…) [esni.soares@artecultura.inf.br]: 0 linhas, 30 caracteres
- caracteres invisíveis (U+FEFF, U+200B/200D): 0 linhas, 23 caracteres
- rótulos «E-mail:» que ficaram sem endereço: 21 linhas, 21 caracteres

**sig** — Secretarias Integradas do CTS (UFSC Araranguá)

- link de banner (imagem «MEI pode prestar serviços»): 1 linhas, 124 caracteres
- cabeçalho, menus e breadcrumbs do site: 243 linhas, 8407 caracteres
- nome da Coordenadora Acadêmica e portaria de nomeação: 1 linhas, 32 caracteres
- portaria de nomeação: 1 linhas, 87 caracteres
- equipe: nomes e e-mails pessoais de servidores (SID, SIG, SIPG): 26 linhas, 555 caracteres
- acesso rápido, portal de atendimento, eventos futuros datados, endereços do campus e rodapé do site: 179 linhas, 4746 caracteres

## Abrangência por fonte e por seção (PROPOSTA, para validação dos autores)

Valores: `araranguá` | `ufsc-geral` | `florianópolis`; fora dessa lista, só quando nenhum serve: `outro-campus`, `nacional`. Onde a certeza é `a_validar`, é uma proposta, **não** uma decisão. A coluna `abrangencia` de `corpus_index.csv` só tem um valor quando todas as seções têm certeza alta (`misto` se diferem; `a_validar` se há dúvida).

| Fonte | Seção | Proposta | Certeza | Nota |
|---|---|---|---|---|
| caped | CAPed/CTS, atendimento e canais (Araranguá) | araranguá | alta | Setor do CTS, campus Araranguá |
| caped | Plataformas e serviços de acolhimento de saúde mental (CVV, Mapa da Saúde Mental, Pode Falar, MOPS, SAMU 192, bombeiros 193, UPA) | nacional | alta | Decisão dos autores (2026-10-26). Serviços nacionais, não da UFSC nem de Araranguá; fora dos três valores. Proposta: manter e rotular «nacional» |
| caped | Informações acadêmicas em Libras / Coordenação Acadêmica | araranguá | alta | Coordenação Acadêmica do CTS (Bloco B, Araranguá) |
| caped | Endereços e recepção do campus | araranguá | alta | Campus Araranguá |
| dipece | Toda a fonte (DIPECE/CTS) | araranguá | alta | Setor descentralizado no CTS Araranguá; atendimento 08h–12h e 13h–17h |
| dipece_canais | Toda a fonte (canais CTS/Araranguá) | araranguá | alta | Canais do CTS/Araranguá (Orientação Psicológica, Apoio Pedagógico, PIAPE/Ara, Assistência Estudantil CIAE) |
| acolhe | Toda a fonte (página inicial do Acolhe UFSC) | ufsc-geral | alta | Programa institucional da UFSC; contacto cipapp@ |
| acolhe_estudante | Toda a fonte (mapeamento de trabalhos em saúde mental) | ufsc-geral | alta | Texto geral da UFSC; o detalhe por campus está em subpáginas (a de Araranguá não está nas fontes) |
| acolhe_ararangua | Araranguá: Comitê Psicossocial, ambulatório, CVV, urgência, UPA e hospital | araranguá | alta | Emenda E2 (2026-10-26): sem frase que situe o serviço em Florianópolis; mantém araranguá (decisão anterior dos autores). |
| acolhe_ararangua | Psicoterapias (LPCog, Florianópolis) | florianópolis | alta | Emenda E2 (2026-10-26), regra textual: o texto situa o serviço em Florianópolis e não menciona Araranguá. Frase: «Campus Universitário Reitor João David Ferreira Lima, s/nº, bairro Trindade, Florianópolis – SC» |
| acolhe_ararangua | Araranguá: CAPs, UBS e Assistência Estudantil Araranguá | araranguá | alta | Emenda E2 (2026-10-26): sem frase que situe o serviço em Florianópolis; mantém araranguá (decisão anterior dos autores). |
| acolhe_ararangua | Violências: SEAVis e COEMA (Reitoria) | florianópolis | alta | Emenda E2 (2026-10-26), regra textual: o texto situa o serviço em Florianópolis e não menciona Araranguá. Frase: SEAVis «Andar Térreo, Reitoria I, Florianópolis/SC»; COEMA «PROPESQ, terceiro andar, reitoria II. Sem local para atendimento presencial» e «Projetos de Atendimento em Saúde Mental para negros e indígenas em Florianópolis» |
| acolhe_ararangua | Violências: CAEVI/ARA | araranguá | alta | Emenda E2: «UFSC – Campus Araranguá»; mantém araranguá. |
| acolhe_ararangua | Violências: CDGEN (Reitoria) | florianópolis | alta | Emenda E2 (2026-10-26), regra textual: o texto situa o serviço em Florianópolis e não menciona Araranguá. Frase: «Reitoria I, 2º andar, Campus Trindade, UFSC, Florianópolis/SC» |
| acolhe_ararangua | Apoio pedagógico: PIAPE e PAIQ | araranguá | alta | Emenda E2: PIAPE «Campus Araranguá: Bloco B. 2º piso. UFSC Araranguá»; PAIQ «Setor de Assistência Estudantil do campus em que o estudante estiver matriculado» (não situa em Florianópolis); mantém araranguá. |
| acolhe_ararangua | Apoio pedagógico: Monitoria Indígena e Quilombola (PMIQ, Reitoria) | florianópolis | alta | Emenda E2 (2026-10-26), regra textual: o texto situa o serviço em Florianópolis e não menciona Araranguá. Frase: «Sala da Coordenadoria de Avaliação e Apoio Pedagógico – CAAP/PROGRAD, localizada no 2º andar do prédio da Reitoria. UFSC – Campus Florianópolis» |
| acolhe_ararangua | Apoio pedagógico: Setor de Orientação Pedagógica e Psicologia Educacional (Araranguá) | araranguá | alta | Emenda E2: «Rod. Gov. Jorge Lacerda, 3201, Jardim das Avenidas – Araranguá-SC»; mantém araranguá. |
| acolhe_ararangua | Apoio pedagógico: Monitoria MONI (Reitoria) | florianópolis | alta | Emenda E2 (2026-10-26), regra textual: o texto situa o serviço em Florianópolis e não menciona Araranguá. Frase: «Sala da Coordenadoria de Avaliação e Apoio Pedagógico – CAAP/PROGRAD, localizada no 2º andar do prédio da Reitoria» e «UFSC – Campus Florianópolis». O serviço funciona por sistema online (MONI); a regra textual é aplicada mesmo assim. |
| acolhe_ararangua | Apoio pedagógico: CIAE (Araranguá) | araranguá | alta | Emenda E2: «Site: CIAE (https://apoioaoestudante.ararangua.ufsc.br/)»; não situa em Florianópolis; mantém araranguá. |
| acolhe_ararangua | Acessibilidade: CAE (Trindade) | florianópolis | alta | Emenda E2 (2026-10-26), regra textual: o texto situa o serviço em Florianópolis e não menciona Araranguá. Frase: «Campus Universitário Reitor João David Ferreira Lima … Trindade – Florianópolis … PROAFE – Reitoria» |
| acolhe_ararangua | Araranguá: arte, esporte | araranguá | alta | Emenda E2: «UFSC Campus Araranguá», «Biblioteca do Sesc Araranguá»; mantém araranguá. |
| acolhe_ararangua | Rodas de conversas: Entre-laços e Refletindo Masculinidades (CDGEN, Trindade) | florianópolis | alta | Emenda E2 (2026-10-26), regra textual: o texto situa o serviço em Florianópolis e não menciona Araranguá. Frase: «Campus Reitor João David Ferreira Lima – Bairro Trindade Florianópolis – Santa Catarina – Brasil» |
| acolhe_ararangua | Araranguá: coletivos, convivência e contatos | araranguá | alta | Emenda E2 (2026-10-26): sem frase que situe o serviço em Florianópolis; mantém araranguá (decisão anterior dos autores). |
| acolhe_urgencia | Araranguá (UPA Araranguá, Hospital Regional Deputado Afonso Guizzo) | araranguá | alta | Contactos e endereços de Araranguá |
| acolhe_urgencia | Blumenau | outro-campus | alta | Decisão dos autores (2026-10-26). Outro campus; fora dos três valores. Proposta: manter e rotular outro-campus (ou remover) |
| acolhe_urgencia | Curitibanos | outro-campus | alta | Decisão dos autores (2026-10-26). Outro campus; idem |
| acolhe_urgencia | Florianópolis (HU, CAPS, UPAs, hospitais, policlínicas) | florianópolis | alta | Rede de urgência de Florianópolis; secção longa (cerca de 60% do texto) |
| acolhe_urgencia | Joinville | outro-campus | alta | Decisão dos autores (2026-10-26). Outro campus; idem |
| manual_estudante | Toda a fonte (Manual do Estudante, RN 227/2026/CUn) | ufsc-geral | alta | Resolução do CUn, vale para toda a graduação da UFSC; redigido pela PROGRAD (Florianópolis) |
| prae_psicologia | Toda a fonte (Setor de Psicologia Educacional) | florianópolis | alta | Decisão dos autores (2026-10-26). «Local: Reitoria» (Florianópolis); atende «estudantes de graduação da UFSC». Não diz se atende Araranguá: proposta florianópolis, mas pode ser ufsc-geral |
| prae_atend_indiv | Toda a fonte (atendimento individual) | florianópolis | alta | Decisão dos autores (2026-10-26). Mesmo setor (Reitoria); agendamento por e-mail; não diz se atende Araranguá: proposta florianópolis, mas pode ser ufsc-geral |
| prae_bolsa | Toda a fonte (Bolsa Estudantil UFSC, contactos PRAE) | ufsc-geral | alta | Decisão dos autores (2026-10-26). Programa institucional (RN 32/CUn/2013) para estudantes de graduação; contactos da PRAE em Florianópolis. Proposta ufsc-geral |
| prae_isencao_ru | Toda a fonte (isenção do RU) | ufsc-geral | alta | Decisão dos autores (2026-10-26). Benefício institucional com cadastro socioeconómico; o RU é um espaço físico (a fonte não diz em que campi). Proposta ufsc-geral |
| prae_guia_pdf | Capa, apresentação (guia dirigido ao campus Florianópolis) | florianópolis | alta | A apresentação diz que o guia é para estudantes do campus de Florianópolis |
| prae_guia_pdf | 1.1 Matrícula na UFSC, calouros e não calouros (p. 6) | ufsc-geral | alta | Decisão dos autores (2026-10-26). Sistemas e regras gerais da UFSC; o regime de créditos (13 a 30) pode não coincidir com o Manual 2026 |
| prae_guia_pdf | 1.1 Como realizar matrícula: regime de créditos 13 a 30 por semestre (pp. 6–7) | ufsc-geral | alta | Decisão dos autores (2026-10-26): fora do índice (o Manual 2026 não confirma o regime e o guia é de 2024). Marcação de índice; o texto limpo não é alterado |
| prae_guia_pdf | 1.2–1.4 CAGR, idUFSC, Moodle (pp. 7–10) | ufsc-geral | alta | Sistemas gerais da UFSC. Decisão dos autores (2026-10-26) |
| prae_guia_pdf | 1.5–1.7 Restaurante Universitário, Biblioteca Central, bibliotecas setoriais (pp. 11–15) | florianópolis | alta | Decisão dos autores (2026-10-26). RU Trindade e Biblioteca Central são de Florianópolis; a lista de setoriais inclui BSARA (Araranguá) |
| prae_guia_pdf | 2. PRAE, PIAPE, Monitoria (pp. 16–18) | ufsc-geral | alta | Decisão dos autores (2026-10-26). Programas institucionais; endereços e telefones são da Reitoria (Florianópolis). O PIAPE diz estar «disponível nos cinco campi» |
| prae_guia_pdf | 2.1–2.3 Saúde, atividade física e atendimento psicológico na UFSC (HU, clínicas, CDS, SAPSI) (pp. 19–23) | florianópolis | alta | Serviços situados no campus Florianópolis |
| prae_guia_pdf | 2.4–2.7 PROAFE (mulheres, deficiência, LGBTQIA+, pessoas pretas ou indígenas) (pp. 24–28) | ufsc-geral | alta | Decisão dos autores (2026-10-26). Pró-Reitoria institucional; coletivos e institutos citados são de Florianópolis |
| prae_guia_pdf | 3. Serviços de assistência, saúde e psicologia em Florianópolis (pp. 29–54) | florianópolis | alta | Rede do município de Florianópolis (CAPS, UPA, CRAS, clínicas-escola, ONGs) |
| prae_guia_pdf | 4–5 Cultura, arte e bibliotecas (pp. 55–63) | florianópolis | alta | Equipamentos de Florianópolis (4.1 inclui projetos da UFSC) |
| prae_guia_pdf | 6–8 Estágio, emprego, transporte (pp. 64–68) | florianópolis | alta | Decisão dos autores (2026-10-26). O Portal de Estágios da UFSC (6.1) é institucional; CIEE, CENET, SINE e passe estudantil são de Florianópolis |
| prae_guia_pdf | 9. Outras ações na UFSC (p. 69) | ufsc-geral | alta | Decisão dos autores (2026-10-26). Mistura: Nair e Emaj (Florianópolis) com Classificados, Periódicos e Repositório (institucionais) |
| sig | Toda a fonte (Secretarias Integradas CTS) | araranguá | alta | Bloco B, 2º andar, Araranguá |

## Dúvidas e lacunas (para os autores)

- **caped:** O texto de «Agendar atendimento» tem o link do formulário (Google Forms) com um parâmetro `ouid` na URL; mantido como na fonte.
- **caped:** A seção «Informações acadêmicas em Libras» lista títulos de vídeos (matrícula, trancamento…); mantida porque traz o contacto da Coordenação Acadêmica.
- **caped:** Mantidos os endereços e a recepção do campus (rodapé repetido em todas as páginas ara.ufsc.br): só nesta fonte.
- **dipece:** Os cartões «Atendimento» e «Eventos» apontam para subpáginas que não fazem parte das 11 fontes; o texto de agendamento da DIPECE não está no corpus.
- **dipece_canais:** O HTML descarregado lista só 4 canais (Orientação Psicológica, Apoio Pedagógico, PIAPE/Ara, Assistência Estudantil), embora o texto introdutório fale de canais por necessidade (saúde, acessibilidade, apoio psicológico…). Pode haver conteúdo carregado dinamicamente que o descarregamento não vê: se os autores virem mais canais no navegador, colar o texto.
- **acolhe:** O e-mail `cipapp@contato.ufsc.br` aparece sem rótulo, sob «Contatos» da página do Acolhe UFSC; mantido porque o papel decorre da página (contacto do Acolhe). O significado da sigla não consta da fonte: os autores confirmam.
- **acolhe:** A página inicial só traz o acolhimento em termos gerais; o guia de crise, a urgência/emergência e os serviços por perfil estão em subpáginas que NÃO fazem parte das 11 fontes.
- **acolhe_estudante:** Remete, por campus, para subpáginas com os trabalhos disponíveis. O link de Araranguá (`http://saudementalcomunidadeufsc.paginas.ufsc.br/o-que-e-o-acolheufsc/estudante/servicos-estudantes-ararangua/`) NÃO está entre as fontes: é a página mais relevante para o campus.
- **acolhe_estudante:** O e-mail `cipapp@contato.ufsc.br` aparece sem rótulo sob «Contatos»; mantido porque o papel decorre da página.
- **acolhe_ararangua:** O URL indicado pelos autores (`https://acolhe.ufsc.br/acolhe/estudante/servicos-estudantes-ararangua/`) redireciona (HTTP 200 no final) para o URL registado acima, que é o usado como `url`.
- **acolhe_ararangua:** A página mistura serviços locais com serviços sediados em Florianópolis que se declaram para «todos os campi» (SEAVis, COEMA, CDGEN, CAE; PMIQ e MONI no Reitoria; duas psicoterapias em grupo online no LPCog/Florianópolis, «qualquer campi»). Por decisão dos autores a fonte inteira é `araranguá`; os autores podem pedir a divisão em seções (as de Florianópolis ficariam fora do índice primário).
- **acolhe_ararangua:** Lista UBS/CAPS/UPA/hospital de Araranguá (telefones e endereços do município): mantida.
- **acolhe_ararangua:** Removidos: o nome do responsável do Clube dos Idiomas e três e-mails de contas gmail (clube e dois de psicoterapia); mantidos os de domínio contato.ufsc.br e o `cipapp@` do rodapé.
- **acolhe_ararangua:** Entradas de lazer e esporte (atléticas, bateria, cheerleading, clube do livro) mantidas: a limpeza só remove; a relevância para o RAG será medida na F9b.
- **acolhe_urgencia:** Página extensa e por campus: Araranguá ocupa 14 linhas; Florianópolis, Blumenau, Curitibanos e Joinville o resto. As seções de outros campi estão rotuladas `outro-campus` (a validar).
- **acolhe_urgencia:** Removidas as linhas «Diretor/Diretora/Gerente…» com nomes de pessoas; ficam os contactos dos hospitais.
- **manual_estudante:** O PDF descarregado tem 18 páginas (esperado ~16): capa, 2 de sumário (numeradas 1–2), 14 de conteúdo (numeradas 3–16) e contracapa; as 17 seções numeradas estão presentes e o texto não perdeu estrutura visível. O URL pedido era http://; o servidor redireciona para https://.
- **manual_estudante:** A tabela «Quem devo procurar?» e os «Fluxo» com setas foram extraídos com `pdftotext -layout`; as colunas ficam separadas por espaços.
- **prae_psicologia:** O setor atende na Reitoria (Florianópolis, «Local: Reitoria»); a fonte não diz se atende o campus Araranguá.
- **prae_psicologia:** Os itens de «Acesso Rápido» (agendar, ações coletivas, cartilha, serviços gratuitos) são links para páginas que não fazem parte das 11 fontes.
- **prae_bolsa:** Mantido aqui, e só aqui, o bloco «Contatos» do rodapé PRAE, mas SEM os cinco e-mails (prae@, psicologia.prae@, dgme.prae@, ru@, dacof.prae@): vinham sem rótulo e o papel de cada um não consta da fonte. Ficam o PAI e o telefone do DPE, que são rotulados.
- **prae_bolsa:** Este texto não traz valores nem critérios da bolsa (só remete ao edital vigente e ao DPE).
- **prae_guia_pdf:** O PDF (Canva, 71 páginas, criado em 13/11/2024) declara-se «2024» e dirigido ao campus de Florianópolis; a maior parte descreve serviços de Florianópolis (UFSC e município) e fica rotulada em `abrangencia.csv`. Os telefones e e-mails dos serviços externos podem estar desatualizados (edição de 2024).
- **prae_guia_pdf:** O layout Canva deixa etiquetas laterais de navegação misturadas com o texto (removidas por regras de página, listadas em `limpeza`) e texto sobreposto no cabeçalho da p. 23 («Psicológico na na UFSC»), que NÃO foi corrigido (só remoção).
- **prae_guia_pdf:** Removidos os e-mails de contas gmail/outlook (decisão minha por precaução, reversível em `corpus_spec.yaml`): podem ser de pessoas.
- **prae_guia_pdf:** Em alguns blocos a ordem das linhas ficou trocada pela sobreposição do layout (p. ex. o «Site:» da dieta cetogênica, p. 20); não se reordenou.
- **sig:** Removido o nome da Coordenadora Acadêmica (nome de servidora); ficam o cargo e o e-mail institucional do setor.
