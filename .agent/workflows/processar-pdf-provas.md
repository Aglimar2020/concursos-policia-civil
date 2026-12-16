---
description: Extrai texto, tabelas e realiza OCR de PDFs de provas e editais (adaptado de pdf)
---

# Processar PDFs de Provas e Editais

1. **Extração de texto simples (`pypdf`):**
   - Ideal para leitura rápida de editais e cadernos com texto selecionável:
     ```python
     from pypdf import PdfReader
     reader = PdfReader("caminho/arquivo.pdf")
     texto = "\n".join(page.extract_text() or "" for page in reader.pages)
     ```
2. **Extração de tabelas e layout (`pdfplumber`):**
   - Preferir `pdfplumber` para quadros de vagas, tabelas de disciplinas/conteúdo programático de editais e gabaritos tabulares:
     ```python
     import pdfplumber
     with pdfplumber.open("caminho/arquivo.pdf") as pdf:
         for page in pdf.pages:
             tables = page.extract_tables()
     ```
3. **PDFs escaneados / sem camada de texto (OCR):**
   - Quando `extract_text()` retornar vazio ou caracteres ilegíveis (como ocorreu em partes do `PCDF20_AGT`), converter páginas em imagem (`pdf2image` / `pymupdf`) e aplicar OCR (`pytesseract` ou `tesseract.js` no navegador).
4. **Regra do projeto:**
   - Ao classificar provas a partir de PDFs, **nunca** copiar enunciados ou alternativas para `dados/provas/questoes.csv` (apenas `prova_id`, `disciplina`, `subtema`, `assunto` curto, `numero`, `gabarito` e `gabarito_situacao`).
