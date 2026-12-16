---
description: Organiza arquivos locais (provas, editais, materiais) e detecta duplicados em modo seguro (adaptado de organizador-hd)
---

# Organização Segura de Arquivos e Duplicados

1. **Princípio de segurança:**
   - Nunca apagar ou sobrescrever arquivos do usuário automaticamente (`Remove-Item`, `delete`, `purge`).
   - Toda reorganização deve ser feita em modo **simulação (dry-run)** primeiro, apresentando o plano ao usuário antes de qualquer movimentação.
2. **Detecção de duplicados antes de mover:**
   - Por conteúdo exato (SHA-256): comparar tamanho e hash antes de duplicar cópias em `provas/` ou `materiais/`.
   - Por conteúdo textual de PDFs/DOCX: útil para identificar versões preliminar vs. definitiva de editais/cadernos.
3. **Armadilhas no Windows / PowerShell 5.1:**
   - PowerShell é case-insensitive para nomes de variáveis (`$plan` e `$Plan` colidem).
   - Scripts `.ps1` com acentos devem ser salvos com BOM ou em ASCII puro no PowerShell 5.1.
   - Projetos com `.git` são unidades atômicas — nunca separar arquivos internos por extensão.
