# ERP Gestão Empresarial em Delphi

[![DUnitX – 374 testes aprovados](https://img.shields.io/badge/DUnitX%20v2.10.0-374%20testes%20aprovados-16803c)](#testes-automatizados-com-dunitx)

Aplicação desktop em Delphi 13 com VCL, FireDAC, Firebird e ACBr. O módulo financeiro permite consultar e baixar títulos. O menu de cadastros reúne empresas, clientes, fornecedores, produtos, unidades, grupos e regras tributárias. O módulo Comercial permite registrar pedidos de venda. A Central Fiscal reúne consulta de NF-e, cancelamento, DANFE e rejeições em homologação.

**v2.10.0** · [Arquitetura e organização do projeto](docs/arquitetura.md).

## Lançamentos financeiros manuais · v2.10.0

Com o ERP fechado, faça e valide um backup da base v2.9.0. Após a migração 16, verifique se há documentos manuais repetidos antes de criar os índices únicos.

~~~sql
select tipo, id_pessoa, upper(trim(numero_documento)), count(*)
from lancamentos_financeiros
where pedido_id is null and status <> 'CANCELADO'
group by tipo, id_pessoa, upper(trim(numero_documento))
having count(*) > 1
~~~

Resolva eventuais duplicidades antes de aplicar [17_LANCAMENTOS_MANUAIS.sql](Data/Migrations/17_LANCAMENTOS_MANUAIS.sql) uma única vez com Firebird 3 e `isql -b -n -ch UTF8`. Há um commit intermediário de estrutura. Em caso de falha, restaure o backup antes de repetir.

1. Abra **Financeiro → Gestão de títulos → Novo título**. Escolha um fornecedor ativo para pagar ou um cliente ativo para receber.
2. Informe documento, descrição, emissão, primeiro vencimento e valor. Para parcelar, defina até 120 parcelas e intervalo de 1 a 365 dias. Revise a prévia antes de salvar.
3. Busque pelo documento. Confira R$ 100,00 em três parcelas de R$ 33,33, R$ 33,33 e R$ 33,34.
4. Edite uma parcela e confira a atualização de todo o grupo em **Histórico**. A quantidade permanece fixa para preservar os títulos.
5. Registre uma baixa parcial e confira o bloqueio de edição e cancelamento em todo o grupo. Estorne a baixa e cancele o grupo com justificativa. Confira o histórico de cada parcela. Títulos de pedidos continuam sob controle comercial.

Use **Cliente / fornecedor** para buscar por parte do nome e combine com **Documento**. **Ocultar cancelados** fica indisponível na situação Cancelado. **Limpar** restaura a consulta geral. As duas linhas abaixo da grade consolidam as parcelas filtradas por operação e excluem canceladas. Pago e recebido incluem juros. O saldo principal considera apenas a dívida principal. O detalhamento inferior acompanha o título selecionado.

### Lançamentos manuais em tela

A pesquisa por documento e nome permite distinguir grupos de clientes diferentes. Os totais separam recebimentos de pagamentos. Na consulta abaixo, a NF-1001 foi quitada com R$ 24,75 de juros.

![Gestão de títulos baixados com totais a receber e a pagar](docs/imagens/manual-totais.png)

<details>
<summary>Cadastro, baixa parcial e estorno</summary>

Em **Novo título**, selecione a operação e a pessoa. Revise as parcelas antes de confirmar.

![Cadastro de conta a pagar com fornecedor, vencimento e parcelamento](docs/imagens/manual-novo.png)

Após a edição para três parcelas de R$ 400,00, uma baixa de R$ 150,00 quita 37,50% da primeira parcela e deixa R$ 250,00 em aberto.

![Simulação da baixa parcial de REC-001-001](docs/imagens/manual-baixa-parcial.png)

O estorno dessa baixa restabelece o saldo de R$ 400,00. A confirmação exibe a justificativa e o saldo previsto.

![Revisão do estorno da baixa parcial](docs/imagens/manual-estorno.png)

</details>

<details>
<summary>Cancelamento, histórico e filtros</summary>

O cancelamento exige justificativa e afeta todas as parcelas do grupo selecionado.

![Confirmação do cancelamento das três parcelas de REC-001](docs/imagens/manual-cancelar.png)

O histórico por título preserva os valores de cada movimentação, desde o cadastro até o cancelamento.

![Histórico com cadastro, alteração, baixa parcial, estorno e cancelamento](docs/imagens/manual-historico.png)

A pesquisa por REC-001 mostra dois grupos de clientes distintos. As seis parcelas canceladas ficam fora dos totais.

![Pesquisa por documento com títulos cancelados de dois clientes](docs/imagens/manual-cancelados.png)

![Consulta sem títulos vencidos com grade vazia e ações desabilitadas](docs/imagens/manual-sem-resultados.png)

</details>

> **Atualização para v2.9.0** — Feche o ERP, faça e valide um backup da base v2.8.0. Aplique [15_BAIXAS_PARCIAIS.sql](Data/Migrations/15_BAIXAS_PARCIAIS.sql) uma única vez após a migração 14. Em seguida, aplique [16_STATUS_ESTORNO.sql](Data/Migrations/16_STATUS_ESTORNO.sql). Se já aplicou a 15, execute somente a 16. Use Firebird 3 e `isql -b -n -ch UTF8`. Em caso de falha, restaure o backup antes de repetir. Use o novo executável somente com a base atualizada.

> **Atualização para v2.8.0** — Feche o ERP, faça backup da base v2.7.0 e aplique [14_MOVIMENTOS_FINANCEIROS.sql](Data/Migrations/14_MOVIMENTOS_FINANCEIROS.sql) uma única vez após a migração 13, com Firebird 3 e `isql -b -n -ch UTF8`. O script confirma a estrutura antes de importar os saldos. Em caso de falha, restaure o backup antes de repetir. O [preparo dos testes](Tests/Integracao.md) usa sua própria base.

## Menu principal

![Menu durante o desenvolvimento da v2.8.0 com Estorno de baixa e Histórico financeiro](docs/imagens/menu-estorno.png)

O painel **Financeiro** permite [estornar baixas e consultar o histórico de cada título](#estorno-de-baixa-e-histórico-financeiro).

Pressione **F7**, clique em **Pedidos de venda (F7)** no topo ou acesse **Comercial → Pedidos de venda**. Para acessar o módulo fiscal, pressione **F8** ou clique em **Gerenciar NF-e** no painel **Fiscal**. Para consultar os cadastros, abra **Produtos** ou **Tributação** no painel central. Para unidades e grupos, use o menu **Cadastros**.

Use os botões ou o menu **Financeiro** para abrir a gestão de títulos. Os atalhos de F2 a F6 definem os filtros iniciais dos títulos. Para retornar ao menu, clique em **Fechar** ou pressione **Esc**.

| Atalho | Ação | O que aparece ao abrir |
|---|---|---|
| F2 | Gestão de títulos | Todos |
| F3 | Contas a pagar | Pagamentos |
| F4 | Contas a receber | Recebimentos |
| F5 | Baixa de títulos | Pagamentos e recebimentos em aberto |
| F6 | Preparar boleto | Recebimentos em aberto |
| F7 | Pedidos de venda | Pedidos de todas as situações, sem filtro de emissão |
| F8 | Gerenciar NF-e | Pedidos confirmados e notas de homologação |
| Ctrl+1 | Consulta de NF-e | Pedido, cliente, número ou chave |
| Ctrl+2 | Cancelamento | Autorizadas e demonstração local |
| Ctrl+3 | DANFE | PDF de homologação ou de demonstração |
| Ctrl+4 | Central de rejeições | Histórico por origem, código e período |

F5 e F6 apenas selecionam os títulos disponíveis. Escolha o documento e use o botão correspondente na janela de gestão para executar a operação.

## Cadastros básicos

Abra **Empresas**, **Clientes** ou **Fornecedores** pelo painel central ou pelo menu **Cadastros**. A janela mostra somente os registros da categoria escolhida.

![Cadastro de cliente com dois endereços e indicação do principal](docs/imagens/cadastro-enderecos.png)

- **Novo** abre uma ficha em branco. Informe nome ou razão social e documento. Empresas exigem CNPJ. Clientes e fornecedores aceitam CPF ou CNPJ.
- **Buscar** consulta nome, nome fantasia ou documento. Use o filtro de situação para incluir apenas ativos ou inativos.
- **Editar** ou um duplo clique permite alterar a ficha. Use **Salvar** para gravar ou **Cancelar** para voltar à consulta.
- **Inativar** preserva o cadastro e os vínculos financeiros. Selecione **Inativos** e clique em **Reativar** para voltar a usá-lo.

O mesmo documento pode ser cliente e fornecedor. O banco impede duplicidade na mesma categoria, inclusive entre inativos. O sistema verifica os dígitos de CPF e CNPJ localmente, incluindo o [CNPJ alfanumérico](https://www.gov.br/receitafederal/pt-br/centrais-de-conteudo/publicacoes/perguntas-e-respostas/cnpj/cnpj-alfanumerico.pdf). A inscrição estadual é informativa. O cadastro de empresas ainda não separa os lançamentos financeiros por empresa.

Ao salvar, o sistema destaca o campo incorreto e mantém os dados e endereços em edição. A validação local dos dígitos não confirma a situação cadastral na Receita Federal.

Para bases antigas com dados de demonstração, execute [04_DOCUMENTOS_DEMO.sql](Data/Seeds/04_DOCUMENTOS_DEMO.sql) após o script 02. A correção é opcional para novas instalações e preserva documentos já corrigidos.

### Endereços e consulta de CEP

1. Em **Novo** ou **Editar**, clique em **Adicionar**. Escolha Geral, Fiscal, Cobrança ou Entrega. É possível cadastrar várias entregas.
2. Ao completar oito dígitos, a tela consulta o ViaCEP em segundo plano usando ACBrCEP. A consulta envia apenas o CEP. Confira logradouro, bairro, município, UF e código IBGE. Informe número e complemento. Se o serviço falhar, preencha manualmente ou clique em **Consultar CEP**.
3. Clique em **Aplicar** para voltar à ficha. O primeiro endereço é o principal. Use **Tornar principal** para trocar a referência da grade. Ao remover o principal, o primeiro restante assume essa função.
4. **Salvar** grava a pessoa e os endereços em uma transação. **Cancelar** descarta as alterações pendentes. A remoção de um endereço é definitiva após salvar.

![Endereço de entrega preenchido pelo ACBrCEP](docs/imagens/consulta-cep.png)

A tabela `ENDERECOS` referencia `PESSOAS` e `MUNICIPIOS`. Cada município referencia uma UF em `ESTADOS`. As 27 UFs são carregadas na migração. Municípios são cadastrados conforme o uso. O código IBGE é opcional no preenchimento manual. A aplicação verifica o formato e a consistência com os registros locais.

### Atualização do Firebird

Com o ERP fechado e sem outras sessões usando as tabelas, faça um backup. Execute somente os passos pendentes, na ordem abaixo.

- Banco da v1.1.0 — aplique [02_CADASTROS.sql](Data/Migrations/02_CADASTROS.sql) e depois [03_ENDERECOS.sql](Data/Migrations/03_ENDERECOS.sql).
- Banco com a tabela `PESSOAS` já ampliada pelo script 02 — aplique o script 03.
- Após a migração 03 (inclusive em bases v1.2.0), execute uma única vez [05_PRODUTOS_TRIBUTACAO.sql](Data/Migrations/05_PRODUTOS_TRIBUTACAO.sql). O script 04 é opcional e corrige apenas documentos de demonstração.

- Para pedidos de venda, aplique [07_PEDIDOS_VENDA.sql](Data/Migrations/07_PEDIDOS_VENDA.sql) e depois [08_SITUACAO_PEDIDOS.sql](Data/Migrations/08_SITUACAO_PEDIDOS.sql) uma única vez. Se o script 07 já foi aplicado, execute somente o 08. Os pedidos existentes começam como rascunhos.

Use o isql do Firebird com `-ch UTF8 -b -n`. O script 03 cria as tabelas, confirma o esquema e depois transfere os endereços preenchidos como principais antes de remover as colunas antigas. Se ocorrer erro, interrompa a atualização e restaure o backup antes de repetir a migração. O executável anterior exige o esquema antigo.

### Dependências da consulta de CEP

Inclua ACBrCEP e suas dependências no caminho de bibliotecas do Delphi. Para Win32, execute [PrepararOpenSSL.ps1](Scripts/PrepararOpenSSL.ps1) no PowerShell a partir da raiz do projeto. O script copia as bibliotecas de 32 bits fornecidas pelo ACBr para a pasta do executável. Ajuste `-Origem` para o caminho local e use `-Configuracao Release` para a versão de distribuição.

```powershell
.\Scripts\PrepararOpenSSL.ps1 -Origem 'C:\ACBr\DLLs\OpenSSL\3.1.3\x86'
```


## Produtos e tributação (v1.3.0)

O menu **Cadastros** abre quatro opções na mesma janela modal. Use o seletor **Cadastro** para alternar entre elas. Finalize ou cancele a edição antes de trocar de cadastro.

1. **Unidades de medida** — confira as siglas UN, KG e CX incluídas pelo script 05. Para incluir outra, use de um a seis caracteres alfanuméricos.
2. **Grupos tributários** — crie um grupo para os produtos que compartilham as mesmas regras.
3. **Produtos** — informe código, descrição, unidade, preço, origem, NCM e grupo. CEST e GTIN são opcionais. O sistema verifica o dígito do GTIN e impede duplicidade de código ou GTIN. Para retirar um item da consulta tributária, edite a situação para **Inativo**.
4. **Tributação** — selecione o grupo, o regime, a operação e as UFs de origem e destino. Informe CFOP, alíquota de ICMS e o campo habilitado pelo regime (CST ou CSOSN). A data final é inclusiva. Deixe-a vazia para vigência aberta. Encerre a regra anterior antes de criar outra com a mesma combinação.

Use **Buscar** ou Enter para filtrar, **Novo** para incluir e **Editar** ou duplo clique para alterar. Após salvar, a grade seleciona o registro gravado.

### Consulta de produtos

Ao selecionar um produto, confira a unidade, o preço de venda, a situação e o grupo tributário na ficha.

![Produto de Demonstração ativo com preço de R$ 150,00](docs/imagens/produtos.png)

### Consulta de regras tributárias

![Cadastro de regras tributárias com venda de SP para SP](docs/imagens/regras-tributarias.png)

Busque o CFOP **5102** para conferir a venda de SP para SP. A grade exibe a alíquota de ICMS como **18,00%** e a ficha mostra **18,00** no campo de edição.

A configuração cobre compras, vendas e respectivas devoluções nacionais. O cadastro verifica formatos e consistência interna. Confira os códigos nas tabelas oficiais antes de utilizar o perfil de teste fiscal.

A view `VW_PRODUTO_TRIBUTACAO` relaciona produtos ativos às regras de seu grupo. Para consultar a vigência de uma operação, use parâmetros com o tipo correspondente a cada coluna.

```sql
SELECT CFOP, CST, CSOSN, ALIQUOTA
FROM VW_PRODUTO_TRIBUTACAO
WHERE PRODUTO_ID = :PRODUTO AND REGIME = :REGIME AND OPERACAO = :OPERACAO
  AND UF_ORIGEM = :ORIGEM AND UF_DESTINO = :DESTINO
  AND INICIO <= :DATA_OPERACAO AND (FIM IS NULL OR FIM >= :DATA_OPERACAO)
```

### Dados de demonstração de produtos e tributação

Após o script 05, execute [06_PRODUTOS_TRIBUTACAO_DEMO.sql](Data/Seeds/06_PRODUTOS_TRIBUTACAO_DEMO.sql) com `isql -ch UTF8 -b` apenas em bases de demonstração. Em **Cadastros → Produtos**, busque **PROD001** (Produto de Demonstração, UN, R$ 150,00). Em **Cadastros → Tributação**, busque **Mercadorias para Revenda** para conferir a venda SP → SP no regime normal, com início em 01/01/2026, CFOP 5102, CST 00 e ICMS de 18,00%. Os valores são ilustrativos.

O script reutiliza a unidade e o grupo. Se já houver produto com o mesmo código ou GTIN, preserva o cadastro existente. Se houver regra para a mesma combinação com vigência sobreposta, mantém a regra existente.

Em uma cópia de teste recém-migrada, execute [Teste_Produtos_Tributacao.sql](Data/Tests/Teste_Produtos_Tributacao.sql) pelo isql. Confira as nove mensagens de verificação. O script executa rollback dos dados de teste, mas os contadores de identidade podem avançar.

## NF-e em homologação

### Central fiscal · v2.6.0

Os quatro atalhos abrem consultas locais. Marque as datas para filtrar pelo dia de emissão do pedido ou, nas rejeições, pelo dia do evento. Os dois limites são inclusivos. **Limpar** remove os filtros.

1. Em **Consulta de NF-e**, confira a situação, a chave e o protocolo. Use **Consultar na SEFAZ** para atualizar uma nota elegível em homologação. **Gerenciar NF-e** abre o pedido no fluxo do F8.
2. Em **Cancelamento**, confira a chave da nota autorizada e informe de 15 a 255 caracteres antes de confirmar. A consulta remota e o cancelamento exigem certificado configurado.
3. Em **DANFE**, gere o PDF pelo XML autorizado. Para testar sem certificado, use o pedido DEMO do script 11. O PDF de demonstração pode ser reaberto pelo histórico local.
4. Em **Central de rejeições**, filtre por LOCAL ou HOMOLOGACAO. A situação exibida corresponde ao evento. Uma duplicidade pode manter a nota pendente. Confira a orientação antes de agir.

Para testar sem certificado, use Ctrl+1 no pedido DEMO, abra a prévia e simule 203, 204 ou 539. Confira o evento em Ctrl+4. Em Ctrl+2 a simulação de cancelamento é apenas uma confirmação em tela, sem gravação, alteração do pedido ou transmissão. A central reutiliza as tabelas dos scripts 10 e 12.

#### Consulta de NF-e · Ctrl+1

![Consulta do pedido 3 em modo DEMO com origem local e acesso à prévia XML](docs/imagens/central-consulta-nfe.png)

#### Cancelamento · Ctrl+2

![Pedido de demonstração com a opção Simular cancelamento](docs/imagens/central-cancelamento.png)

#### DANFE · Ctrl+3

![Seleção do pedido para abrir o DANFE de demonstração em PDF](docs/imagens/central-danfe.png)

#### Central de rejeições · Ctrl+4

![Histórico local dos códigos 203, 204 e 539 com detalhes da duplicidade de chave](docs/imagens/central-rejeicoes.png)

A captura é anterior à correção que eliminou a repetição do código e da orientação no painel de detalhes.

### Gerenciamento de NF-e

Abra **Fiscal → Gerenciar NF-e** ou pressione **F8**. A janela é modal e usa ACBrNFe, modelo 55, leiaute 4.00. O ambiente está fixado em homologação.

### Módulo fiscal em imagens

O pedido 3 ilustra uma venda de duas unidades de PROD001 por R$ 300,00. O exemplo funciona sem certificado e sem transmissão à SEFAZ.

#### 1. Selecionar o pedido e conferir o XML

Em **Gerenciar NF-e (F8)**, selecione a empresa e o pedido confirmado. O pedido 3 aparece como **SEM NOTA**. A mensagem verde indica que os dados foram conferidos para a prévia local. Sem certificado configurado, a assinatura e o envio ficam desabilitados.

![Gestão de NF-e em homologação com o pedido 3 de R$ 300,00 selecionado e a prévia local habilitada](docs/imagens/fiscal-gestao.png)

Clique em **Prévia XML**. O cabeçalho resume a venda. **Copiar XML** e **Salvar XML** preservam o conteúdo original, sem as cores e a numeração da tela.

Clique em **Validar estrutura XSD** para verificar o leiaute 4.00. A mensagem em verde indica que a estrutura passou na validação local com assinatura opcional. A autorização da SEFAZ é uma etapa separada.

![Prévia XML do pedido 3 com total de R$ 300,00 e resultado da validação estrutural XSD](docs/imagens/fiscal-xsd.png)

#### 2. Visualizar o DANFE de demonstração

Na prévia, clique em **DANFE demo (PDF)** para abrir o documento no leitor padrão. Confira os produtos, as quantidades e os totais. A página reproduzida abaixo traz a marca de homologação e o aviso de ausência de autorização.

<details>
<summary>Ver a página completa do DANFE de demonstração</summary>

![DANFE de demonstração do pedido 3 em ambiente de homologação, sem valor fiscal](docs/imagens/fiscal-danfe.png)

</details>

#### 3. Simular rejeições

Escolha um cenário na prévia e clique em **Simular rejeição**. O ERP apresenta o motivo e sugere uma ação. A simulação é local e preserva o pedido.

**203 — Emitente não habilitado.** Confira se o emitente está habilitado para emitir NF-e na UF e no ambiente selecionados.

![Simulação local da rejeição 203 com orientação sobre a habilitação do emitente](docs/imagens/fiscal-simulacao.png)

<details>
<summary>204 — Duplicidade de NF-e</summary>

Consulte a chave da nota e confira o protocolo antes de considerar um novo envio.

![Simulação da rejeição 204 com orientação para consultar a chave e o protocolo](docs/imagens/fiscal-rejeicao-204.png)

</details>

<details>
<summary>539 — Duplicidade com chave diferente</summary>

Compare o CNPJ, a série, o número e a chave com os da nota já registrada para identificar a divergência.

![Simulação da rejeição 539 com orientação para comparar as chaves de acesso](docs/imagens/fiscal-rejeicao-539.png)

</details>

#### 4. Consultar o histórico de validações

Abra **Histórico local** na prévia ou **Histórico de testes locais** na tela fiscal. A grade mostra os eventos mais recentes primeiro. Selecione uma linha para consultar o emitente, o resultado e a orientação. No exemplo, a rejeição simulada 539 está selecionada.

![Histórico do pedido 3 com os indicadores de resultado e o painel de detalhes da rejeição 539](docs/imagens/fiscal-historico.png)

#### 5. Reabrir o DANFE

Selecione a linha **DANFE de demonstração**. Se o arquivo original estiver disponível, clique em **Reabrir DANFE (PDF)** para consultá-lo no leitor padrão.

![Registro de PDF gerado selecionado com o nome do arquivo e o botão Reabrir DANFE habilitado](docs/imagens/fiscal-reabrir-danfe.png)

### Preparação

1. Faça backup do Firebird. Após o script 08, execute [10_MODULO_FISCAL.sql](Data/Migrations/10_MODULO_FISCAL.sql) uma vez com `isql -b -n -ch UTF8`. O script 09 é opcional para demonstração.
2. Instale ACBrNFe e ACBrNFeDANFeFPDF com as dependências Win32, biblioteca de assinatura e schemas atualizados. Configure no Windows o certificado do emitente com chave privada e confira o acesso à homologação da UF.
3. Inclua ou atualize a seção abaixo ao `config.ini` local, preservando a seção Firebird. Ajuste UF, série e primeiro número disponível e preencha o número de série do certificado Windows. Mantenha o arquivo fora do controle de versão.

```ini
[Fiscal]
UF=SP
NumeroSerie=
Serie=1
NumeroInicial=1
Schemas=C:\ACBr\Exemplos\ACBrDFe\Schemas\NFe
```

4. Cadastre empresa ativa com CNPJ e IE e cliente ativo sem IE com CPF ou CNPJ válido. Informe endereço principal completo para ambos, incluindo CEP e código IBGE. Confirme o pedido pelo F7. Os dados fictícios do projeto exigem revisão antes de qualquer envio.

### Bibliotecas XML do ACBr (Win32)

Antes de abrir o ERP, execute na raiz do projeto os comandos para a configuração desejada. O [script PrepararLibXml2](Scripts/PrepararLibXml2.ps1) copia as DLLs x86 de `C:\ACBr\DLLs\LibXml2\x86` para a pasta do executável. Use `-Origem` para indicar outra instalação. O script preserva bibliotecas diferentes e avisa em caso de conflito.

```powershell
.\Scripts\PrepararLibXml2.ps1 -Configuracao Debug
.\Scripts\PrepararLibXml2.ps1 -Configuracao Release
```

Se aparecer “XmlNode não pode ser nulo”, encerre o ERP, confira as bibliotecas na pasta da configuração ativa e inicie um novo processo. A prévia também depende da LibXml2.

### Prévia local sem certificado

Em uma base de demonstração com os scripts 06, 08 e 10, aplique [11_NFE_DEMO.sql](Data/Seeds/11_NFE_DEMO.sql) com `isql -ch UTF8 -b -n`. O marcador `[DEMO-NFE-001]` evita duplicar o pedido ao repetir o script.

1. Abra **Fiscal → Gerenciar NF-e (F8)** e selecione **EMITENTE DEMO NF-E LTDA**.
2. Escolha na grade o pedido de **CLIENTE DEMO NF-E** com duas unidades de PROD001, total de R$ 300,00.
3. Confira o aviso de pré-requisitos. A tela verifica endereços principais, documentos, produtos, valores e regra fiscal. O indicador do certificado verifica a configuração local, sem testar a validade.
4. Clique em **Prévia XML**. Confira o ambiente 2, o modelo 55 e os itens. O número 1 e a chave são ilustrativos. A prévia não grava nota, não reserva numeração, não assina e não se comunica com a SEFAZ.
5. Use **Validar estrutura XSD** para conferir o XML original com MSXML 6.0 no Windows. A tela informa o resultado ou o primeiro erro encontrado. Confira o caminho `Schemas` da seção `[Fiscal]` se faltarem arquivos.
6. **Copiar XML** e **Salvar XML** usam o conteúdo original sem numeração ou realce. O arquivo é salvo em UTF-8. Trate o XML como dado privado.

A visualização apresenta o resumo, a indentação e as cores somente na tela. O validador usa `nfe_v4.00.xsd` com uma cópia temporária de `leiauteNFe_v4.00.xsd` que permite omitir apenas a assinatura direta de `TNFe`. Os arquivos instalados ficam intactos. O resultado verifica a estrutura da prévia, sem comprovar validade fiscal, assinatura ou autorização. A emissão assinada mantém a validação original pelo ACBr.

A demonstração usa dados fictícios de São Paulo e bloqueia assinatura e envio. Para o fluxo com certificado, use cadastros próprios e outro pedido.

### DANFE, simulações e histórico local

Depois do script 10, execute [12_VALIDACOES_FISCAIS.sql](Data/Migrations/12_VALIDACOES_FISCAIS.sql) uma única vez com `isql -ch UTF8 -b -n`. Para incluir o exemplo opcional, use o script 11. As ações abaixo funcionam sem certificado e sem comunicação com a SEFAZ.

1. Pressione **F8**, escolha a empresa e o pedido confirmado de demonstração e abra **Prévia XML**.
2. Clique em **Validar estrutura XSD**. O histórico registra sucesso, erro de estrutura ou impossibilidade de concluir a validação.
3. Clique em **DANFE demo (PDF)**. O ACBrNFeDANFeFPDF usa a prévia de homologação sem protocolo. O arquivo abre no leitor padrão e fica em `%LOCALAPPDATA%\ERPFinanceiro\Homologacao\Demonstracao`. A marca de demonstração identifica o documento sem valor fiscal. O PDF contém dados cadastrais e deve permanecer privado.
4. Selecione um cenário e clique em **Simular rejeição**. A mensagem mostra o motivo e a orientação. A escolha é manual e não indica um erro detectado no XML.
5. Abra **Histórico local** na prévia ou **Histórico de testes locais** na tela fiscal. A grade exibe os eventos mais recentes primeiro. Selecione uma linha com o mouse ou as setas para ver o emitente, os detalhes e a orientação correspondente. O resultado traz texto e cor. Verde indica estrutura compatível, azul indica PDF gerado, vermelho identifica rejeição simulada ou estrutura inválida e âmbar indica validação não concluída.
6. Selecione **DANFE de demonstração** e clique em **Reabrir DANFE (PDF)** para abrir o arquivo original no leitor padrão. Se o arquivo tiver sido movido ou excluído, o histórico permanece disponível e o botão fica desabilitado. Gerar outra prévia cria um novo registro.

| Cenário simulado | Ação sugerida |
|---|---|
| 203 — Emitente sem habilitação | Conferir o credenciamento do emitente na UF e no ambiente selecionado. |
| 204 — Duplicidade | Consultar a chave e verificar o protocolo. |
| 539 — Duplicidade com chave diferente | Comparar emitente, série, número e chave antes de qualquer reenvio. |

Os códigos seguem o [Manual de Orientação do Contribuinte, Anexo I](https://hom.nfe.fazenda.gov.br/Portal/exibirArquivo.aspx?AspxAutoDetectCookieSupport=1&conteudo=8Jb+bFd3mdM%3D). A tabela `FISCAL_TESTES` guarda apenas eventos locais. Essas ações não alteram a situação comercial, não reservam número e não alimentam o histórico de transmissões. O botão **DANFE PDF** da tela fiscal continua exclusivo para notas autorizadas.

### Fluxo de teste

- **Status da SEFAZ** consulta o serviço de homologação da UF configurada.
- **Gerar e validar** monta, assina e valida o XML localmente. Confira com **Exportar XML** antes de transmitir. A validação local ainda exige o certificado.
- **Enviar NF-e** pede confirmação e transmite os dados à SEFAZ. A tela mostra código, motivo e histórico. Corrija o cadastro ou regra indicado na rejeição e gere novamente quando disponível.
- **Consultar** verifica a chave após uma resposta incerta. Uma pendência ou duplicidade exige conciliação. Se a consulta não resolver, confira a chave no ambiente de homologação antes de intervir na base. O sistema bloqueia reenvio automático.
- **DANFE PDF** fica disponível para nota autorizada. XML exportado e PDF ficam em `%LOCALAPPDATA%\ERPFinanceiro\Homologacao`. Restrinja o acesso à pasta e aos backups.
- **Cancelar NF-e** exige justificativa e confirmação. O cancelamento fiscal preserva o pedido. Cancele o pedido separadamente se necessário.

### Limites do perfil de demonstração

Uma nota por pedido, venda interna presencial de mercadoria nacional, cliente consumidor final sem IE e regime normal. O sistema procura a regra vigente na emissão para CFOP 5102 e CST 00, calcula ICMS por item e usa PIS/COFINS 99 zerados, pagamento em dinheiro à vista ou crédito da loja a prazo e sem frete. A numeração é local por empresa e série. Use uma série exclusiva para o teste. A versão não calcula IBS/CBS, não contempla todos os cenários tributários e não oferece emissão em produção. A autorização depende da validação da SEFAZ.

## Pedidos de venda (v1.4.0)

Abra **Comercial → Pedidos de venda**, clique no botão do topo ou pressione **F7**. A janela é modal. Combine número ou nome do cliente, situação e período de emissão. Marque **Emissão de** para definir o início e **Emissão até** para definir o fim. Os limites são opcionais e inclusivos. Para pesquisar um dia, marque a mesma data nos dois campos. Clique em **Buscar** para aplicar ou em **Limpar** para voltar à lista completa.

Na consulta, a ficha mostra os dados em modo de leitura. O resumo conta produtos distintos e soma quantidades por unidade de medida. Duas linhas do mesmo produto com 2 UN e 3 UN representam um produto e 5 UN. A situação aparece por escrito e em cores, com orientação sobre as ações disponíveis.

1. Clique em **Novo pedido**, escolha um cliente ativo e confira a data de emissão.
2. Selecione um produto ativo. A tela sugere o preço atual do catálogo. Informe a quantidade (até três casas decimais) e o preço unitário (até duas) sem separador de milhar. Clique em **Adicionar** para incluir a linha.
3. Para ajustar uma linha, use duplo clique e depois **Aplicar**. **Remover** retira a linha da edição. **Descartar edição** abandona as mudanças do pedido.
4. Clique em **Salvar rascunho**. O pedido recebe um número e os preços ficam registrados nos itens. O total soma os subtotais arredondados individualmente para centavos.
5. **Confirmar pedido** bloqueia a edição. **Cancelar pedido** encerra um rascunho ou pedido confirmado e mantém o histórico. O cancelamento é definitivo.

### Baixas parciais e saldo por título

1. Em **Financeiro → Gestão de títulos**, selecione uma conta a pagar ou a receber e clique em **Baixar título**.
2. Marque **Informar baixa parcial** e digite o valor com vírgula e até duas casas decimais. Confira a prévia e clique em **Revisar baixa**. Sem a marcação, a baixa quita o total atualizado.
3. Para um título de R$ 100,00 sem juros, registre R$ 40,00. O filtro **Parcial** deve mostrar R$ 60,00 de saldo. Quite os R$ 60,00 e estorne a última baixa. O título volta a **Parcial** com R$ 60,00 em aberto.
4. Confira cada lançamento no histórico. Em pedidos, o resumo considera apenas o principal amortizado. Uma baixa ativa bloqueia o cancelamento do pedido. A preparação de boleto fica indisponível para títulos parciais.

**Pago** inclui juros. **Saldo** mostra o principal em aberto. Cada pagamento cobre primeiro os juros devidos. Os juros seguintes incidem sobre o principal restante, a 0,33% ao dia de atraso, sem cobrar de novo o mesmo período. Juros pendentes não são capitalizados.

#### Exemplo de recebimento e estorno no pedido 3

Na parcela **PV-000003-003**, uma baixa de R$ 60,00 deixa R$ 40,00 em aberto. Como as outras duas parcelas ainda estão abertas, o pedido de R$ 300,00 fica com **20% recebidos** e saldo de R$ 240,00.

![Prévia de baixa parcial na terceira parcela](docs/imagens/baixa-parcial.png)

![Pedido 3 com uma parcela parcial e cancelamento bloqueado](docs/imagens/pedido-baixa-parcial.png)

Ao quitar os R$ 40,00 restantes, o saldo da parcela chega a zero. As prévias de baixa e quitação foram capturadas antes dos ajustes visuais finais.

![Quitação do saldo de R$ 40,00](docs/imagens/quitacao-saldo.png)

O histórico mostra dois ciclos de baixa e estorno, do mais recente para o mais antigo. No último ciclo, a baixa de R$ 40,00 e a quitação de R$ 60,00 foram estornadas em ordem inversa. A coluna **Saldo após** permite conferir cada etapa.

![Histórico da terceira parcela com o saldo após cada movimento](docs/imagens/historico-baixas-parciais.png)

Com os dois estornos concluídos, a terceira parcela volta a exibir **A vencer**, com R$ 100,00 em aberto e 0% do principal quitado.

![Título reaberto com saldo integral e botão Baixar título habilitado](docs/imagens/saldo-titulos.png)

### Estorno de baixa e histórico financeiro

1. Abra **Financeiro → Estorno de baixa**. A consulta inicia em **Com baixa ativa**. Selecione a conta a pagar ou a receber e clique em **Estornar baixa**.
2. Confira documento, pessoa, número da última baixa, juros e valor baixado. Informe a justificativa no campo com contador de até 250 caracteres. **Revisar estorno** fica desabilitado se o texto estiver vazio ou contiver apenas espaços. Clique em **Revisar estorno** e confira a justificativa antes de clicar em **Confirmar estorno**. Para sair sem alterar o título, use **Voltar**. O estorno desfaz a última baixa ativa e mantém o vencimento. Não transfere dinheiro, cancela boletos ou altera a NF-e.
3. O título reaberto sai do filtro **Baixado**. Selecione **Todas** e clique em **Buscar** para consultá-lo. Em **Pedidos de venda → Consultar títulos**, feche a consulta para atualizar o saldo. Com uma única baixa de R$ 100,00 em um pedido de R$ 300,00, o estorno devolve o saldo a R$ 300,00. Outras baixas mantêm o bloqueio de cancelamento.
4. Abra **Financeiro → Histórico financeiro**, selecione o documento e clique em **Histórico**. Filtre por tipo de movimento e selecione uma linha na grade para consultar os detalhes. A coluna **Operação** combina cor e texto. Ao selecionar **Estorno**, o painel inferior mostra a justificativa e o número do registro de origem. O registro de migração mostra o estado inicial na data de importação. A data de pagamento original aparece separadamente quando disponível. Cada estorno referencia a baixa ou o saldo migrado correspondente.

#### Exemplo com a primeira parcela do pedido 3

A parcela **PV-000003-001** foi baixada por R$ 100,00, sem juros. Antes de confirmar o estorno, confira a parcela e o motivo informado.

![Confirmação do estorno da parcela 1 de 3 do pedido 3](docs/imagens/estorno-confirmacao.png)

Após o estorno, a parcela sai da lista de títulos baixados. Os valores no rodapé passam a corresponder ao novo título selecionado.

![Mensagem de reabertura do título após estorno](docs/imagens/estorno-sucesso.png)

Como essa era a única parcela recebida, o saldo do pedido voltou a R$ 300,00 e o botão **Cancelar pedido** ficou disponível.

![Pedido 3 confirmado com zero de três parcelas recebidas](docs/imagens/pedido-apos-estorno.png)

No histórico, o estorno **#6** aponta para o saldo migrado **#3**. Uma nova baixa gerou o registro **#7** e preservou a justificativa anterior. As capturas mostram etapas da validação antes do ajuste final de largura das janelas.

![Grade do histórico financeiro com o estorno selecionado e sua justificativa](docs/imagens/historico-financeiro-grade.png)

<details>
<summary>Conferir os três registros na visualização anterior do histórico</summary>

![Histórico da parcela com a nova baixa, o estorno e a migração](docs/imagens/historico-financeiro-nova-baixa.png)

</details>

### Gerar contas a receber pelo pedido

Antes de usar a v2.7.0 em uma base v2.6.0, faça backup e aplique [13_PEDIDO_FINANCEIRO.sql](Data/Migrations/13_PEDIDO_FINANCEIRO.sql) uma única vez após o script 12, com Firebird 3 e `isql -b -n -ch UTF8`. Os títulos antigos permanecem manuais.

1. Em **Pedidos de venda (F7)**, selecione um pedido confirmado sem financeiro. A confirmação comercial mantém a geração de títulos como uma ação separada.
2. Clique em **Gerar financeiro**. À vista gera um título em aberto com vencimento na emissão. A prazo aceita de 1 a 120 parcelas. Para parcela única a prazo, escolha uma data posterior à emissão. Para várias, escolha um intervalo fixo de 1 a 365 dias.
3. Confira os vencimentos e o total antes de confirmar. Em R$ 100,00 divididos em três parcelas, a última recebe o centavo restante. Cada parcela deve valer ao menos R$ 0,01.
4. Use **Consultar títulos** para abrir a gestão financeira filtrada pelo pedido. Em F2, use os filtros **Origem** e **Pedido**. Ao fechar a consulta, F7 reflete as baixas parciais ou totais.
5. A coluna **Financeiro** indica a situação por cor e texto. O painel mostra o principal recebido, o saldo em aberto, as parcelas recebidas e o percentual em valor, sem juros. Antes da geração, os valores financeiros aparecem como traços.
6. A primeira baixa desabilita **Cancelar pedido**. O cancelamento confirmado do pedido cancela seus títulos em aberto na mesma transação. Enquanto houver baixa sem estorno, o pedido permanece confirmado e as demais parcelas continuam em aberto.

Em homologação, gere o financeiro antes da NF-e. O exemplo usa dinheiro para pagamento à vista e crédito da loja para venda a prazo. Sem financeiro, mantém a hipótese original de dinheiro à vista. A geração a prazo fica bloqueada quando já existe NF-e vinculada. A geração financeira não transmite a nota nem movimenta estoque.

### Integração Comercial × Financeiro

Em **Gerar financeiro**, confira a prévia antes de gravar. A tela abaixo mostra a opção à vista para o pedido 3.

![Prévia de um título de R$ 300,00 com vencimento na emissão](docs/imagens/pedido-gerar-financeiro.png)

Para demonstrar a venda **a prazo**, o mesmo pedido foi gravado em três parcelas de R$ 100,00. **Consultar títulos** abre apenas as parcelas desse pedido.

![Pedido 3 com três títulos a vencer e intervalo de 30 dias](docs/imagens/pedido-titulos.png)

Na gestão de títulos, a coluna **Origem** distingue lançamentos manuais dos gerados por pedido. A primeira parcela do pedido 3 aparece como **Baixado**. Os valores do rodapé correspondem ao título manual selecionado.

![Gestão de títulos com a primeira parcela baixada e duas a vencer](docs/imagens/pedido-baixa.png)

Ao voltar a **Pedidos de venda**, o resumo mostra R$ 100,00 recebidos (33,33%) e R$ 200,00 a receber. A coluna **Financeiro** destaca o recebimento parcial e **Cancelar pedido** fica desabilitado.

![Resumo financeiro do pedido 3 após a baixa de uma das três parcelas](docs/imagens/pedido-resumo-financeiro.png)

### Pedido de demonstração

Em uma base de demonstração, após os scripts 06, 07 e 08, execute [09_PEDIDO_VENDA_DEMO.sql](Data/Seeds/09_PEDIDO_VENDA_DEMO.sql) com `isql -ch UTF8 -b`. O script cria um rascunho com a data de execução para CLIENTE EXEMPLO LTDA, com duas unidades de PROD001 a R$ 150,00 cada. O Firebird gera o número. Para localizar o pedido, use **Limpar** e filtre por **Rascunho**.

Mantenha o prefixo `[DEMO-PV-001]` na observação. O script usa esse marcador para preservar o pedido em reexecuções, inclusive após confirmação ou cancelamento.

### Rascunho, confirmação e cancelamento

As confirmações usam **Sim** e **Não**, com **Não** selecionado por padrão.

**Rascunho.** O filtro de emissão localiza o pedido nº 1. Confira as duas unidades de PROD001 a R$ 150,00 cada. Use **Editar** para corrigir o pedido antes de confirmar.

![Pedido em rascunho com filtro de emissão e total de R$ 300,00](docs/imagens/pedido-rascunho.png)

**Confirmação.** Clique em **Confirmar pedido**. O aviso informa que os itens ficarão bloqueados. Escolha **Sim** para prosseguir ou **Não** para manter o rascunho.

![Confirmação do pedido nº 2 com as opções Sim e Não](docs/imagens/pedido-confirmacao.png)

**Pedido confirmado.** No exemplo do pedido nº 1, a situação aparece em verde na ficha. Os botões **Editar** e **Confirmar pedido** ficam desabilitados. Os itens e o total de R$ 300,00 permanecem disponíveis para consulta.

![Pedido confirmado com duas unidades e edição bloqueada](docs/imagens/pedido-confirmado.png)

**Cancelar pedido.** Confira o número exibido antes de prosseguir. Escolha **Não** para manter o pedido como está ou **Sim** para cancelá-lo definitivamente.

**Pedido cancelado.** A ficha mostra **CANCELADO** em vermelho e fica disponível apenas para consulta. O histórico preserva as duas unidades de PROD001 a R$ 150,00 cada, com total de R$ 300,00.

![Pedido cancelado com os itens preservados e as ações de edição, confirmação e cancelamento desabilitadas](docs/imagens/pedido-cancelado.png)

**Teste manual** — adicione duas unidades de PROD001 a R$ 150,00 e uma segunda linha de 1,5 unidade a R$ 9,99. Confira R$ 314,99, salve e pesquise pelo número. Confirme o pedido, confira o bloqueio de edição e teste o cancelamento apenas em uma base de demonstração.

Para testes de banco, use uma cópia com cliente ativo e PROD001 ativo. Execute [Teste_Pedidos_Venda.sql](Data/Tests/Teste_Pedidos_Venda.sql) e [Teste_Situacao_Pedidos.sql](Data/Tests/Teste_Situacao_Pedidos.sql). Os resultados esperados são duas linhas de itens somando 314,99 no primeiro teste e nove cenários no segundo. Ambos executam rollback, mas a sequência de IDs pode avançar.

## Gestão de contas a pagar e a receber

### 1. Consultar os títulos

Selecione uma linha para conferir o original, o pago acumulado, os juros pendentes, o saldo principal, o total em aberto e a porcentagem quitada no rodapé. A seleção acompanha o documento após a baixa ou o estorno. Se ele sair do filtro, uma mensagem identifica o documento e orienta a consulta. Para limitar a consulta por vencimento, marque a caixa de cada data que deseja usar e clique em **Buscar**.

![Consulta geral com a NF-1001 vencida e a FAT-502 a vencer](docs/imagens/abertos.png)

### 2. Planejar pagamentos

Selecione **A pagar** e **A vencer** e clique em **Buscar**. A fatura FAT-502 vence em 28/12/2026. Como ainda está no prazo, o total permanece em R$ 850,50.

![Filtro de contas a pagar com a fatura do fornecedor e juros de R$ 0,00](docs/imagens/pagar.png)

### 3. Conferir recebimentos em atraso

Combine **A receber** e **Vencido**. Na NF-1001, cinco dias de atraso a 0,33% de juros simples por dia acrescentam R$ 24,75 aos R$ 1.500,00 originais. O total atualizado é **R$ 1.524,75**.

![Conta a receber vencida com juros e total atualizado no rodapé](docs/imagens/receber.png)

### 4. Preparar um boleto

Com um título a receber em aberto, clique em **Preparar boleto**. O ACBrValidador utiliza o CPF ou CNPJ da pessoa vinculada ao título. A imagem abaixo ilustra um teste com um documento inválido. Os dados iniciais corrigidos têm dígitos verificadores válidos.

![Aviso do ACBrValidador sobre o CNPJ de teste](docs/imagens/boleto.png)

O ACBrBoleto carrega o título em memória pelo **valor original** de R$ 1.500,00. Essa etapa ainda não emite nem registra o boleto no banco.

![Confirmação do carregamento da NF-1001 no ACBrBoleto pelo valor original](docs/imagens/titulo.png)

### 5. Confirmar ou cancelar a baixa

Clique em **Baixar título** e confira o documento, a pessoa e o total. Use **Voltar** para cancelar ou **Confirmar baixa** para gravar a data atual, os juros, o valor pago e a situação em uma única transação. Se a atualização falhar, a aplicação desfaz a transação.

### 6. Consultar um título baixado

Na linha com situação **Baixado**, o rodapé mostra o **Valor pago** registrado. Os botões de baixa e de preparo de boleto ficam desabilitados. Para localizar apenas títulos liquidados, escolha **Baixado** no filtro de situação e clique em **Buscar**.

![Exemplo de título baixado com o valor pago e as ações desabilitadas](docs/imagens/consulta.png)

## Como executar no Windows

1. Instale o Delphi 13 com FireDAC, o servidor Firebird local e o cliente Firebird compatível com a arquitetura do executável. Disponibilize os componentes ACBrBoleto, ACBrValidador, ACBrCEP, ACBrNFe e ACBrNFeDANFeFPDF no Delphi.
2. Crie um banco Firebird vazio em `Data/ERP_FINANCEIRO.FDB` com charset UTF8. Execute [01_ESTRUTURA_INICIAL.sql](Data/Migrations/01_ESTRUTURA_INICIAL.sql) uma única vez, confirme a transação e aplique os scripts 02, 03, 05, 07, 08, 10, 12 e 13 conforme a seção de atualização do Firebird.
3. Copie [config.ini.example](config.ini.example) para `config.ini` na raiz do projeto, ao lado do README, em UTF-8. Preencha o modelo abaixo com as credenciais locais. O Git ignora arquivos INI. Mantenha o arquivo privado, pois a senha fica em texto simples. Sem as chaves de login, o programa usa `ERP_FB_USER` e `ERP_FB_PASSWORD`. A variável `ERP_FB_DATABASE` tem prioridade sobre a chave opcional `Database` (caminho absoluto).

   ```ini
   [Firebird]
   User_Name=seu_usuario
   Password=sua_senha
   ```
4. Abra [ERPFinanceiro.dproj](Source/ERPFinanceiro.dproj), selecione Win32 e execute com F9. O caminho padrão pressupõe o executável em `Source/Win32/Debug` ou `Source/Win32/Release`.

## Teste com os dados de exemplo

Se a baixa ocorrer no dia da criação dos dados, confira estes resultados esperados.

| Documento | Operação | Valor original | Juros | Total |
|---|---|---:|---:|---:|
| NF-1001 | Receber, 5 dias de atraso | R$ 1.500,00 | R$ 24,75 | R$ 1.524,75 |
| FAT-502 | Pagar, a vencer | R$ 850,50 | R$ 0,00 | R$ 850,50 |

## Testes automatizados com DUnitX

**374 de 374 testes aprovados** na v2.10.0. As execuções locais registraram zero falhas, erros, testes ignorados ou vazamentos reportados. Desde a v2.9.0, foram adicionados 54 testes unitários e 24 de integração. O selo é estático. A correção visual da consulta vazia foi validada na interface após essas execuções.

| Suíte | Plataforma | Aprovados | Falhas | Erros |
| --- | --- | ---: | ---: | ---: |
| [Unitários](Tests/ERPFinanceiroTests.dproj) | Win32 | 284/284 | 0 | 0 |
| [Integração com Firebird](Tests/ERPIntegracaoFirebird.dproj) | Win64 | 90/90 | 0 | 0 |

### Integração com Firebird e DUnitX

O [projeto Win64](Tests/ERPIntegracaoFirebird.dproj) executa 90 testes de integração independentemente da suíte Win32.

Cada caso acessa uma cópia descartável do banco de demonstração pelo Firebird 3 embarcado. Duas conexões FireDAC permitem verificar a visibilidade de um commit, o efeito de um rollback e conflitos de versão. A suíte também verifica cadastros, pedidos, baixa financeira e histórico fiscal local.

Siga o [roteiro de preparação e execução](Tests/Integracao.md). O console apresenta o resultado e o DUnitX gera um relatório XML no formato NUnit.

![DUnitX com duas conexões Firebird verificadas e 90 testes de integração aprovados](docs/imagens/testes-integracao-firebird-90.png)

### Testes unitários

Na execução local da suíte Win32, o DUnitX registrou **284 testes aprovados de 284**, sem falhas, erros, casos ignorados ou vazamentos reportados. Os 24 casos de injeção de dependências verificam como os serviços interagem com repositórios simulados.

![DUnitX com 284 testes encontrados e 284 aprovados](docs/imagens/testes-dunitx-284.png)

Consulte o [exemplo de injeção de dependências](docs/arquitetura.md#injeção-de-dependências) para comparar a gravação de um pedido na aplicação e nos testes.

<details>
<summary>Execução da v2.3.0 com 110 testes aprovados</summary>

Na execução local da v2.3.0, o DUnitX registrou **110 testes aprovados** em 110 encontrados, sem falhas, erros, casos ignorados ou vazamentos reportados. Os 40 novos casos exercitam as regras da [camada Services](Source/Services) em memória.

![Resultado do DUnitX com 110 testes encontrados e 110 aprovados](docs/imagens/testes-dunitx-110.png)

</details>

<details>
<summary>Execução da v2.2.0 com 70 testes aprovados</summary>

Na v2.2.0, **os 70 testes passaram** na execução local do DUnitX em Windows 32 bits. A suíte inclui 25 novos testes dos modelos e 7 dos filtros de consultas. O console registrou zero falhas, erros, casos ignorados ou vazamentos.

![DUnitX no Windows 32 bits com 70 testes encontrados e 70 aprovados](docs/imagens/testes-dunitx-70.png)

</details>

<details>
<summary>Resultado histórico da v2.1.0 — 38 testes aprovados</summary>

![Execução do DUnitX na v2.1.0](docs/imagens/testes-dunitx.png)

</details>

### Cobertura funcional dos testes unitários

| Unidade de teste | Casos | Comportamento verificado |
| --- | ---: | --- |
| [Documentos](Tests/TestDocumentos.pas) | 9 | Normalização de máscaras, CPF, CNPJ numérico e alfanumérico, dígitos inválidos e restrição de CPF para empresas |
| [Endereços](Tests/TestEnderecos.pas) | 3 | Descrições com campos opcionais e remoção de um endereço preservando o outro |
| [Produtos](Tests/TestProdutos.pas) | 5 | Comprimentos aceitos para GTIN, rejeição de letras em campos numéricos e preservação do zero inicial |
| [Tributação](Tests/TestTributacao.pas) | 7 | Vigência no mesmo dia, posterior ou invertida e compatibilidade de CFOP, CST e origem com o perfil de demonstração |
| [Pedidos](Tests/TestPedidos.pas) | 6 | Subtotal, quantidade fracionada, arredondamento de meio centavo, preço zero e limite de valor |
| [Fiscal](Tests/TestFiscal.pas) | 8 | Formato de CEP e IBGE, correspondência da UF, produto inativo e conferência do total até o centavo |
| [Modelos](Tests/TestModels.pas) | 25 | Documentos por tipo de pessoa, controle de endereços, GTIN, vigência, período, total, juros e numeração de NF-e |
| [Repositórios](Tests/TestRepositories.pas) | 7 | Filtros opcionais, parâmetros de busca, limites de emissão e ordenação de catálogo sem abrir o Firebird |
| [Serviços](Tests/TestServices.pas) | 48 | Cadastros (7), tributação (8), pedidos (10), financeiro (5) e NF-e (18) |
| [Baixas parciais](Tests/TestBaixaFinanceira.pas) | 40 | Amortização, juros, centavos, valores inválidos, reabertura e vencimento após estorno |
| [Estorno](Tests/TestEstornoFinanceiro.pas) | 24 | Situação do título, baixa de origem, justificativa, histórico e falhas do repositório simulado |
| [Parcelamento](Tests/TestParcelamento.pas) | 24 | Centavos, limites, intervalos, datas, estados e elegibilidade para gerar títulos |
| [Injeção de dependências](Tests/TestInjecao.pas) | 24 | Pessoa (4), catálogo (4), pedidos (7), financeiro (3), NF-e (5) e dependência ausente (1) |

A taxa de aprovação mede os casos executados. A cobertura de linhas de código não foi medida.

### Como executar

Abra [ERPFinanceiroTests.dproj](Tests/ERPFinanceiroTests.dproj) no Delphi 13, escolha **Base / Windows 32-bit**, compile com **Project → Build ERPFinanceiroTests** e execute com **Run → Run Without Debugging** (Ctrl+Shift+F9). Confira se o console exibe 284 testes aprovados, sem falhas, erros ou casos ignorados. Pressione Enter para fechar o console.

A suíte usa as unidades do ERP em memória. Se escolher Debug, substitua Base por Debug no caminho do executável. O teste de limite captura uma exceção esperada. Com depuração, o Delphi pode interromper nesse ponto. Use Continue para retornar ao teste.

Após compilar, execute na raiz do projeto pelo PowerShell para obter o código de saída sem pausa.

~~~powershell
.\Tests\Win32\Base\ERPFinanceiroTests.exe -nopause
$LASTEXITCODE
~~~

O código 0 indica sucesso, 1 indica falha na suíte e 2 indica exceção no executor. Confira também a contagem no console. A suíte não conecta ao Firebird, não transmite à SEFAZ e não testa a interface, a geração do XML nem a assinatura. Os [testes SQL](Data/Tests) continuam separados e exigem uma cópia do banco.
