# Decisões e motivos
- **Offline por arquivo** (sem servidor): pedido do usuário; evita nuvem. Custo: dados por aparelho e sincronização manual.
- **GitHub Pages público**: iOS só instala PWA via HTTPS; repositório privado exige plano pago. O repositório só tem código, nunca dados.
- **Google Planilhas via Apps Script**: iPhone/Android não deixam o navegador gravar sozinho num arquivo Excel. Script por id/versão para vários aparelhos não se sobrescreverem. Mão única para não criar conflito de edição.
- **Pagamento de fatura desmarcado** na importação: evita contar duas vezes (extrato e fatura).
- **Sem diálogos nativos**: bloqueados em pré-visualizações; exclusão tem desfazer.
- **Artefato do Claude não serve para dados reais**: sem offline, sem service worker, sem download, armazenamento por navegador.
- **Nome**: "Meu Financeiro" (pacote `Meu Financeiro.zip`, sem "App instalável").
