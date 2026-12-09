# Arquitetura
- **Arquivo único** `index.html`: CSS em `<style>`, dois `<script>` (tema inline no `<head>` para evitar flash; app no fim do `<body>`).
- **Estado**: `S` em memória, `save()` grava em localStorage e agenda o envio ao Google (`gsSchedule`).
- **Telas**: Lançar, Painel, Semanas, Ano, Ajustes (`renderAll` → `renderPainel/Semanas/Ano/Ajustes/Banner`).
- **Sincronização entre aparelhos**: `payload()` → arquivo/texto; `mergeIn(o)` une por id (último `u` vence, lápides, categorias por nome, metas por `mu`).
- **Importador** (`IMP`): leitor próprio de XLSX (zip + `DecompressionStream`), CSV/TXT com detecção de codificação e delimitador, OFX; `roleOf/findHeader/guessMap` acham colunas; `sniff` reconhece o banco; `classify` usa memória do usuário, regras e categoria do banco; `makeRows` aplica anti-duplicidade (`k`, lápides, parecidos ±2 dias).
- **Google Planilhas** (`GS`): envio de mão única por id/versão, em lotes de 400, fila offline (`GS.sent` guarda a versão já enviada), link de conexão `?gs=…&gt=…`.
- **PWA**: `sw.js` só atende a própria origem; chamadas ao Google passam direto.
