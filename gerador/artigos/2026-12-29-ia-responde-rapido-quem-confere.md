title: A IA responde em segundos. Quem confere se está certo?
summary: Modelos de IA já escrevem consultas que rodam sem erro e devolvem o número errado. O que muda o resultado é o preparo dos dados, e isso se aprende.

Alguém da diretoria pergunta ao assistente de IA quanto a loja vendeu no trimestre. A resposta chega em segundos, bem escrita, com um número redondo. Ninguém na sala sabe que o número está errado, porque nada deu erro.

Esse é um risco sério na área de dados. Uma consulta quebrada avisa. Uma consulta que roda e soma a coisa errada não avisa ninguém.

## O problema aparece em teste

Em 2026, dois pesquisadores fizeram 99 perguntas de negócio a três modelos de IA de ponta, sobre um banco de varejo com 25 tabelas. Quando os modelos viam só a estrutura das tabelas, acertavam perto da metade. Quando recebiam também um documento curto, de cerca de 4 KB, explicando o que cada dado significa, passavam de dois terços.

<figure class="chart" role="img" aria-label="Acerto dos três modelos. Só com a estrutura das tabelas: 50,5%, 46,5% e 45,5%. Com o documento de contexto: 67,7%, 68,7% e 68,7%.">
<p class="cap">Respostas certas em 99 perguntas de negócio</p>
<div class="row"><b>Modelo 1</b><i style="--v:50.5%"><span>50,5%</span></i><i class="on" style="--v:67.7%"><span>67,7%</span></i></div>
<div class="row"><b>Modelo 2</b><i style="--v:46.5%"><span>46,5%</span></i><i class="on" style="--v:68.7%"><span>68,7%</span></i></div>
<div class="row"><b>Modelo 3</b><i style="--v:45.5%"><span>45,5%</span></i><i class="on" style="--v:68.7%"><span>68,7%</span></i></div>
<p class="key"><span>Só a estrutura das tabelas</span><span class="on">Com o documento de contexto</span></p>
</figure>

Duas leituras importam aqui. A primeira é que trocar de modelo quase não mudou o resultado; explicar os dados mudou. A segunda é que, mesmo com a explicação, cerca de três em cada dez respostas continuaram erradas.

Uma ressalva: os autores trabalham em uma empresa que vende esse tipo de camada de contexto, e o teste usou um banco só. Vale como sinal, não como regra.

## Como o número errado nasce

Dois exemplos dos meus projetos abertos, com código no GitHub.

**A venda que aparece duas vezes.** Trabalhei com os dados públicos de Google Analytics de uma loja online. Havia 5.692 eventos de compra no período. Só que 335 eram repetidos e 906 não tinham número de pedido. Depois da limpeza, sobraram 4.451 pedidos. Quem conta as compras direto na tabela bruta acha 28% a mais.

Esta é a consulta mais óbvia para quem só conhece os nomes das colunas. Ela roda e devolve 5.692:

    SELECT COUNT(*) AS compras
    FROM eventos
    WHERE event_name = 'purchase'

E esta é a consulta de quem sabe o que é um pedido. Ela devolve 4.451:

    SELECT COUNT(DISTINCT transaction_id) AS pedidos
    FROM eventos
    WHERE event_name = 'purchase'
      AND transaction_id IS NOT NULL

A diferença são duas linhas de SQL e uma decisão. As 906 compras sem número podem até ser vendas reais, mas não há como saber se alguma está repetida. Eu preferi deixar de fora e informar quantas são. Outra empresa pode decidir diferente. O que não pode é a IA decidir sozinha, sem contar a ninguém.

**A meta que não é igual para todos.** Em um projeto de atendimento com dados sintéticos, um parceiro tinha 88% de nível de serviço. Parece ótimo. Mas o contrato dele pede 90%, e o de outros pede menos. A resposta certa para "quem está fora da meta?" depende de uma tabela de contratos. Se a IA não sabe que essa tabela existe, ela compara todos com a mesma régua e erra sem perceber.

Nos dois casos a IA não falhou em programação. Faltou alguém ter dito o que é um pedido e o que é uma meta.

## O documento que falta em quase toda empresa

O que ajudou os modelos no teste foi um texto comum, escrito por alguém que conhecia os dados. Para os dois exemplos acima, ele começaria assim:

    Pedido
      Uma compra com número de pedido. Conte cada número uma vez só.
      Compras sem número ficam fora do total e são informadas à parte.

    Nível de serviço
      Contatos atendidos dentro do limite de espera do contrato.
      O limite e a meta mudam por parceiro e por canal.
      Sempre cruze com a tabela de contratos. Nunca use uma meta única.

    Cuidados
      A tabela de estoque é uma foto do dia. Não some dias diferentes.
      Faturamento usa a data do pedido, não a data da entrega.

