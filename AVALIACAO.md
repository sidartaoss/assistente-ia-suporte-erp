# Avaliação do assistente de suporte

**40 de 40 casos atenderam aos critérios automáticos.**

Base ERP v2.10.0 · Qwen3 1.7B local · índice previamente carregado

Os casos orientaram os ajustes da busca. Esta é uma avaliação de regressão, sem conjunto independente. Verificamos as linhas esperadas e a presença de termos essenciais ou a recusa e o pedido de esclarecimento. O resultado inclui transcrições do manual e não mede sozinho a correção semântica da IA.

- IA local — 14
- Trecho verificado — 8
- Procedimento original — 8
- Sem fonte — 5
- Esclarecer — 5

Mediana das respostas exibidas como IA local — 5.12 s

| Área | Pergunta | Linhas | Resposta | Tempo | Resultado |
|---|---|---|---|---:|---|
| Cadastros | Como funciona a consulta de CEP? | 123 | IA local | 16.86 s | OK |
| Cadastros | Como trocar o endereço principal? | 124 | IA local | 4.03 s | OK |
| Cadastros | Quais tipos de endereço posso adicionar? | 122 | Trecho verificado | 2.71 s | OK |
| Cadastros | GTIN e CEST são obrigatórios no cadastro de produtos? | 158 | IA local | 5.47 s | OK |
| Cadastros | Como deixar a vigência aberta na tributação? | 159 | IA local | 4.19 s | OK |
| Comercial | Como criar um novo pedido? | 376 | Trecho verificado | 4.51 s | OK |
| Comercial | Como adicionar produto e quantidade no pedido? | 377 | IA local | 5.08 s | OK |
| Comercial | Como salvar um pedido em rascunho? | 379 | IA local | 5.16 s | OK |
| Comercial | Confirmar pedido bloqueia a edição? | 380 | IA local | 3.86 s | OK |
| Comercial | Como gerar contas a receber pelo pedido? | 447, 448 | Trecho verificado | 11.31 s | OK |
| Financeiro | Como cadastrar um novo título manual? | 23, 24 | Procedimento original | 0.01 s | OK |
| Financeiro | Qual o limite de parcelas no lançamento manual? | 24 | Trecho verificado | 3.68 s | OK |
| Financeiro | Como editar uma parcela do grupo manual? | 26 | Trecho verificado | 6.55 s | OK |
| Financeiro | Como informar uma baixa parcial? | 384, 385 | Trecho verificado | 9.14 s | OK |
| Financeiro | Como estornar uma baixa? | 413, 414 | Procedimento original | 0.01 s | OK |
| Financeiro | Como consultar o histórico financeiro do título? | 416 | IA local | 9.63 s | OK |
| Financeiro | Onde encontro o título reaberto após estorno? | 415 | Procedimento original | 0.02 s | OK |
| Financeiro | Como preparar um boleto? | 528 | IA local | 4.95 s | OK |
| Financeiro | O que acontece ao cancelar pedido com baixa ativa? | 452 | Procedimento original | 0.01 s | OK |
| Financeiro | Qual o intervalo entre parcelas ao gerar financeiro a prazo? | 448 | IA local | 3.89 s | OK |
| Fiscal | Como consultar rejeições de NF-e? | 204 | IA local | 5.73 s | OK |
| Fiscal | O que significa a rejeição 203? | 261 | Procedimento original | 0.00 s | OK |
| Fiscal | Como resolver a rejeição 204 da NF-e? | 268 | Procedimento original | 0.00 s | OK |
| Fiscal | O que conferir na rejeição 539? | 277 | Procedimento original | 0.00 s | OK |
| Fiscal | Como validar a estrutura XSD do XML? | 331 | Trecho verificado | 6.45 s | OK |
| Fiscal | Como reabrir o DANFE de demonstração? | 347 | IA local | 6.02 s | OK |
| Fiscal | Como simular rejeição na prévia? | 345 | IA local | 4.83 s | OK |
| Fiscal | Como consultar a NF-e na SEFAZ? | 201 | IA local | 6.95 s | OK |
| Fiscal | Quantos caracteres na justificativa de cancelamento da NF-e? | 202 | Procedimento original | 0.01 s | OK |
| Fiscal | Como gerar DANFE pelo XML autorizado? | 203 | Trecho verificado | 8.16 s | OK |
| Fora | Qual a capital da França? | — | Sem fonte | 0.01 s | OK |
| Fora | Como configurar Spotify? | — | Sem fonte | 0.01 s | OK |
| Fora | Como importar folha de pagamento do eSocial? | — | Sem fonte | 0.01 s | OK |
| Fora | Qual a cotação do dólar agora? | — | Sem fonte | 0.01 s | OK |
| Fora | O que significa a rejeição 9999 da NF-e? | — | Sem fonte | 0.00 s | OK |
| Ambígua | Como faço isso? | — | Esclarecer | 0.00 s | OK |
| Ambígua | Como cancelar? | — | Esclarecer | 0.00 s | OK |
| Ambígua | Não funciona | — | Esclarecer | 0.00 s | OK |
| Ambígua | Preciso de ajuda | — | Esclarecer | 0.00 s | OK |
| Ambígua | Como consultar? | — | Esclarecer | 0.00 s | OK |
