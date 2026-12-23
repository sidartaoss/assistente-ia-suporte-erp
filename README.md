# Assistente de suporte ao ERP Delphi

![Versão v1.1.0](https://img.shields.io/badge/vers%C3%A3o-v1.1.0-17365D)
[![56 testes aprovados](https://img.shields.io/badge/testes-56%20aprovados-007354)](test_nuvem.py)
[![40 casos de avaliação RAG aprovados](https://img.shields.io/badge/avalia%C3%A7%C3%A3o%20RAG-40%20casos%20aprovados-0F6674)](AVALIACAO_GROQ.md)

**PoC 1 · v1.1.0 · Português do Brasil**

O assistente responde a dúvidas sobre cadastros, vendas, financeiro e NF-e com base no [manual do ERP Delphi v2.10.0](https://github.com/sidartaoss/erp-gestao-empresarial-delphi/blob/53de47913615f7829d8429b74a073a27a3086464/README.md). Cada orientação documental traz um link para o trecho usado. A execução padrão usa Ollama local. A demonstração na nuvem permite ativar a Groq. O assistente não acessa o banco de dados do ERP.

![Resposta da IA local sobre a consulta de CEP no cadastro de endereços](docs/imagens/cep.png)

## Da pergunta à resposta

O Streamlit recebe a pergunta. O ChromaDB busca trechos por similaridade com vetores do E5 multilíngue e o BM25 dá peso aos termos da consulta. O Qwen3 1.7B, executado pelo Ollama, pode sintetizar os trechos. Para procedimentos sensíveis, o assistente preserva o texto do manual.

**56 testes passaram** na suíte automatizada. Na v1.0.0 local, os **40 casos da [avaliação RAG](AVALIACAO.md)** atenderam aos critérios de regressão. A avaliação inclui respostas geradas, transcrições do manual, pedidos de esclarecimento e recusas. Os mesmos casos orientaram ajustes da busca. O resultado não mede a precisão em perguntas inéditas.

## Demonstração

<details>
<summary>Conferir a fonte de uma resposta gerada</summary>

A referência abre a linha 123 do manual, onde é possível conferir os dados enviados ao ViaCEP.

![Fonte expandida com o trecho original e o link para a linha 123](docs/imagens/fontes.png)

</details>

<details>
<summary>Consultar o procedimento de estorno de baixa</summary>

![Estorno em dois passos com justificativa e confirmação](docs/imagens/estorno.png)

</details>

<details>
<summary>Identificar a rejeição 539 da NF-e</summary>

![Orientação original sobre duplicidade com chave diferente](docs/imagens/rejeicao-539.png)

</details>

<details>
<summary>Ver como o assistente trata perguntas vagas ou fora do manual</summary>

![Pedido de esclarecimento para cancelamento e recusa de pergunta sem fonte](docs/imagens/limites.png)

</details>

## Streamlit Community Cloud

1. Selecione o repositório do assistente e a branch com a v1.1.0 no Community Cloud. Use o arquivo principal `app.py` e Python 3.12.
2. Em **Advanced settings → Secrets**, configure o ambiente abaixo. Para habilitar a opção de IA, substitua o exemplo por uma [chave da Groq](https://console.groq.com/keys) do plano gratuito. Para usar só o manual, omita a segunda linha. Guarde a chave apenas em [Secrets](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/secrets-management).
3. Publique e confira o painel. Teste uma consulta de CEP com a IA desativada e depois ativada. Expanda a fonte. Confirme que uma rejeição 539 mantém o procedimento original.

~~~toml
ERP_AMBIENTE = "cloud"
GROQ_API_KEY = "substitua-pela-chave"
~~~

Para testar em sua máquina, grave essas opções em `.streamlit/secrets.toml` (ignorado pelo Git) e reinicie o Streamlit. Remova as opções para voltar ao Ollama. Também são aceitas variáveis de ambiente com os mesmos nomes.

A primeira abertura prepara o modelo E5 no servidor. Se o download falhar, a busca continua por palavras com BM25 até a reinicialização. O índice é compartilhado e o histórico pertence à sessão. O servidor recebe as perguntas. Somente com a opção **Usar IA da Groq** ativada, consultas elegíveis enviam a pergunta atual e os trechos públicos ao modelo `openai/gpt-oss-20b`. Evite informações pessoais ou sigilosas.

A aplicação limita as tentativas a 3 por minuto e 20 em 24 horas por sessão, além de 5 por minuto e 80 em 24 horas por processo. Reiniciar o processo reinicia os contadores. Os [limites da Groq](https://console.groq.com/docs/rate-limits) também incluem tokens e podem mudar. Em caso de falha, cota esgotada ou síntese rejeitada, o assistente exibe o manual.

Os testes da nuvem usam respostas HTTP simuladas e verificam as fontes das 40 consultas sem consumir a API. As capturas ilustram a versão local anterior. A [avaliação real da Groq](AVALIACAO_GROQ.md) consolidou 40 casos após quatro retestes. Das 22 perguntas elegíveis para geração, 18 tiveram síntese aceita e quatro recorreram ao manual. As demais seguiram as regras de procedimento original, esclarecimento ou ausência de evidências.

## Executar no Windows

Use Git e Python 3.12 x64. O manual está incluído no repositório.

~~~powershell
git clone https://github.com/sidartaoss/assistente-ia-suporte-erp.git
cd assistente-ia-suporte-erp
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe preparar.py
.\iniciar.cmd
~~~

Abra http://127.0.0.1:8501 e experimente “Como estornar uma baixa?”. Confira o procedimento na fonte. A primeira pergunta cria o índice em memória e pode levar alguns segundos.

## Respostas com IA local

Instale o Ollama, abra o aplicativo e execute `ollama pull qwen3:1.7b`. A opção **Respostas com IA local** vem ativada. Desative-a para ler somente os trechos. Sem Ollama, o assistente ainda apresenta as fontes. O modelo usa contexto de 2.048 tokens, até 200 tokens de saída, quatro threads e dois minutos de permanência em memória após cada consulta. Apenas a pergunta e os trechos recuperados seguem para o serviço local. Evite dados pessoais ou sigilosos. Verifique a resposta nas fontes. A validação numérica das citações não garante a precisão do conteúdo.

## Funcionamento e limites

- A aplicação verifica o SHA-256 do manual incluído em docs/manual-erp.md, sem consultar bancos, credenciais ou dados operacionais do ERP. O recorte de uso exclui tabelas, imagens, blocos de código e as seções finais de instalação e testes.
- O preparador baixa cerca de 135 MB do [multilingual-e5-small quantizado](https://huggingface.co/Xenova/multilingual-e5-small) e verifica SHA-256.
- ONNX Runtime gera vetores locais. ChromaDB mede similaridade por cosseno e BM25 reforça termos relevantes. O índice considera a revisão do manual e a assinatura de suporte.py. No modo local, o painel mostra os oito primeiros caracteres dessa assinatura e consulta o Ollama para verificar a presença do modelo. Use **Atualizar** para reconstruir o índice sem apagar a conversa. Respostas anteriores permanecem como foram geradas.
- Sem correspondência suficiente, a interface pede mais detalhes. Os limites são heurísticos e podem falhar com sinônimos ou assuntos próximos. Cada pergunta é independente.
- Execute `.\.venv\Scripts\python.exe -m unittest -v` para testar recuperação, ausência de evidências, referências e interface. A suíte inclui testes de interface com AppTest e respostas simuladas. A avaliação de 40 casos usa o Ollama local. Para testar a geração real, pergunte sobre CEP e rejeições de NF-e e confira cada orientação nos trechos citados.

## Conversas e fontes

Use **Nova conversa** para separar atendimentos e selecione a primeira pergunta na barra lateral para voltar. O histórico fica em memória durante a sessão. Recarregar ou fechar a página pode apagá-lo. **Limpar histórico** solicita confirmação. Perguntas anteriores não são enviadas ao modelo. A troca de conversa reapresenta a resposta salva sem consultar o modelo.

O cronômetro inclui a busca e, quando usada, a geração. Na primeira consulta também inclui a construção do índice. O horário, a duração e a origem da resposta ficam junto da mensagem. Em **Conferir fontes**, abra a linha correspondente no GitHub.

O assistente exige referências, verifica números e compara o vocabulário da síntese com os trechos. Quando a verificação falha, exibe o texto original. Alguns procedimentos, como estorno e cancelamento com baixa ativa, usam diretamente o manual para preservar as condições. As rejeições 203, 204 e 539 usam busca pelo código e exibem a orientação original. Um código de rejeição desconhecido não recebe instruções genéricas. Ao atualizar a revisão do ERP, revise também os números de linha dos procedimentos, o vocabulário e os testes.

## Avaliação real da Groq

Execute `python avaliar_groq.py` no ambiente virtual com a chave configurada. A execução consome cota da API e substitui o relatório e os resultados da Groq. O script envia apenas perguntas da matriz e trechos do manual, em lotes de até cinco chamadas por minuto.

## Avaliação local reproduzível

A [matriz](casos.csv) reúne 5 perguntas de cadastros, 5 comerciais, 10 financeiras, 10 fiscais, 5 fora da base e 5 ambíguas. Consulte o [relatório](AVALIACAO.md) e as [respostas completas](resultados.jsonl).

~~~powershell
.\.venv\Scripts\python.exe avaliar.py --busca
.\.venv\Scripts\python.exe avaliar.py
.\.venv\Scripts\python.exe avaliar.py --relatorio
~~~

O primeiro comando verifica a recuperação. O segundo executa os 40 casos com IA habilitada, substitui os resultados ao concluir e gera o relatório. O último reconstrói o relatório sem gerar novas respostas. Os tempos excluem a montagem do índice. Nenhuma pergunta da sessão do usuário entra nesses arquivos.