Repare que quase nada disso é técnico. São acordos entre áreas que hoje moram na cabeça de duas ou três pessoas. Escrever esse documento costuma revelar o problema antigo: vendas e financeiro usam a mesma palavra para números diferentes.

O cuidado com o estoque veio do próprio teste. Um dos erros descritos pelos autores foi somar fotos de estoque de datas diferentes. A conta fecha, o total é enorme e não significa nada.

O texto sozinho tem limite. Ele orienta, mas não obriga. Para os números que vão para a diretoria, para o banco ou para o auditor, a definição precisa virar uma medida pronta no modelo de dados, que a IA consulta em vez de recalcular. O texto serve para explorar; a medida pronta serve para decidir.

## O que o mercado está vendo

No mundo, a consultoria Gartner previu em 2025 que 60% dos projetos de IA sem dados preparados seriam abandonados até o fim de 2026. É uma previsão, não uma medição, e vale só para quem não preparou os dados. Na mesma pesquisa, 63% das organizações não tinham, ou não sabiam se tinham, as práticas certas de gestão de dados para IA.

Entre quem trabalha com dados, o relatório anual da dbt Labs, com 363 profissionais, mostra o desequilíbrio: 72% dão prioridade a usar IA para escrever código, e só 24% para testar e monitorar as cargas. Ao mesmo tempo, 71% se preocupam com respostas erradas chegando a quem decide.

No Brasil, a pesquisa TIC Empresas, do Cetic.br, mostra que o uso de IA passou de 13% para 17% das empresas com dez ou mais pessoas entre 2024 e 2025. Nas grandes, chega a 50%. Entre as grandes que ainda não usam, 36% citam falta de gente capacitada e 28% citam a disponibilidade ou a qualidade dos dados.

Ou seja: a ferramenta está acessível. O que falta é dado confiável e gente que saiba prepará-lo.

## O que vale a pena aprender agora

Escrever SQL do zero vale menos do que valia. Saber se o resultado está certo vale mais. Para quem trabalha com dados, eu colocaria a energia em cinco pontos:

1. **Definir antes de calcular.** Escrever, em uma frase, o que conta como venda, cliente ativo ou atraso. E guardar isso onde a IA consiga ler.
2. **Modelar bem.** Tabelas com uma linha por pedido, nomes claros e chaves que funcionam reduzem o espaço para erro, de gente e de máquina.
3. **Testar os dados, não só o código.** Total igual ao da origem, chave sem repetição, valor dentro do esperado. Se falhar, o número não sai.
4. **Controlar o acesso.** Um assistente que lê tudo também mostra tudo. A permissão precisa valer para a pergunta feita em português, não só para o relatório.
5. **Usar IA no próprio trabalho, com revisão.** Ela acelera código, documentação e testes. A conferência continua sendo de quem assina.

## Por onde uma empresa pode começar

Não precisa de um projeto grande. Escolha dez perguntas que a diretoria faz todo mês e responda cada uma à mão, com o número conferido. Esse é o seu gabarito.

Depois faça as mesmas dez perguntas à IA, cada uma escrita de três jeitos, porque as pessoas não perguntam igual. Compare com o gabarito e separe os erros por causa:

- **Definição:** ninguém escreveu o que a palavra significa.
- **Modelo:** a tabela mistura coisas diferentes ou repete linhas.
- **Acesso:** a resposta mostrou algo que aquela pessoa não deveria ver.
- **Pergunta ambígua:** a IA deveria ter perguntado de volta em vez de responder.

Corrija, repita o teste e só então abra para mais gente. Guarde as dez perguntas: elas viram o teste que roda toda vez que alguém muda uma tabela ou troca o modelo de IA.

No fim, você sabe duas coisas que nenhuma apresentação de fornecedor conta: em quais perguntas dá para confiar e quanto falta para as outras.

## Fontes

- [Semantic Layers for Reliable LLM-Powered Data Analytics](https://arxiv.org/pdf/2604.25149), Rumiantsau e Fokeev, 2026
- [Lack of AI-Ready Data Puts AI Projects at Risk](https://www.gartner.com/en/newsroom/press-releases/2025-02-26-lack-of-ai-ready-data-puts-ai-projects-at-risk), Gartner, fevereiro de 2025
- [2026 State of Analytics Engineering Report](https://www.getdbt.com/resources/state-of-analytics-engineering-2026), dbt Labs, abril de 2026
- [TIC Empresas 2025](https://cetic.br/media/docs/publicacoes/2/pt-br/20260831091311/TIC_EMPRESAS_2025_PT_LIVRO.pdf), Cetic.br, 2026
- Projetos abertos: [loja online](https://github.com/vitorchavernue/ecommerce-product-analytics-bigquery) e [atendimento](https://github.com/vitorchavernue/contact-center-sla-powerbi)
