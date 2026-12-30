# Análise de dados da Olist

**FIAP Pós-Tech · Agentes de IA · Tech Challenge, Fase 1**

Esta análise usa dados reais da **Olist**, um marketplace brasileiro, com cerca de **100 mil pedidos feitos entre 2016 e 2018**.

**Objetivo:** encontrar problemas no negócio que possam ser resolvidos por agentes de IA, e usar os dados para justificar cada proposta.

**Como ler:** cada seção corresponde a um agente proposto e traz a **pergunta**, o **resultado** e o **achado**. Não é preciso ver o código para acompanhar. Quem quiser conferir encontra em cada seção um link para o trecho do [`analise.py`](analise.py) que gera aqueles números e gráficos.

**Estrutura:**

1. Preparação e visão geral dos dados
2. Agente de Logística: Radar de Entregas
3. Agente de Reviews: Voz do Cliente
4. Agente de Atendimento: Assistente do Cliente
5. Agente de Retenção: Guardião de Clientes
6. Conclusões
7. Da análise para produção: fontes e fluxo de dados

## 1. Preparação dos dados

<sub>[Ver o código desta seção](analise.py#L38-L57)</sub>

As tabelas estão em arquivos CSV na pasta [`data/`](data/). Elas se conectam entre si: pedidos, clientes, itens, avaliações e produtos.

Carregamos as tabelas principais. Cada pedido tem um código (`order_id`) que permite cruzar as informações entre elas.

> As tabelas de **pagamentos**, **vendedores** e **geolocalização** não entram nesta análise: as perguntas de cada agente são respondidas com pedidos, itens, clientes, avaliações e produtos. Elas aparecem na seção 7, como fontes do sistema em produção.

Convertemos as datas para o formato correto e criamos duas informações novas para cada pedido: **quantos dias a entrega levou** e **se ela atrasou** (chegou depois da data prometida ao cliente).

### 1.1 Visão geral dos dados

<sub>[Ver o código desta seção](analise.py#L59-L85)</sub>

Antes de olhar para cada agente, conferimos o período coberto, o volume ao longo do tempo, a qualidade dos dados (campos vazios) e como as notas se distribuem.

![Pedidos por mês](graficos/01-pedidos-por-mes.png)

```text
Pedidos: 99441
Período: 2016-09-04 a 2018-10-17
```

O volume cresce ao longo de 2017, tem um pico em novembro (Black Friday) e se estabiliza em cerca de 6 a 7 mil pedidos por mês em 2018. Setembro e outubro de 2018 têm poucos pedidos registrados: **na prática, a base termina em agosto de 2018**, o que importa na seção 5.

| campo | vazios | % do total |
| --- | --- | --- |
| data da compra | 0 | 0 |
| aprovação do pagamento | 160 | 0,2 |
| entrega à transportadora | 1.783 | 1,8 |
| entrega ao cliente | 2.965 | 3 |
| prazo prometido ao cliente | 0 | 0 |

Os campos vazios fazem sentido: pedidos cancelados ou ainda não entregues não têm data de entrega. Por isso, **as métricas de atraso usam só pedidos entregues**.

![Distribuição das notas](graficos/02-distribuicao-das-notas.png)

```text
Nota média geral: 4,09
Avaliações com comentário escrito: 41,3 %
```

Quase 6 em cada 10 notas são 5, mas a nota 1 (11,5%) aparece tanto quanto as notas 2 e 3 somadas: quem não gosta tende a avaliar no extremo.

### 1.2 Tempo de entrega e atraso

<sub>[Ver o código desta seção](analise.py#L87-L91)</sub>

```text
Tempo médio de entrega: 12,1 dias
Pedidos entregues com atraso: 7826 (8,1%)
```

**Achado:** a entrega leva em média **12 dias**, e **8,1% dos pedidos entregues chegam atrasados**, cerca de **7.800 pedidos**.

> **Nota sobre os números:** contando todos os pedidos (inclusive os nunca entregues, que não têm como "atrasar"), a taxa cai para 7,9%; por isso usamos só os entregues. Ao longo da análise, o total de atrasados aparece como 7.827 (todos os pedidos), 7.826 (entregues) ou 7.825 (entregues com data de despacho registrada, seção 2.3). São recortes diferentes da mesma informação.

## 2. Agente de Logística: Radar de Entregas

**Proposta:** antecipar atrasos e agir antes que o cliente reclame.

Para justificar esse agente, respondemos três perguntas:
1. O atraso realmente afeta a satisfação do cliente?
2. Onde os atrasos se concentram?
3. Quem causa o atraso: o vendedor ou a transportadora?

### 2.1 O atraso afeta a nota do cliente?

<sub>[Ver o código desta seção](analise.py#L93-L112)</sub>

Comparamos a nota média (de 1 a 5) dos pedidos entregues no prazo com a dos entregues com atraso.

| situação | nota média |
| --- | --- |
| Atrasado | 2,57 |
| No prazo | 4,29 |

![Nota do cliente: no prazo e com atraso](graficos/03-nota-prazo-vs-atraso.png)

Para comparação, a nota média dos pedidos que **nunca foram entregues** (cancelados, indisponíveis ou parados):

```text
Avaliações: 2863 | nota média: 1,75
```

**Achado:** pedidos entregues no prazo têm nota média **4,3**; os atrasados caem para **2,6**, uma queda de cerca de 40%. No gráfico, a nota 1 é a mais comum entre os atrasados, enquanto a nota 5 domina entre os pontuais. Pedidos que nunca chegam ficam ainda pior (**1,8**). **O atraso é um dos principais fatores de insatisfação.**

> No notebook original do grupo, o grupo "no prazo" incluía também os pedidos nunca entregues, o que baixava sua média para 4,2. Separando os grupos, a diferença fica ainda maior.

### 2.2 Onde os atrasos se concentram?

<sub>[Ver o código desta seção](analise.py#L114-L134)</sub>

Calculamos a taxa de atraso por estado do cliente, considerando só pedidos entregues e estados com pelo menos 200 pedidos (para não tirar conclusões de amostras pequenas).

![Taxa de atraso por estado](graficos/04-atraso-por-estado.png)

| estado | pedidos | atraso (%) |
| --- | --- | --- |
| AL | 397 | 23,9 |
| MA | 717 | 19,7 |
| PI | 476 | 16 |
| CE | 1.279 | 15,3 |
| SE | 335 | 15,2 |
| BA | 3.256 | 14 |
| RJ | 12.350 | 13,5 |
| TO | 274 | 12,8 |
| PA | 946 | 12,4 |
| ES | 1.995 | 12,2 |

Alguns exemplos de comentários negativos, para dar contexto:

| comentário |
| --- |
| GOSTARIA DE SABER O QUE HOUVE, SEMPRE RECEBI E ESSA COMPRA AGORA ME DECPCIONOU |
| Péssimo |
| Não gostei ! Comprei gato por lebre |
| Sempre compro pela Internet e a entrega ocorre antes do prazo combinado, que acredito ser o prazo máximo. No stark o prazo máximo já se esgotou e ainda não r... |
| Nada de chegar o meu pedido. |
| recebi somente 1 controle Midea Split ESTILO. Faltou Controle Remoto para Ar Condicionado Consul |
| O produto não chegou no prazo estipulado e causou transtorno, pq programei a viagem de férias do meu filho, baseado no prazo. Moro na Bahia e ele em Cuiabá s... |
| Produto muito inferior, mal acabado. |
| Pedi reembolso e sem resposta até momento |
| Este foi o pedido Balde Com 128 Peças - Blocos De Montar 2 un - R$ 25,00 cada (NÃO FOI ENTREGUE) Vendido e entregue targaryen Tapete de Eva Nº Letras 36 Peça... |

**Achado:** os estados com mais atraso são quase todos do **Norte e Nordeste**. **Alagoas lidera com cerca de 24%**, quase 3 vezes a média nacional, seguida de Maranhão (20%) e Piauí, Ceará e Sergipe (~15–16%). O risco de atraso é previsível pelo destino, o que permite que um agente aja preventivamente.

### 2.3 Quem causa o atraso: vendedor ou transportadora?

<sub>[Ver o código desta seção](analise.py#L136-L169)</sub>

A jornada do pedido tem duas etapas: o **vendedor** despacha o pacote para a transportadora (e tem uma data-limite para isso), e depois a **transportadora** leva o pacote até o cliente.

Para cada pedido atrasado, verificamos: o vendedor despachou depois do prazo dele? Se sim, o atraso começou no vendedor. Se não, o atraso aconteceu no transporte.

```text
Pedidos atrasados analisados: 7825
causa
Transporte (vendedor no prazo)    72,8
Vendedor despachou tarde          27,2
```

Agora comparamos quantos dias cada etapa leva, nos pedidos no prazo e nos atrasados:

| situação | dias no vendedor | dias no transporte |
| --- | --- | --- |
| Atrasado | 5,4 | 25,2 |
| No prazo | 2,5 | 7,4 |

![Origem dos atrasos](graficos/05-origem-dos-atrasos.png)

**Achado:** **72,8% dos atrasos acontecem no transporte** (o vendedor despachou no prazo) e **27,2% começam no vendedor**. Nos pedidos atrasados, o transporte leva em média **25 dias, contra 7 nos pedidos pontuais**, enquanto o tempo no vendedor passa de 2,5 para 5,4 dias. O grande gargalo é o trajeto até o cliente.

> **Limitação:** o conjunto de dados não informa qual transportadora fez a entrega; aqui, "transporte" significa tudo o que acontece depois que o pacote sai do vendedor.

### 2.4 Quais vendedores mais atrasam o despacho?

<sub>[Ver o código desta seção](analise.py#L171-L182)</sub>

Listamos os vendedores com pelo menos 50 pedidos, ordenados pela porcentagem de pedidos despachados com atraso.

```text
Vendedores com 50+ pedidos: 425
Taxa média de despacho atrasado entre eles: 9,2 %
```

| vendedor | pedidos | atraso (%) |
| --- | --- | --- |
| a7f13822ceb966b076af67121f87b063 | 73 | 60,3 |
| a49928bcdf77c55c6d6e05e09a9b4ca5 | 96 | 55,2 |
| 54965bbe3e4f07ae045b90b0b8541f52 | 73 | 53,4 |
| 1ca7077d890b907f89be8c954a02686a | 108 | 50,9 |
| 88460e8ebdecbfecb5f9601833981930 | 246 | 47,6 |
| f4aba7c0bca51484c30ab7bdc34bcdd1 | 108 | 44,4 |
| 23613d49c3ac2bd302259e55c06c050c | 69 | 39,1 |
| b1fc4f64df5a0e8b6913ab38803c57a9 | 107 | 38,3 |
| b14db04aa7881970e83ffa9426897925 | 78 | 37,2 |
| 8e6cc767478edae941d9bd9eb778d77a | 100 | 37 |

**Achado:** entre 425 vendedores com 50+ pedidos, a média de despacho atrasado é de cerca de 9%, mas alguns despacham com atraso em **40% a 60% dos pedidos**. O problema está concentrado em poucos vendedores, o que torna a ação mais simples e barata.

> **Limitação:** em pedidos com mais de um vendedor (cerca de 1% do total), o atraso de despacho é atribuído a todos eles.

**Conclusão para o agente:** o Radar de Entregas deve funcionar em dois modos: **(1) modo transporte**, que prevê risco pelo destino e categoria e avisa o cliente cedo; e **(2) modo vendedor**, que alerta vendedores antes de o prazo de despacho vencer.

## 3. Agente de Reviews: Voz do Cliente

**Proposta:** ler as avaliações em grande volume, classificar o motivo de cada reclamação e apontar produtos e vendedores problemáticos.

Para justificar esse agente, testamos uma classificação simples por palavras-chave e vemos até onde ela consegue chegar.

### 3.1 Preparando os comentários

<sub>[Ver o código desta seção](analise.py#L184-L195)</sub>

Selecionamos as avaliações que têm comentário escrito e padronizamos o texto (letras minúsculas e sem acentos), para que "Não chegou" e "nao chegou" sejam tratados da mesma forma.

```text
Total de comentários escritos: 40977
```

### 3.2 Classificando por temas

<sub>[Ver o código desta seção](analise.py#L197-L214)</sub>

Definimos cinco temas de reclamação e uma lista de palavras-chave para cada um. Um comentário pode pertencer a mais de um tema; os que não se encaixam em nenhum ficam como "Outros".

| nota | comentário | temas |
| --- | --- | --- |
| 5 | Recebi bem antes do prazo estipulado. | Entrega / atraso |
| 5 | Parabéns lojas lannister adorei comprar pela Internet seguro e prático Parabéns a todos feliz Páscoa | Outros |
| 4 | aparelho eficiente. no site a marca do aparelho esta impresso como 3desinfector e ao chegar esta com outro nome...atualizar com a marca correta uma vez que é... | Outros |
| 4 | Mas um pouco ,travando...pelo valor ta Boa. | Outros |
| 5 | Vendedor confiável, produto ok e entrega antes do prazo. | Entrega / atraso |
| 2 | GOSTARIA DE SABER O QUE HOUVE, SEMPRE RECEBI E ESSA COMPRA AGORA ME DECPCIONOU | Outros |
| 1 | Péssimo | Qualidade / defeito |
| 5 | Loja nota 10 | Outros |
| 5 | obrigado pela atençao amim dispensada | Outros |
| 5 | A compra foi realizada facilmente. A entrega foi efetuada muito antes do prazo dado. O produto já começou a ser usado e até o presente, sem problemas. | Entrega / atraso |

### 3.3 Do que reclamam os clientes insatisfeitos?

<sub>[Ver o código desta seção](analise.py#L216-L249)</sub>

Contamos os temas entre as avaliações negativas (nota 1 ou 2).

```text
Comentários negativos: 10890
temas
Entrega / atraso            42,0 %
Outros                      34,2 %
Qualidade / defeito         12,3 %
Atendimento / reembolso     12,3 %
Produto errado/diferente     6,8 %
Pedido incompleto            5,9 %
```

![Temas das reclamações](graficos/06-temas-das-reclamacoes.png)

Comparamos com as avaliações positivas (nota 4 ou 5), para ver quais temas são realmente típicos de reclamação:

| temas | Negativos (%) | Positivos (%) | Vezes mais nos negativos |
| --- | --- | --- | --- |
| Entrega / atraso | 42 | 39,2 | 1,1 |
| Outros | 34,2 | 53,8 | 0,6 |
| Atendimento / reembolso | 12,3 | 2,6 | 4,7 |
| Qualidade / defeito | 12,3 | 8,8 | 1,4 |
| Produto errado/diferente | 6,8 | 0,7 | 9,4 |
| Pedido incompleto | 5,9 | 0,6 | 10,2 |

Quanto fica sem categoria, considerando **todos** os comentários (e não só os negativos):

```text
Sem categoria entre os negativos: 34,2 %
Sem categoria entre todos: 48,2 %
```

Lendo alguns exemplos de cada tema, para conferir se a classificação acertou:

```text
=== Entrega / atraso ===
- Sempre compro pela Internet e a entrega ocorre antes do prazo combinado, que acredito ser o prazo máximo. No stark o pra
- O produto não chegou no prazo estipulado e causou transtorno, pq programei a viagem de férias do meu filho, baseado no p
- Demorou de mais pra entrega 

=== Pedido incompleto ===
- recebi somente 1 controle Midea Split ESTILO. Faltou Controle Remoto para Ar Condicionado Consul
- Chegou apenas uma peça, mas na nota e na garantia constam as duas joias.
- Faltou 1 produto e os que recebi 1 veio quebrado

=== Produto errado/diferente ===
- Recebi bem rápido, porém veio outro produto, e não o que eu pedi, o modelo veio diferente, a cor, veio uma capinha que n
- O produto veio diferente da q mostra na foto, não é de luxo, nem acolchoado como dizia.
- Dentro do prazo porém poderiam agilizar como no meu outro produto que foi entregue em 2 dias.

=== Qualidade / defeito ===
- Péssimo
- Produto muito inferior, mal acabado.
- Não funciona não faz sincronismo

=== Atendimento / reembolso ===
- Pedi reembolso e sem resposta até momento 
- Demora na entrega, detestei o atendimento e NUNCA mais compro. baratheon quando vendia por eles mesmos era bem melhor! 
- Cancelaram a minha compra um dia antes da entrega, liguei para a lannister e os atendentes não sabiam o que estava acont
```

**Achados:**
- São **40.977 comentários escritos**, um volume impossível de ler manualmente.
- **Produto errado** e **pedido incompleto** aparecem cerca de **10 vezes mais** nas avaliações negativas do que nas positivas; **atendimento/reembolso**, quase **5 vezes mais**. São sinais claros de problema.
- O método por palavras-chave tem limites: **34% das reclamações ficaram sem categoria** ("Outros"); considerando todos os comentários, esse número sobe para **48%**. Além disso, o tema "Entrega" mistura críticas com elogios (por exemplo, "recebi antes do prazo").

**Conclusão para o agente:** regras simples não entendem contexto. Um agente baseado em IA consegue ler cada comentário como uma pessoa, classificar com precisão e acionar a ação certa.

### 3.4 Quais categorias de produto têm pior avaliação?

<sub>[Ver o código desta seção](analise.py#L251-L259)</sub>

Calculamos a nota média por categoria, considerando apenas categorias com pelo menos 200 avaliações.

| categoria | nota média | avaliações |
| --- | --- | --- |
| office_furniture | 3,62 | 1.254 |
| audio | 3,83 | 344 |
| home_confort | 3,89 | 372 |
| fixed_telephony | 3,9 | 214 |
| bed_bath_table | 3,98 | 9.179 |
| telephony | 4,01 | 4.149 |
| furniture_decor | 4,03 | 6.277 |
| computers_accessories | 4,03 | 6.599 |
| home_construction | 4,04 | 468 |
| air_conditioning | 4,04 | 247 |

**Achado:** **móveis de escritório** têm a pior nota (3,6). Já **cama, mesa e banho** tem nota abaixo de 4 com mais de 9 mil avaliações: pelo volume, é onde uma melhoria afeta mais clientes.

> **Limitação:** um pedido com produtos de categorias diferentes é contado só na primeira delas (cada avaliação entra uma vez).

### 3.5 A nota ruim dessas categorias vem do atraso?

<sub>[Ver o código desta seção](analise.py#L261-L272)</sub>

Verificamos a taxa de atraso, entre pedidos entregues, em algumas categorias com nota baixa.

| categoria | atraso (%) |
| --- | --- |
| office_furniture | 9,1 |
| bed_bath_table | 8,7 |
| furniture_decor | 8,4 |
| audio | 12,9 |

Como o atraso não explica a nota de móveis de escritório, analisamos os temas das reclamações dessa categoria:

```text
Comentários negativos de móveis de escritório: 221
temas
Entrega / atraso            37,6
Outros                      29,4
Qualidade / defeito         15,4
Atendimento / reembolso     14,5
Pedido incompleto           13,6
Produto errado/diferente     7,7
```

**Achado:** móveis de escritório atrasam perto da média (cerca de 9%), mas **pedidos incompletos são 2,3 vezes mais frequentes** nas reclamações dessa categoria (13,6% contra 5,9% no geral), e os comentários relatam peças faltando, avarias e produto diferente da foto. Já **áudio** atrasa cerca de 13%, bem acima da média.

**Conclusão:** nem todo problema é logístico. Problemas como os de móveis de escritório são invisíveis às métricas de prazo e só aparecem lendo o que o cliente escreve, que é o papel da Voz do Cliente.

> **Limitação:** a análise de móveis de escritório usa 221 comentários negativos; é um indício forte, mas uma amostra pequena.

## 4. Agente de Atendimento: Assistente do Cliente

<sub>[Ver o código desta seção](analise.py#L274-L290)</sub>

**Proposta:** responder dúvidas e reclamações com o status real do pedido, deixando a equipe humana para os casos complexos.

O conjunto de dados não tem registros de atendimento. Por isso, estimamos quantos pedidos tiveram um motivo claro para o cliente procurar o suporte.

| status | pedidos |
| --- | --- |
| delivered | 96.478 |
| shipped | 1.107 |
| canceled | 625 |
| unavailable | 609 |
| invoiced | 314 |
| processing | 301 |
| created | 5 |
| approved | 2 |

Antes de somar, verificamos se os pedidos "em andamento" (enviados, faturados, em processamento) são apenas pedidos recentes, ainda a caminho quando a base foi extraída, ou se estão de fato parados:

```text
Pedidos em andamento: 1729
Com prazo prometido já vencido na data da extração: 1729
```

Todos já tinham passado do prazo prometido ao cliente: são pedidos parados, não pedidos recentes. Portanto, todo pedido não entregue representa um motivo real de contato. Somando com os atrasados:

```text
Pedidos não entregues: 2963
Pedidos atrasados: 7827
Total de pedidos com motivo para contato: 10789 (10,8% do total)
```

**Achado:** **10.789 pedidos (cerca de 11% do total)** tiveram um motivo claro para contato, como "onde está meu pedido?". Entre eles, 609 pedidos ficaram "indisponíveis" (o cliente comprou algo que o vendedor não tinha) e 1.729 ficaram parados após o prazo. Além disso, temas de atendimento e reembolso aparecem em 12,3% das reclamações.

> **Limitação:** é uma estimativa de demanda potencial; nem todo cliente com motivo entra em contato.

**Conclusão para o agente:** são perguntas repetitivas que um agente consegue responder automaticamente, consultando o status do pedido.

## 5. Agente de Retenção: Guardião de Clientes

<sub>[Ver o código desta seção](analise.py#L292-L311)</sub>

**Proposta:** aumentar a quantidade de clientes que voltam a comprar.

Respondemos duas perguntas: quantos clientes voltam? E uma experiência ruim na primeira compra faz o cliente voltar menos?

> **Detalhe técnico:** o código de cliente (`customer_id`) muda a cada pedido. Para identificar a mesma pessoa, usamos o `customer_unique_id`.

```text
Clientes únicos: 96096
Compraram só uma vez: 96,9 %
```

Agora verificamos se clientes com experiência boa na primeira compra voltam mais do que os que tiveram experiência ruim:

| experiência na 1ª compra | voltaram a comprar (%) |
| --- | --- |
| Boa (4-5) | 3,13 |
| Neutra (3) | 2,98 |
| Ruim (1-2) | 3,09 |

Um cuidado: quem fez a primeira compra nos últimos meses da base não teve tempo de voltar. Repetimos a conta só com clientes cuja primeira compra foi até fevereiro de 2018, ou seja, com pelo menos 6 meses de observação:

```text
Clientes com 6+ meses de observação: 57018
Taxa de retorno geral: 4,1 %
```

| experiência na 1ª compra | voltaram a comprar (%) |
| --- | --- |
| Boa (4-5) | 4,19 |
| Neutra (3) | 3,81 |
| Ruim (1-2) | 3,71 |

**Achados:**
- **96,9% dos clientes compraram apenas uma vez.**
- Na base completa, a taxa de retorno é praticamente igual para quem deu nota boa (3,1%), neutra (3,0%) ou ruim (3,1%) na primeira compra.
- Dando a todos pelo menos 6 meses para voltar, o retorno sobe para cerca de 4%, e aparece uma diferença pequena: 4,2% para experiência boa contra 3,7% para ruim. A experiência pesa um pouco, mas está longe de explicar o problema.

**Conclusão para o agente:** a hipótese de que "experiência ruim faz o cliente não voltar" explica muito pouco. O problema de retenção é estrutural: mesmo clientes satisfeitos quase nunca voltam. Por isso, o Guardião deve focar em **criar o hábito da segunda compra em toda a base**, e não apenas em recuperar clientes insatisfeitos.

## 6. Conclusões

| Agente | Evidência principal | Número-chave |
|---|---|---|
| Radar de Entregas | O atraso derruba a nota; 3 em cada 4 atrasos acontecem no transporte | Nota 4,3 → 2,6; transporte 25 dias vs. 7 |
| Voz do Cliente | Volume enorme de comentários e problemas invisíveis às métricas de prazo | 40.977 comentários; 34% das reclamações sem categoria por regras simples |
| Assistente do Cliente | Muitos pedidos com motivo para contato | 10.789 casos (~11% dos pedidos) |
| Guardião de Clientes | Quase ninguém volta, satisfeito ou não | 96,9% compram uma única vez |

**Principais aprendizados:**
- **Satisfação e retenção são problemas diferentes.** Os três primeiros agentes melhoram a experiência do cliente; o quarto precisa criar o hábito de recompra.
- **Nem todo problema é logístico.** Móveis de escritório têm a pior nota por causa de produto incompleto ou avariado, não por atraso.
- **Os agentes se complementam:** o Radar previne atrasos, o Assistente reduz o impacto quando eles acontecem, a Voz do Cliente detecta problemas que não aparecem nas métricas, e o Guardião trabalha a recompra.

## 7. Da análise para produção: fontes e fluxo de dados

Esta análise usa uma fotografia histórica (CSVs do Kaggle). Em operação, cada agente seria alimentado pelas mesmas informações, mas vindas dos sistemas do Olist e atualizadas continuamente:

| Agente | Tabelas usadas nesta análise | Fonte em produção | Ingestão | Frequência |
|---|---|---|---|---|
| Radar de Entregas | pedidos, itens, clientes | Eventos de status do pedido e rastreio das transportadoras | Streaming (fila de eventos) | Tempo real |
| Voz do Cliente | avaliações, itens, produtos | Avaliações novas do marketplace | Lote, com geração de embeddings | Diária |
| Assistente do Cliente | pedidos | API de status do pedido + base de políticas (trocas, reembolso) | Consulta sob demanda + base vetorial | A cada conversa |
| Guardião de Clientes | pedidos, clientes, avaliações | CRM e histórico de compras | Lote | Semanal |

Fluxo geral: **fontes → ingestão → armazenamento (banco do pedido + base vetorial) → orquestrador e agentes → ações (avisos ao cliente e ao vendedor, respostas, campanhas) → registro e métricas**, com revisão humana nas ações sensíveis. O diagrama completo está no README do repositório.
