# Olist — Agentes de IA

**FIAP Pós-Tech · Agentes de IA · Tech Challenge — Fase 1**

Análise exploratória dos dados públicos do [Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) (cerca de 100 mil pedidos de 2016 a 2018) para identificar problemas de negócio e justificar, com dados, a proposta de quatro agentes de IA.

- 📄 **Análise completa:** [`ANALISE.md`](ANALISE.md), com os textos, as tabelas e os gráficos. É só abrir aqui no GitHub.
- 🐍 **Código:** [`analise.py`](analise.py), que gera todos os números e gráficos da análise.
- 📊 **Dashboard interativo:** [Streamlit](https://lubbastos-olist-dashboard-app-q5zksd.streamlit.app/)

## Principais achados

| Agente | Problema identificado | Evidência |
|---|---|---|
| 🚚 **Radar de Entregas** (logística) | Atraso derruba a satisfação e é previsível pelo destino | Nota média 4,3 no prazo vs. 2,6 com atraso; 8,1% dos pedidos atrasam; Alagoas chega a 24%; 73% dos atrasos acontecem no transporte |
| 💬 **Voz do Cliente** (reviews) | Volume de comentários impossível de ler manualmente; regras simples não entendem contexto | 40.977 comentários; 34% das reclamações sem categoria por palavras-chave; móveis de escritório com a pior nota sem relação com atraso |
| 🎧 **Assistente do Cliente** (atendimento) | Muitos pedidos geram motivo claro para contato | 10.789 pedidos (~11%) não entregues ou atrasados |
| ❤️ **Guardião de Clientes** (retenção) | Quase ninguém volta a comprar, satisfeito ou não | 96,9% compram uma única vez; retorno de ~3–4%, com diferença pequena entre satisfeitos e insatisfeitos |

## Como a análise está organizada

Cada seção corresponde a um agente e segue o mesmo formato: **pergunta → resultado → achado**, com link para o código e as limitações declaradas.

1. Preparação e visão geral dos dados (período, volume, campos vazios, distribuição das notas)
2. Radar de Entregas: atraso × nota, atraso por estado, vendedor × transporte, ranking de vendedores
3. Voz do Cliente: classificação por temas, comparação negativos × positivos, categorias com pior nota
4. Assistente do Cliente: estimativa de demanda de atendimento
5. Guardião de Clientes: taxa de recompra e efeito da primeira experiência
6. Conclusões
7. Da análise para produção: fontes e fluxo de dados

## Dados

Dataset público [Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) (licença CC BY-NC-SA 4.0). Os CSVs usados já estão na pasta [`data/`](data/); a tabela de geolocalização ficou de fora porque não entra na análise. As tabelas se relacionam pelo código do pedido, do produto, do vendedor e do cliente:

![Esquema das tabelas do dataset Olist](docs/esquema_dados.png)

*Esquema das tabelas, reproduzido da página do dataset no Kaggle.*

## Como rodar

Para ler a análise, não é preciso rodar nada. Para reproduzir os números e os gráficos, você precisa só de Python 3.10 ou mais novo. Baixe este repositório e, na pasta do projeto, rode:

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python analise.py
```

O script lê os CSVs da pasta `data/`, mostra os números no terminal e salva os gráficos em `graficos/`. Não precisa de conta nem de chave do Kaggle.

## Da análise para produção: fluxo de dados

A análise usa uma fotografia histórica. Em operação, os agentes seriam alimentados pelos sistemas do Olist de forma contínua:

```mermaid
flowchart LR
    subgraph Fontes
        A[Eventos de status<br/>do pedido]
        B[Rastreio das<br/>transportadoras]
        C[Avaliações e<br/>comentários]
        D[CRM e histórico<br/>de compras]
        E[Políticas de troca<br/>e reembolso]
    end

    subgraph Ingestão
        F[Streaming<br/>tempo real]
        G[Lote diário<br/>+ embeddings]
        H[Lote semanal]
    end

    subgraph Armazenamento
        I[(Banco de pedidos)]
        J[(Base vetorial)]
    end

    subgraph Agentes
        K{{Orquestrador}}
        L[Radar de Entregas]
        M[Voz do Cliente]
        N[Assistente do Cliente]
        O[Guardião de Clientes]
    end

    subgraph Ações
        P[Avisos ao cliente<br/>e ao vendedor]
        Q[Respostas no<br/>atendimento]
        R[Campanhas de<br/>recompra]
        S[Revisão humana<br/>casos sensíveis]
    end

    A --> F
    B --> F
    C --> G
    D --> H
    E --> G
    F --> I
    G --> J
    G --> I
    H --> I
    I --> K
    J --> K
    K --> L & M & N & O
    L --> P
    N --> Q
    O --> R
    M --> S
    N --> S
```

| Agente | Fonte em produção | Ingestão | Frequência |
|---|---|---|---|
| Radar de Entregas | Eventos de status do pedido, rastreio das transportadoras | Streaming | Tempo real |
| Voz do Cliente | Avaliações novas | Lote + embeddings | Diária |
| Assistente do Cliente | API de status do pedido, base de políticas | Consulta sob demanda + base vetorial | A cada conversa |
| Guardião de Clientes | CRM e histórico de compras | Lote | Semanal |

## Grupo

- Erick Santos de Oliveira
- Kelly Cristine Salvador Sant'Anna
- Luana Barbosa Bastos
- Reginaldo F. Germano
- Thiago Silva Bessa
