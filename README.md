# Meu Financeiro

Controle financeiro pessoal que funciona offline, instalável no celular. Lançamentos semanais, painel mensal, importação de extrato e fatura (Itaú, Inter, Nubank, Santander, Bradesco, Banco do Brasil, C6, Caixa, Mercado Pago, PicPay, XP, Sicredi, Sicoob e dezenas de outros; qualquer layout CSV/XLSX/OFX funciona), sincronização entre aparelhos por arquivo e envio automático opcional para o Google Planilhas.

## Rodar
```
python3 -m http.server 8765
# abrir http://localhost:8765
```

## Publicar (GitHub Pages)
Settings › Pages › Deploy from a branch › `main` / `(root)`. No celular: abrir o endereço e **Adicionar à Tela de Início** (iPhone/Safari) ou **Instalar app** (Android/Chrome).

## Testes
```
pip install playwright && playwright install chromium
bash tests/run_all.sh
```

## Planilha Google
1. Abrir `planilha/Meu Financeiro - Planilha de Custos.xlsx` no Google Planilhas e apagar as 3 linhas de exemplo.
2. Extensões › Apps Script: colar o script (app: Ajustes › Planilha Google › Copiar script; ou `apps-script/planilha-google.gs` trocando `__TOKEN__`).
3. Implantar como App da Web (Executar como: Eu; Acesso: Qualquer pessoa) e autorizar.
4. Colar o endereço `/exec` no app e tocar em **Conectar e enviar tudo**.
