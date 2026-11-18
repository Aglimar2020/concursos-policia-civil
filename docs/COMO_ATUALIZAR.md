# Como atualizar a base

Documentos do projeto: `metodologia.md` (como os números são calculados), `lacunas.md` (o que falta), `historico.md` (etapas e decisões), `backtest.md` (teste de acerto), `provas_cebraspe_links.md` (links oficiais).

## 1. Depois de uma prova (exemplo: PC-MA Delegado, 01/11/2026)

1. Baixe do site da banca o **caderno de prova** e o **gabarito** (preliminar ou definitivo).
2. Coloque os PDFs em `entrada/` (só para você guardar; eles não entram na base).
3. Peça ao Claude: **"inclua o caderno do PC-MA Delegado"**, informando a pasta ou anexando o PDF. O Claude lê o caderno, classifica cada questão por disciplina e assunto, confere com o gabarito e roda o script abaixo. O Claude **não grava enunciados**, só a classificação e o gabarito.
4. Se preferir fazer à mão: copie `entrada/modelo_questoes.csv`, preencha uma linha por questão e rode:

```
py -3 -X utf8 -I scripts/adicionar_caderno.py entrada/pcma26_delegado.csv `
  --prova-id PCMA26_DEL --banca Cebraspe --uf MA --ano 2026 `
  --cargo Delegado --grupo-cargo delegado --nome "PC-MA – Delegado de Polícia Civil" `
  --total 100 --url-caderno <link> --url-gabarito <link> `
  --gabarito-situacao preliminar --edital-id PCMA26_DEL
```

