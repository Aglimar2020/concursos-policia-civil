---
name: Concursos Polícia Civil (PC-TO 2026)
description: Plataforma de inteligência de provas, planejamento de estudos e caderno de questões para concursos da Polícia Civil do Tocantins.
colors:
  canvas-light: "#F4F6F9"
  surface-light: "#FFFFFF"
  ink-light: "#0F1B2D"
  muted-light: "#52637A"
  line-light: "#DCE3EC"
  chip-light: "#EEF2F7"
  navy-primary: "#1E3A5F"
  amber-accent: "#C27803"
  teal-good: "#0F766E"
  crimson-warn: "#B91C1C"
  fgv-violet: "#5B4B8A"
  cebraspe-magenta: "#9D174D"
  canvas-dark: "#0B1220"
  surface-dark: "#121C2E"
  ink-dark: "#E6EDF7"
  muted-dark: "#94A3B8"
  line-dark: "#22304A"
  chip-dark: "#1B2840"
  blue-dark-primary: "#60A5FA"
  amber-dark-accent: "#F59E0B"
  teal-dark-good: "#2DD4BF"
typography:
  display:
    fontFamily: "\"Inter\", -apple-system, BlinkMacSystemFont, \"Segoe UI\", Roboto, sans-serif"
    fontSize: "2rem"
    fontWeight: 600
    lineHeight: 1.2
    letterSpacing: "-0.015em"
  heading:
    fontFamily: "\"Inter\", -apple-system, BlinkMacSystemFont, \"Segoe UI\", Roboto, sans-serif"
    fontSize: "1.25rem"
    fontWeight: 600
    lineHeight: 1.3
    letterSpacing: "-0.01em"
  body:
    fontFamily: "\"Inter\", -apple-system, BlinkMacSystemFont, \"Segoe UI\", Roboto, sans-serif"
    fontSize: "0.9375rem"
    fontWeight: 400
    lineHeight: 1.45
  mono:
    fontFamily: "\"JetBrains Mono\", \"Fira Code\", ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"
    fontSize: "0.75rem"
    fontWeight: 500
    letterSpacing: "0.02em"
rounded:
  sm: "4px"
  md: "8px"
  lg: "12px"
  pill: "999px"
spacing:
  xs: "4px"
  sm: "8px"
  md: "12px"
  lg: "16px"
  xl: "20px"
  2xl: "24px"
components:
  panel:
    backgroundColor: "{colors.surface-light}"
    rounded: "{rounded.lg}"
    padding: "20px"
  button-pill:
    backgroundColor: "{colors.surface-light}"
    textColor: "{colors.ink-light}"
    rounded: "{rounded.pill}"
    padding: "5px 12px"
  button-primary:
    backgroundColor: "{colors.ink-light}"
    textColor: "{colors.surface-light}"
    rounded: "{rounded.pill}"
    padding: "5px 12px"
  input-field:
    backgroundColor: "{colors.surface-light}"
    textColor: "{colors.ink-light}"
    rounded: "{rounded.md}"
    padding: "8px 12px"
---

# Design System: Concursos Polícia Civil (PC-TO 2026)

## Overview
**Creative North Star: "O Dossiê Tático"**

A interface do projeto atende concurseiros e professores em sessões longas de análise de editais, planejamento semanal e resolução cronometrada de questões. A estética combina sobriedade institucional (azul-marinho e ardósia) com marcadores funcionais de alta legibilidade (âmbar para atenção/seleção, verde-azulado para conclusão/progresso), evitando qualquer poluição visual que cause fadiga ocular.

**Key Characteristics:**
- **Zero dependência de CDN:** todas as fontes usam pilhas locais/sistema (`Inter` e `JetBrains Mono` com fallback nativo), garantindo funcionamento 100% offline nos painéis HTML autossuficientes.
- **Modo claro e escuro nativos:** suporte simultâneo a `prefers-color-scheme: dark` e alternância manual via `data-theme="dark" | "light"`.
- **Cor com função:** cores semânticas e a paleta das 28 disciplinas (`DISC_ESTILO`) identificam áreas do direito, fases (`TEORIA`, `QUESTÕES`, `REVISÃO`, `SIMULADO`, `DISCURSIVA`) e bancas (`Cebraspe` vs. `FGV`), nunca decoração gratuita.

## Colors
Paleta fria e neutra nas superfícies (papel técnico e ardósia noturna), reservando saturação para ações primárias, alertas e blocos de estudo.

### Primary & Accent
- **Navy Primary (`#1E3A5F` / dark `#60A5FA`):** blocos de `TEORIA`, ações estruturais e faixa A de prioridade.
- **Amber Accent (`#C27803` / dark `#F59E0B`):** blocos de `QUESTÕES`, seleção ativa, foco de teclado e borda de destaque do estudo diário.
- **Teal Good (`#0F766E` / dark `#2DD4BF`):** blocos de `REVISÃO`, metas concluídas, sincronização em nuvem e identidade PC-TO.

