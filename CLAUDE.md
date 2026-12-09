# Meu Financeiro

App pessoal de controle financeiro: PWA de arquivo único (`index.html`), vanilla JS, sem dependências, sem build. Funciona 100% offline; dados só no aparelho (localStorage). Dono do projeto: Peposo (Pernambuco), fala português do Brasil, prefere respostas diretas, concisas e práticas. Toda a interface e a comunicação são em **pt-BR**.

## Objetivo
Lançar gastos semanais e, no mês, ver entradas e saídas, maiores gastos, tipo de custo e onde reduzir. Instalável no iPhone e no tablet Android, com os aparelhos conversando por arquivo (sem servidor). Planilha Excel base em `planilha/` e envio automático opcional para o Google Planilhas.

## Estrutura
- `index.html`: o app inteiro (HTML + CSS + JS). Publicado via GitHub Pages (raiz do repositório).
- `sw.js`: service worker (cache-first com atualização em segundo plano). **Sempre aumentar `V` (ex.: `mf-v5` → `mf-v6`) quando mudar qualquer arquivo do app**, senão os aparelhos ficam com a versão antiga.
- `manifest.webmanifest`, `icon-*.png`, `apple-touch-icon.png`: instalação como app.
- `apps-script/planilha-google.gs`: script que o usuário cola no Apps Script da planilha (o app embute uma cópia em `GS_SRC`; **manter as duas iguais**).
- `planilha/` e `tools/build_xlsx.py`: planilha modelo (openpyxl; rodar a partir da raiz; recalcular com LibreOffice depois, 0 erros de fórmula).
- `tests/`: Playwright (Python) + node. `bash tests/run_all.sh`. `tests/fixtures/` tem arquivos sintéticos de cada banco.
- `docs/`: arquitetura, decisões e histórico.

## Regras que não podem quebrar
1. **Modelo de dados** (`S`, chave `meufinanceiro.v1`): `{v:2,dev,cats,metas,mu,txs,lastBackup,lastSync,lastSent,imports}`. Transação: `{id,date,desc,cat,pag,valor,u,d?,k?,b?}`. Entrada/saída vem da categoria (valor sempre positivo).
2. **IDs de categoria são determinísticos** (`slug(nome)`), para as categorias padrão baterem entre aparelhos.
3. **Sincronização por arquivo**: união por id, último `u` vence, exclusão é lápide (`d:1`, podada após 120 dias). `mergeIn` deve copiar `k` e `b`.
4. **Importador**: `k` é a chave anti-duplicidade (id do banco ou `data|centavos|mov|desc#n`); `imports` é log local e **não** entra no `payload()`. Pagamento de fatura vem desmarcado de propósito.
5. **Sem diálogos nativos** (`alert/confirm/prompt`): usar `askConfirm` e `toast`. Eles são bloqueados em pré-visualizações e apps embutidos.
6. **localStorage pode falhar**: sempre dentro de try/catch, com fallback em memória.
7. Tema é por aparelho (`meufinanceiro.theme`); config do Google também (`meufinanceiro.gs`). Nenhum dos dois sincroniza.
8. **Exportar Excel** (`exportXlsx`) edita o modelo `planilha/Meu Financeiro - Planilha de Custos.xlsx` (sheet1..5.xml, 1500 lançamentos, 60 categorias). Se regenerar o modelo com `tools/build_xlsx.py`, mantenha essa estrutura e rode `python3 tests/test_xlsx.py`.
9. Envio ao Google é de **mão única** (app → planilha), por id com versão `u`; só escreve nas colunas A:E e L:M da aba Lançamentos.

## Como trabalhar
- Servir local: `python3 -m http.server 8765` e abrir `http://localhost:8765`.
- Antes de entregar: `bash tests/run_all.sh` (precisa de `pip install playwright && playwright install chromium`).
- Mudou o app? Aumente `V` em `sw.js`. Mudou o script do Google? Atualize `GS_SRC` em `index.html` e rode `node tests/test_gs_script.js`.
- Publicação: GitHub Pages (repositório público só com o código; nenhum dado do usuário passa por lá). Planilha e script não precisam ir para o Pages.

## Limitações conhecidas / próximos passos
- Importador de bancos **não foi validado com arquivos reais** (só sintéticos no formato típico); se um layout falhar, ajustar `roleOf`, `sniff` e as regras em `imp` (busque "Importador" em `index.html`) e adicionar fixture.
- PDF e `.xls` binário não são lidos.
- Google Planilhas: só app → planilha. Ideia pendente: puxar da planilha para o app (leitura via `doGet`).
- Dados vivem por aparelho; backup manual e arquivo de sincronização são a proteção. iOS pode apagar dados de sites sem uso.
- Contexto de projeto também registrado no Notion (página "Meu Financeiro (app de controle financeiro)", seções Versão 2 a 5.1).