(No PowerShell, a continuação de linha é a crase `` ` ``; no cmd, `^`; no Git Bash, Linux ou macOS, `\`.)

**Comando Python no Windows:** use `py -3 -X utf8 -I` (ou `python -X utf8 -I`). Evite `python3`: neste computador ele aponta para o atalho da Microsoft Store. O `-X utf8` evita erro de acentuação ao redirecionar a saída; o `-I` isola o script de variáveis e pacotes do ambiente. Rode sempre da raiz do projeto.

O script valida o arquivo, troca as linhas daquela prova (pode rodar de novo quando sair o gabarito definitivo), refaz a estrutura por disciplina, marca o caderno como "confirmado" no painel e regera o painel de editais.

Para os radares, o planejador e o teste de acerto refletirem a nova prova, rode **nesta ordem**:

```
py -3 -X utf8 -I scripts/baixar_provas.py        # PDFs oficiais (a prova precisa ter os links em provas.json)
py -3 -X utf8 -I scripts/mapear_paginas.py       # "p. N" de cada questão
py -3 -X utf8 -I scripts/construir_cenarios.py   # cenários (previsão, hipótese, presença)
py -3 -X utf8 -I scripts/gerar_radar.py          # radares do PC-TO + página inicial
py -3 -X utf8 -I scripts/gerar_planejador.py     # planejador (lê os radares)
py -3 -X utf8 -I scripts/gerar_radar_multibanca.py  # radares antigos com seletor por estado
py -3 -X utf8 -I scripts/espelhar_drive.py       # cópia dos PDFs no Drive
py -3 -X utf8 -I scripts/backtest.py             # opcional: refaz docs/backtest.md
py -3 -X utf8 -I scripts/testes.py
```

`gerar_radar.py` gera os radares do PC-TO 2026 (seções 10.1 e 10.2): `paineis/radar_pcto_delegado.html` e `paineis/radar_pcto_oi.html`. Para um só: `gerar_radar.py delegado` ou `gerar_radar.py oi`. Os cálculos de assuntos (índice, estrelas, Pareto, recortes), comparativo FGV × Cebraspe, intervalos e selo ficam em `scripts/motor_radar.py`, o mesmo código para os dois cargos; o layout em `scripts/radar_pcto_modelo.html` (base: `paineis/modelo/`, os radares publicados em 22/10/2026).

`gerar_radar_multibanca.py` gera os radares antigos com seletor por estado (`radar_delegado_multibanca.html` e `radar_oficial_investigador_multibanca.html`). Para um só: `delegado` ou `oficial_investigador`.

`construir_cenarios.py` lê as estruturas de edital em `dados/editais.json` e as provas do Radar FGV. Quando uma banca nova ganhar provas aplicadas com divisão por disciplina (por exemplo, o Cebraspe com o PC-MA), peça ao Claude para transformar esse perfil em cenário próprio.

## 2. Quando um edital sair ou mudar

Peça: **"atualize o painel de editais"**. O Claude confere o site da banca e as notícias, ajusta `dados/editais.json` e roda `py -3 -X utf8 -I scripts/gerar_painel_editais.py`.
Ao editar à mão, mantenha os campos `edital_oficial.confirmado`, `caderno.status` e `ressalvas`.

## 3. Significado dos selos

| Campo | Valores |
|---|---|
| `edital_oficial.confirmado` | `true` só se o edital foi aberto no site da banca ou do órgão. |
| `caderno.status` | `nao_aplicada`, `aplicada_nao_confirmado`, `disponivel_confirmado` |

## 4. Regras

- Prova marcada como "gabarito preliminar" deve ser reprocessada quando sair o definitivo.
- Colunas de cada questão (seção 9.1): `gabarito_situacao` = `definitivo`, `preliminar` ou `oficial` (publicado sem indicação de definitivo); `status` = `normal` ou `anulada`; `obs` = nota de classificação, se houver.
- Questão anulada: gabarito `X` e `status` = `anulada`. Ela continua contando no total e na disciplina da prova; sai só da conferência de gabarito.
- `provas.json` traz `ano_prova` (aplicação, usado na recência), `ano_edital` (com `ano_edital_fonte`; vazio = lacuna) e `formato` (`ce`, `mc5` ou `mc4`, inferido das letras do gabarito quando não informado com `--formato`).
- Nada de enunciados nem textos de prova na base.

## 5. Travas de segurança (18/11/2026)

- `entrada/<prova>.csv` é sempre igual ao que está em `dados/provas/questoes.csv`. Ao reclassificar uma prova direto na base (ex.: `reclassificar_oi_cebraspe.py`), regenere o CSV de entrada correspondente; senão, rodar `adicionar_caderno.py` com o CSV antigo desfaz a reclassificação.
- `adicionar_caderno.py` troca as linhas da prova no mesmo lugar do arquivo e preserva os campos que já existiam em `provas.json` (observação, `peso_no_radar`, `uso`, links não informados). Peso de cargo por banca: escrivão do Cebraspe = 1,0.
- `normalizar.py` recusa rodar se a base tiver provas que não vêm de `dados/brutos/` (as do Cebraspe), porque as apagaria.
- `scripts/rodadas/`: scripts históricos de verificação de editais. Recusam rodar sem `--forcar`, porque regravariam `editais.json` com os dados daquele dia.
- Todos os scripts gravam JSON e HTML com fim de linha LF, também no Windows.

## 5a. Biblioteca de provas (E10, 18/11/2026)

```
py -3 -X utf8 -I scripts/baixar_provas.py          # baixa o que falta (só domínios oficiais); --simular lista sem baixar
py -3 -X utf8 -I scripts/mapear_paginas.py         # página de cada questão -> dados/provas/paginas.csv
py -3 -X utf8 -I scripts/verificar_links.py        # testa os links (tamanho); --hash compara o conteúdo
py -3 -X utf8 -I scripts/espelhar_drive.py         # copia provas/ para G:/Meu Drive/concursos-policia-civil/provas
py -3 -X utf8 -I scripts/gerar_radar.py delegado   # e oi: radares com "p. N", Drive e situação dos links
py -3 -X utf8 -I scripts/testes.py
```

- Prova nova: preencha `url_caderno`/`url_gabarito` (ou `partes[]`, se o caderno vier em partes) antes de baixar. Se `mapear_paginas.py` não achar todas as questões de uma parte, a parte fica sem página e aparece como LACUNA; se ida e volta divergirem, aparece AVISO: confira à mão e registre em `config/biblioteca.json` → `mapeamento.divergencias_conferidas`.
- `verificar_links.py` acusando `mudou_tamanho`: apague o PDF local, rode `baixar_provas.py`, `mapear_paginas.py` e os geradores (a paginação pode ter mudado).
- A pasta do Drive é privada; nunca compartilhe (cadernos são material da banca). O Drive para computador precisa estar aberto.

## 5b. Radares, página inicial e filtros (E11)

- `py -3 -X utf8 -I scripts/gerar_radar.py` gera os dois radares e a página inicial `paineis/index.html` (abra por ela).
- Link direto com filtros: `radar_pcto_delegado.html#disciplina=DP&faixa=A&nucleo=1` (chaves: cenario, banca, faixa, disciplina, nucleo, prioridade, prova, assunto, busca, pareto, vinculo).
- `scripts/testes.py` roda os testes dos filtros no Chrome sem janela; com Chrome em outro lugar, defina a variável `CHROME` com o caminho.

## 5c. Planejador (E12)

```
py -3 -X utf8 -I scripts/gerar_radar.py         # primeiro os radares (o planejador lê os dados deles)
py -3 -X utf8 -I scripts/gerar_planejador.py    # paineis/planejador.html + materiais/indice.json
```

- Materiais: guarde em `materiais/<código da disciplina>/<assunto como aparece no radar>/` (ex.: `materiais/DP/Crimes contra a pessoa/`), rode `gerar_planejador.py` e use “Importar materiais” na página com `materiais/indice.json`.
- O progresso fica no navegador; faça “Exportar progresso” de vez em quando (backup) e “Importar progresso” para levar a outro navegador.
- Quando o edital sair: troque a data da prova na página; o cenário oficial entra pelos radares (seção 13) e o planejador recalcula ao ser gerado de novo.

## 5d. Publicar como artefato

```
py -3 -X utf8 -I scripts/publicar_artefatos.py   # monta paineis/publico/ (sem Drive nem dados pessoais)
```

Depois peça ao Claude: "republique os radares e o planejador" (mesmo link: https://claude.ai/artifact/HUzFiVU2iz5tCA1ppFVmbR). Rode antes `construir_cenarios.py`, `gerar_radar.py`, `gerar_planejador.py` e `testes.py`. No artefato, o .ics e o JSON de progresso aparecem como texto para copiar (downloads são bloqueados lá); filtros por `#hash` entre páginas podem não passar no visualizador.

## 6. Parâmetros do modelo (config/)

Nenhum número do modelo fica no código. Para mudar um critério (sempre com autorização registrada na seção 16 do CLAUDE.md), edite:

| Arquivo | O que define |
|---|---|
| `config/recencia.json` | peso de recência por banca e ano de aplicação da prova (ano ausente = erro) |
| `config/pesos_cargo.json` | peso por grupo de cargo, com exceções por banca |
| `config/faixas.json` | faixas A/B, suavização, mistura de edital, cortes de Pareto, estrelas, selo de confiança |
| `config/cenarios_delegado.json`, `config/cenarios_oi.json` | provas do Cebraspe de cada cenário, regra da previsão, hipótese do PC-TO |
| `config/taxonomia.json` | vocabulário único de subtemas por disciplina, sinônimos e exceções de estrutura; `adicionar_caderno.py` avisa subtema fora dela |
| `config/filtros.json` | filtros vinculados (seção 10.4): vínculo por painel, matriz aba × filtro, estado inicial |
| `config/planejador.json` | horas padrão, blocos, divisão teoria/questões/revisão, revisões espaçadas, simulados, reserva da discursiva, reforço de assunto fraco |
| `config/biblioteca.json` | domínios oficiais aceitos, pasta local e do Drive, padrões e teto do mapeamento de páginas |
| `config/tema.json` | identidade visual: cores (escala do mapa de calor usada pelo radar do PC-TO); fontes na pilha de reserva |

Depois de editar, rode `construir_cenarios.py`, `gerar_radar.py`, `gerar_planejador.py`, `gerar_radar_multibanca.py`, `gerar_pcto_cebraspe.py`, `backtest.py` (se mudou mistura ou recência) e `testes.py`.