### Semantic & Domain
- **Crimson Warn (`#B91C1C` / dark `#F87171`):** alertas de atraso, erros em questões e reforço abaixo de 70%.
- **FGV Violet (`#5B4B8A` / dark `#A78BFA`)** e **Cebraspe Magenta (`#9D174D` / dark `#F472B6`):** identificação exclusiva das bancas e simulados.

### Neutral
- **Claro:** canvas `#F4F6F9`, painéis `#FFFFFF`, texto principal `#0F1B2D`, texto secundário `#52637A`, bordas `#DCE3EC`, fundos suaves `#EEF2F7`.
- **Escuro:** canvas `#0B1220`, painéis `#121C2E`, texto principal `#E6EDF7`, texto secundário `#94A3B8`, bordas `#22304A`, fundos suaves `#1B2840`.

**The Quiet Chrome Rule.** Fundos de página e cartões permanecem neutros; a cor entra apenas na borda superior/lateral de destaque (`3px` ou `4px`), nos chips de disciplina e nos indicadores de progresso.

## Typography
**Display / Body / Mono Fonts:** `"Inter"` (sans-serif do sistema) para leitura rápida e `"JetBrains Mono"` (`tabular-nums`) para contadores, datas, horas e códigos de disciplina.

### Hierarchy
- **Display (`h1`):** `600`, `clamp(24px, 4vw, 32px)`, `line-height: 1.2`, `letter-spacing: -0.015em` — título do painel.
- **Headline (`h2`):** `600`, `20px`, `line-height: 1.3` — seções numeradas e blocos principais.
- **Title (`h3`):** `600`, `16px` — subseções e cartões internos.
- **Body:** `400`, `15px`, `line-height: 1.45` — textos corridos e enunciados de questões.
- **Mono / Eyebrow:** `500`, `12px`, `letter-spacing: 0.02em` em sentence case — metadados, rótulos de tabela e contadores.

## Layout
- **Container principal (`.wrap`):** `max-width: 1180px` (Planejador) / `960px` (Tutorial) / `860px` (Hub), centralizado com `padding: 20px 16px 48px` e `gap: 20px`.
- **Grid de 4 px:** espaçamentos internos padronizados em múltiplos de `4px` (`4px`, `8px`, `12px`, `16px`, `20px`, `24px`).
- **Responsividade:** grades fluidas com `repeat(auto-fit, minmax(...))`; calendário semanal em 7 colunas (`repeat(7, minmax(0, 1fr))`) no desktop e grade compacta no mobile (`@media(max-width:640px)`).

## Elevation & Depth
Hierarquia construída por **contraste tonal entre canvas e painel + bordas hairline de `1px` (`--line`)**, evitando sombras pesadas ou brilhos coloridos.
- **Shadow Vocabulary:** `--shadow-xs` (`0 1px 2px rgba(15,27,45,0.06)`) e `--shadow-sm` (`0 2px 6px -1px rgba(15,27,45,0.08)`) reservados apenas para elementos flutuantes (modais, tooltips e barra fixa de ação).

## Shapes
- **Painéis e cartões principais:** `border-radius: 12px`, borda `1px solid var(--line)`.
- **Inputs, selects e cards internos:** `border-radius: 8px`.
- **Chips do calendário e badges compactos:** `border-radius: 4px` a `5px`.
- **Botões de ação e pílulas de filtro:** `border-radius: 999px`.

## Components
- **Painel (`.panel`):** fundo `--panel`, borda `--line`, `border-radius: 12px`, `padding: 20px`, opcionalmente com borda superior/esquerda de `3px–4px` na cor semântica da seção.
- **Botão Pílula (`button.f` / `.v-btn`):** altura compacta, `border-radius: 999px`, estado padrão neutro e variante `.prim` invertida (`--ink` / `--panel`); foco visível `outline: 2px solid var(--accent)`.
- **Chip de Bloco (`.chip`):** etiqueta lateral `T` / `Q` / `R` + cor da disciplina (`DISC_ESTILO`), altura proporcional à duração (`q2`–`q6`) e estado `.feito` riscado com opacidade `0.45`.
- **Cartão de Questão (`.cad-q`):** borda esquerda `4px`, opções `A–E` ou `C/E` com botão funcional de tesoura (`✂`) para riscar alternativas, feedback `.ok` / `.err` somente após conferir gabarito.

## Do's and Don'ts
- **Do:** manter termos de estudo (`TEORIA`, `QUESTÕES`, `REVISÃO`, `SIMULADO`, `DISCURSIVA`) sempre em maiúsculas conforme regra de negócio.
- **Do:** alinhar o [painel_mestre_modelo.html](file:///c:/Users/aglim/Documents/concursos-policia-civil/scripts/painel_mestre_modelo.html) a este `DESIGN.md` (hoje ainda usa tokens Zinc `#fafafa`/`#09090b`).
- **Don't:** usar gradientes coloridos de fundo, sombras neon, emojis decorativos em botões/KPIs ou fontes/scripts de CDN externos.
