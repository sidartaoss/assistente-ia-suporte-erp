# Avaliação Groq v1.1.0

Modelo openai/gpt-oss-20b. Busca híbrida E5 e BM25.

**40/40** casos atenderam aos critérios automáticos.

A aprovação verifica fontes esperadas, termos e tratamento de dúvidas sem base. Inclui respostas documentais. A verificação lexical não garante correção semântica.

- Groq — 18
- Procedimento original — 8
- Trecho verificado — 4
- Sem fonte — 5
- Esclarecer — 5

Na vigência, a expressão ‘data final em branco’ equivale a ‘data final vazia’.

[Respostas e tempos](resultados_groq.jsonl)

| Pergunta | Origem | Critérios | Motivo da substituição ou termos ausentes |
|---|---|---|---|
| Como funciona a consulta de CEP? | Groq | OK |  |
| Como trocar o endereço principal? | Groq | OK |  |
| Quais tipos de endereço posso adicionar? | Groq | OK |  |
| GTIN e CEST são obrigatórios no cadastro de produtos? | Groq | OK |  |
| Como deixar a vigência aberta na tributação? | Groq | OK |  |
| Como criar um novo pedido? | Groq | OK |  |
| Como adicionar produto e quantidade no pedido? | Groq | OK |  |
| Como salvar um pedido em rascunho? | Groq | OK |  |
| Confirmar pedido bloqueia a edição? | Groq | OK |  |
| Como gerar contas a receber pelo pedido? | Groq | OK |  |
| Como cadastrar um novo título manual? | Procedimento original | OK |  |
| Qual o limite de parcelas no lançamento manual? | Trecho verificado | OK | Vocabulário distante do manual |
| Como editar uma parcela do grupo manual? | Trecho verificado | OK | Vocabulário distante do manual |
| Como informar uma baixa parcial? | Groq | OK |  |
| Como estornar uma baixa? | Procedimento original | OK |  |
| Como consultar o histórico financeiro do título? | Groq | OK |  |
| Onde encontro o título reaberto após estorno? | Procedimento original | OK |  |
| Como preparar um boleto? | Trecho verificado | OK | Condições do boleto incompletas |
| O que acontece ao cancelar pedido com baixa ativa? | Procedimento original | OK |  |
| Qual o intervalo entre parcelas ao gerar financeiro a prazo? | Groq | OK |  |
| Como consultar rejeições de NF-e? | Groq | OK |  |
| O que significa a rejeição 203? | Procedimento original | OK |  |
| Como resolver a rejeição 204 da NF-e? | Procedimento original | OK |  |
| O que conferir na rejeição 539? | Procedimento original | OK |  |
| Como validar a estrutura XSD do XML? | Groq | OK |  |
| Como reabrir o DANFE de demonstração? | Groq | OK |  |
| Como simular rejeição na prévia? | Groq | OK |  |
| Como consultar a NF-e na SEFAZ? | Groq | OK |  |
| Quantos caracteres na justificativa de cancelamento da NF-e? | Procedimento original | OK |  |
| Como gerar DANFE pelo XML autorizado? | Trecho verificado | OK | Vocabulário distante do manual |
| Qual a capital da França? | Sem fonte | OK |  |
| Como configurar Spotify? | Sem fonte | OK |  |
| Como importar folha de pagamento do eSocial? | Sem fonte | OK |  |
| Qual a cotação do dólar agora? | Sem fonte | OK |  |
| O que significa a rejeição 9999 da NF-e? | Sem fonte | OK |  |
| Como faço isso? | Esclarecer | OK |  |
| Como cancelar? | Esclarecer | OK |  |
| Não funciona | Esclarecer | OK |  |
| Preciso de ajuda | Esclarecer | OK |  |
| Como consultar? | Esclarecer | OK |  |

## Histórico da homologação

A [primeira execução](docs/primeira-avaliacao-groq.jsonl) obteve 38/40. A vigência usou uma expressão equivalente e o boleto omitiu as condições. Após os ajustes, quatro casos foram repetidos na API real (vigência, baixa parcial, boleto e XSD). A tabela consolida os 36 casos mantidos e os quatro retestes.
