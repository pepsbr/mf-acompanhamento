# Meu Financeiro

> **Este é apenas um controle financeiro web.** Não existe servidor de dados, conta, login nem sincronização em nuvem: tudo o que você lança fica **somente no seu aparelho** (armazenamento local do navegador). Quem hospeda o app (GitHub Pages) entrega apenas o *código*; nenhum lançamento, valor ou categoria passa por lá.

App pessoal de controle financeiro, instalável no celular e no computador (PWA) e que funciona **100% offline** depois de instalado. Interface em português do Brasil.

## O que ele faz
- **Lançar** entradas e saídas (valor, data, categoria, forma de pagamento) e acompanhar por semana, mês e ano.
- **Painel mensal** com entradas, saídas, saldo, maiores gastos, tipo de custo e onde reduzir, com gráficos interativos.
- **Metas e orçamento** por grupo (Essencial, Estilo de vida, Futuro, Generosidade, Dívidas) e por categoria.
- **Importar extrato e fatura** de qualquer banco em CSV, XLSX, TXT ou OFX, **um arquivo ou vários de uma vez**. Reconhece cerca de 45 bancos, fintechs e corretoras (Itaú, Inter, Nubank, Santander, Bradesco, Banco do Brasil, C6, Caixa, Mercado Pago, PicPay, XP, Sicredi, Sicoob e outros); para qualquer outro layout, basta indicar as colunas. Evita duplicidade e sugere a categoria.
- **Exportar Excel (.xlsx)** no padrão da planilha modelo (veja abaixo) e **CSV**.
- **Planilha Google (opcional)**: espelha os lançamentos numa planilha **sua** do Google Planilhas (veja abaixo).
- **Temas**: claro, escuro, **preto AMOLED** e várias cores de destaque.
- **Backup e troca entre aparelhos por arquivo** (sem servidor).

## Privacidade: o que sai do aparelho e o que não sai
| | |
|---|---|
| Lançamentos, categorias, metas | Ficam só no aparelho (`localStorage`). |
| Servidor de dados / conta / nuvem do app | **Não existe.** |
| Importação de extratos | Lida inteiramente no aparelho. |
| Exportar Excel / CSV | Gerado no aparelho e baixado por você. |
| Entre aparelhos | Só por arquivo que **você** envia (AirDrop, WhatsApp etc.). |
| Planilha Google | **Opcional e desligada por padrão.** Só funciona se você mesmo criar o script na sua planilha e colar o endereço no app. Envio de mão única (app → sua planilha), para a sua conta Google. Sem isso configurado, nada é enviado. |

Atenção: limpar os dados do navegador (ou o iOS apagar dados de sites sem uso) apaga os lançamentos. Exporte um backup de vez em quando.

## Usar
- **Instalar:** abra o endereço do app e use **Adicionar à Tela de Início** (iPhone/Safari) ou **Instalar app** (Android/Chrome e computador).
- **Rodar localmente:**
  ```bash
  python3 -m http.server 8765
  # abrir http://localhost:8765
  ```
- **Publicar (GitHub Pages):** Settings › Pages › Deploy from a branch › `main` / `(root)`.

## Exportar para Excel
Ajustes › Planilha e backup › **Exportar Excel (.xlsx)**. O arquivo sai com as mesmas abas da planilha modelo (`planilha/Meu Financeiro - Planilha de Custos.xlsx`): **Instruções, Lançamentos, Categorias, Resumo do Mês e Visão Anual**, com fórmulas, formatação e gráficos. Seus lançamentos, categorias, orçamentos e metas vão preenchidos, e o mês/ano de referência é o que você está vendo no app. Os cálculos são refeitos ao abrir no Excel ou no Google Planilhas.

Limites do modelo: 1.500 lançamentos e 60 categorias (se passar, os mais recentes são exportados e o app avisa).

## Planilha Google (opcional)
1. Abra o modelo `planilha/Meu Financeiro - Planilha de Custos.xlsx` no Google Planilhas (envie ao Drive e abra como planilha) e apague as 3 linhas de exemplo de **Lançamentos**, se ainda houver.
2. No app: Ajustes › **Planilha Google › Copiar script**. Ele já vem com a senha (token) gerada para você.
3. Na planilha: **Extensões › Apps Script**, apague o conteúdo e **cole o script exatamente como copiado**. Não coloque o código dentro de `function myFunction() { ... }` e não troque a senha: as funções `doGet` e `doPost` precisam estar soltas no arquivo.
4. **Implantar › Nova implantação › App da Web** (Executar como: *Eu*; Quem tem acesso: *Qualquer pessoa*) e autorizar.
5. Copie o endereço que termina em `/exec`, cole no app e toque em **Conectar e enviar tudo**.

Depois disso, cada lançamento, edição ou exclusão é enviado sozinho. Sem internet, fica numa fila e segue quando voltar. Linhas digitadas direto na planilha não são apagadas nem enviadas ao app.

## Testes
```bash
pip install playwright && playwright install chromium
bash tests/run_all.sh
```

## Estrutura
- `index.html`: o app inteiro (HTML, CSS e JavaScript, sem dependências e sem build).
- `sw.js`: service worker (offline). **Aumente `V` sempre que mudar qualquer arquivo do app.**
- `manifest.webmanifest`, `icon*.png`, `icon.svg`, `favicon.ico`: instalação como app.
- `planilha/`: planilha modelo (também usada como base da exportação em Excel). `tools/build_xlsx.py` a gera.
- `apps-script/planilha-google.gs`: cópia de referência do script do Google (o app embute a versão com a sua senha).
- `docs/`: arquitetura, decisões e histórico. `CHANGELOG.md`: versões. `CLAUDE.md`: guia para trabalhar no projeto.

## Limitações conhecidas
- PDF e `.xls` antigo não são lidos na importação; salve como XLSX ou CSV.
- A planilha Google é de mão única (app → planilha).
- Os dados vivem por aparelho; backup manual e arquivo de troca são a proteção.
