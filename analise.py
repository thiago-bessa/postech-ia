"""Análise dos dados da Olist: Tech Challenge Fase 1 (FIAP Pós-Tech, Agentes de IA).

Lê os CSVs da pasta data/, mostra os números no terminal e salva os gráficos
na pasta graficos/. A explicação de cada resultado está em ANALISE.md.

Como rodar:
    pip install -r requirements.txt
    python analise.py
"""
import unicodedata
from pathlib import Path

import matplotlib
matplotlib.use('Agg')  # salva os gráficos em arquivo, sem abrir janelas
import matplotlib.pyplot as plt
import pandas as pd

PASTA = Path(__file__).resolve().parent
DATA_DIR = PASTA / 'data'
GRAFICOS_DIR = PASTA / 'graficos'
GRAFICOS_DIR.mkdir(exist_ok=True)

pd.set_option('display.width', 120)
pd.set_option('display.max_columns', None)


def mostrar(tabela):
    """Mostra uma tabela no terminal."""
    print(tabela.to_string(), end='\n\n')


def salvar_grafico(nome):
    """Salva o gráfico atual em graficos/ e o fecha."""
    plt.savefig(GRAFICOS_DIR / f'{nome}.png', dpi=110, bbox_inches='tight')
    plt.close()


# ----------------------------------------------------------------------------
# 1. Preparação dos dados
# ----------------------------------------------------------------------------
pedidos   = pd.read_csv(f'{DATA_DIR}/olist_orders_dataset.csv')
clientes  = pd.read_csv(f'{DATA_DIR}/olist_customers_dataset.csv')
itens     = pd.read_csv(f'{DATA_DIR}/olist_order_items_dataset.csv')
reviews   = pd.read_csv(f'{DATA_DIR}/olist_order_reviews_dataset.csv')
produtos  = pd.read_csv(f'{DATA_DIR}/olist_products_dataset.csv')
traducoes = pd.read_csv(f'{DATA_DIR}/product_category_name_translation.csv')

colunas_data = ['order_purchase_timestamp', 'order_approved_at', 'order_delivered_carrier_date',
                'order_delivered_customer_date', 'order_estimated_delivery_date']
for c in colunas_data:
    pedidos[c] = pd.to_datetime(pedidos[c])

pedidos['dias_entrega'] = (pedidos['order_delivered_customer_date'] - pedidos['order_purchase_timestamp']).dt.days
pedidos['atrasado'] = pedidos['order_delivered_customer_date'] > pedidos['order_estimated_delivery_date']

# Pedidos que de fato chegaram ao cliente: é sobre eles que faz sentido medir atraso
entregues = pedidos[pedidos['order_status'] == 'delivered']

# ----------------------------------------------------------------------------
# 1.1 Visão geral dos dados
# ----------------------------------------------------------------------------
print('Pedidos:', len(pedidos))
print('Período:', pedidos['order_purchase_timestamp'].min().date(), 'a', pedidos['order_purchase_timestamp'].max().date())

pedidos.set_index('order_purchase_timestamp').resample('MS').size().plot(figsize=(9, 3.5))
plt.title('Pedidos por mês')
plt.xlabel('')
plt.ylabel('pedidos')
plt.tight_layout()
salvar_grafico('01-pedidos-por-mes')

nulos = pedidos[colunas_data].isna().sum().to_frame('vazios')
nulos['% do total'] = (nulos['vazios'] / len(pedidos) * 100).round(1)
mostrar(nulos)

(reviews['review_score'].value_counts(normalize=True).sort_index() * 100).plot(kind='bar', color='steelblue')
plt.title('Distribuição das notas (1 a 5)')
plt.xlabel('nota')
plt.ylabel('% das avaliações')
plt.xticks(rotation=0)
plt.tight_layout()
salvar_grafico('02-distribuicao-das-notas')

print('Nota média geral:', reviews['review_score'].mean().round(2))
print('Avaliações com comentário escrito:', round(reviews['review_comment_message'].notna().mean() * 100, 1), '%')

# ----------------------------------------------------------------------------
# 1.2 Tempo de entrega e atraso
# ----------------------------------------------------------------------------
print('Tempo médio de entrega:', entregues['dias_entrega'].mean().round(1), 'dias')
print('Pedidos entregues com atraso:', entregues['atrasado'].sum(), f"({entregues['atrasado'].mean()*100:.1f}%)")

# ----------------------------------------------------------------------------
# 2.1 O atraso afeta a nota do cliente?
# ----------------------------------------------------------------------------
entregues_reviews = entregues.merge(reviews, on='order_id')
entregues_reviews['situacao'] = entregues_reviews['atrasado'].map({False: 'No prazo', True: 'Atrasado'})

mostrar(entregues_reviews.groupby('situacao')['review_score'].mean().round(2))

dist = pd.crosstab(entregues_reviews['review_score'], entregues_reviews['situacao'], normalize='columns') * 100
dist[['No prazo', 'Atrasado']].plot(kind='bar', color=['#4C72B0', '#DD8452'])
plt.xticks(rotation=0)
plt.title('Nota do cliente: pedidos no prazo vs. atrasados')
plt.xlabel('nota')
plt.ylabel('% dos pedidos do grupo')
plt.legend(title='')
plt.tight_layout()
salvar_grafico('03-nota-prazo-vs-atraso')

nao_entregues_reviews = pedidos[pedidos['order_status'] != 'delivered'].merge(reviews, on='order_id')
print('Avaliações:', len(nao_entregues_reviews), '| nota média:', nao_entregues_reviews['review_score'].mean().round(2))

# ----------------------------------------------------------------------------
# 2.2 Onde os atrasos se concentram?
# ----------------------------------------------------------------------------
ent_cli = entregues.merge(clientes, on='customer_id')
por_estado = ent_cli.groupby('customer_state').agg(pedidos=('order_id', 'count'), taxa_atraso=('atrasado', 'mean'))
por_estado['taxa_atraso'] = (por_estado['taxa_atraso'] * 100).round(1)
top_estados = por_estado[por_estado['pedidos'] >= 200].sort_values('taxa_atraso', ascending=False).head(10)

top_estados['taxa_atraso'].plot(kind='bar', color='indianred', label='taxa de atraso')
plt.axhline(entregues['atrasado'].mean() * 100, color='gray', linestyle='--', label='média nacional')
plt.title('Taxa de atraso por estado (top 10)')
plt.xlabel('')
plt.ylabel('% de pedidos atrasados')
plt.xticks(rotation=0)
plt.legend()
plt.tight_layout()
salvar_grafico('04-atraso-por-estado')

mostrar(top_estados)

mostrar(reviews[reviews['review_score'] <= 2]['review_comment_message'].dropna().head(10))

# ----------------------------------------------------------------------------
# 2.3 Quem causa o atraso: vendedor ou transportadora?
# ----------------------------------------------------------------------------
itens['shipping_limit_date'] = pd.to_datetime(itens['shipping_limit_date'])
prazo_vendedor = itens.groupby('order_id')['shipping_limit_date'].max().reset_index()

jornada = entregues.merge(prazo_vendedor, on='order_id')
jornada = jornada.dropna(subset=['order_delivered_carrier_date', 'order_delivered_customer_date']).copy()
jornada['vendedor_atrasou'] = jornada['order_delivered_carrier_date'] > jornada['shipping_limit_date']

def causa(linha):
    if not linha['atrasado']:
        return 'No prazo'
    elif linha['vendedor_atrasou']:
        return 'Vendedor despachou tarde'
    else:
        return 'Transporte (vendedor no prazo)'

jornada['causa'] = jornada.apply(causa, axis=1)

atrasados_j = jornada[jornada['atrasado']]
print('Pedidos atrasados analisados:', len(atrasados_j))
print((atrasados_j['causa'].value_counts(normalize=True) * 100).round(1))

jornada['dias_vendedor'] = (jornada['order_delivered_carrier_date'] - jornada['order_purchase_timestamp']).dt.days
jornada['dias_transporte'] = (jornada['order_delivered_customer_date'] - jornada['order_delivered_carrier_date']).dt.days

mostrar(jornada.groupby(jornada['atrasado'].map({False: 'No prazo', True: 'Atrasado'}))[['dias_vendedor', 'dias_transporte']].mean().round(1))

atrasados_j['causa'].value_counts().plot(kind='pie', autopct='%1.0f%%', startangle=90, colors=['#4C72B0', '#DD8452'])
plt.title('Origem dos atrasos de entrega')
plt.ylabel('')
plt.tight_layout()
salvar_grafico('05-origem-dos-atrasos')

# ----------------------------------------------------------------------------
# 2.4 Quais vendedores mais atrasam o despacho?
# ----------------------------------------------------------------------------
vend = itens[['order_id', 'seller_id']].drop_duplicates().merge(jornada[['order_id', 'vendedor_atrasou']], on='order_id')
ranking = vend.groupby('seller_id').agg(pedidos=('order_id', 'count'), taxa_atraso=('vendedor_atrasou', 'mean'))
ranking = ranking[ranking['pedidos'] >= 50].sort_values('taxa_atraso', ascending=False)

print('Vendedores com 50+ pedidos:', len(ranking))
print('Taxa média de despacho atrasado entre eles:', round(ranking['taxa_atraso'].mean() * 100, 1), '%')

ranking['taxa_atraso'] = (ranking['taxa_atraso'] * 100).round(1)
mostrar(ranking.head(10))

# ----------------------------------------------------------------------------
# 3.1 Preparando os comentários
# ----------------------------------------------------------------------------
def limpar(texto):
    texto = str(texto).lower()
    texto = unicodedata.normalize('NFKD', texto).encode('ascii', 'ignore').decode('utf-8')
    return texto

comentarios = reviews.dropna(subset=['review_comment_message']).copy()
comentarios['texto'] = comentarios['review_comment_message'].apply(limpar)

print('Total de comentários escritos:', len(comentarios))

# ----------------------------------------------------------------------------
# 3.2 Classificando por temas
# ----------------------------------------------------------------------------
temas = {
    'Entrega / atraso':         ['nao chegou', 'nao recebi', 'atras', 'demor', 'prazo', 'entrega', 'ainda nao'],
    'Pedido incompleto':        ['apenas um', 'apenas uma', 'somente um', 'somente uma', 'faltou', 'faltando', 'veio so', 'incompleto'],
    'Produto errado/diferente': ['errado', 'diferente', 'outro produto', 'nao era', 'trocado'],
    'Qualidade / defeito':      ['defeito', 'quebrad', 'nao funciona', 'qualidade', 'mal acabado', 'ruim', 'pessim', 'inferior'],
    'Atendimento / reembolso':  ['reembolso', 'devolu', 'estorno', 'sem resposta', 'contato', 'atendimento', 'cancel'],
}

def classificar(texto):
    encontrados = [tema for tema, palavras in temas.items()
                   if any(p in texto for p in palavras)]
    return encontrados if encontrados else ['Outros']

comentarios['temas'] = comentarios['texto'].apply(classificar)
mostrar(comentarios[['review_score', 'review_comment_message', 'temas']].head(10))

# ----------------------------------------------------------------------------
# 3.3 Do que reclamam os clientes insatisfeitos?
# ----------------------------------------------------------------------------
negativos = comentarios[comentarios['review_score'] <= 2]
contagem = negativos.explode('temas')['temas'].value_counts()

print('Comentários negativos:', len(negativos))
print((contagem / len(negativos) * 100).round(1).astype(str) + ' %')

(contagem / len(negativos) * 100).sort_values().plot(kind='barh', color='indianred')
plt.title('Do que reclamam os clientes insatisfeitos (nota 1 e 2)')
plt.xlabel('% dos comentários negativos')
plt.tight_layout()
salvar_grafico('06-temas-das-reclamacoes')

positivos = comentarios[comentarios['review_score'] >= 4]

comparacao = pd.DataFrame({
    'Negativos (%)': negativos.explode('temas')['temas'].value_counts() / len(negativos) * 100,
    'Positivos (%)': positivos.explode('temas')['temas'].value_counts() / len(positivos) * 100,
}).fillna(0)
comparacao['Vezes mais nos negativos'] = comparacao['Negativos (%)'] / comparacao['Positivos (%)']

mostrar(comparacao.round(1).sort_values('Negativos (%)', ascending=False))

sem_tema = comentarios['temas'].apply(lambda t: t == ['Outros'])
print('Sem categoria entre os negativos:', round(sem_tema[comentarios['review_score'] <= 2].mean() * 100, 1), '%')
print('Sem categoria entre todos:', round(sem_tema.mean() * 100, 1), '%')

for tema in temas:
    print(f'\n=== {tema} ===')
    exemplos = negativos[negativos['temas'].apply(lambda t: tema in t)]['review_comment_message'].head(3)
    for e in exemplos:
        print('-', e[:120].replace('\n', ' '))

# ----------------------------------------------------------------------------
# 3.4 Quais categorias de produto têm pior avaliação?
# ----------------------------------------------------------------------------
cat = itens.merge(produtos, on='product_id').merge(traducoes, on='product_category_name')
cat = cat.merge(reviews, on='order_id').drop_duplicates('review_id')

notas_cat = cat.groupby('product_category_name_english').agg(
    nota_media=('review_score', 'mean'), qtd=('review_id', 'count'))
mostrar(notas_cat[notas_cat['qtd'] >= 200].sort_values('nota_media').head(10).round(2))

# ----------------------------------------------------------------------------
# 3.5 A nota ruim dessas categorias vem do atraso?
# ----------------------------------------------------------------------------
cat_atraso = cat.merge(entregues[['order_id', 'atrasado']], on='order_id')
mostrar((cat_atraso.groupby('product_category_name_english')['atrasado'].mean().loc[
    ['office_furniture', 'bed_bath_table', 'furniture_decor', 'audio']] * 100).round(1))

moveis = cat[cat['product_category_name_english'] == 'office_furniture']
moveis_neg = negativos[negativos['order_id'].isin(moveis['order_id'])]

print('Comentários negativos de móveis de escritório:', len(moveis_neg))
print((moveis_neg.explode('temas')['temas'].value_counts() / len(moveis_neg) * 100).round(1))

# ----------------------------------------------------------------------------
# 4. Agente de Atendimento — Assistente do Cliente
# ----------------------------------------------------------------------------
mostrar(pedidos['order_status'].value_counts())

fim_da_base = pedidos['order_purchase_timestamp'].max()
em_andamento = pedidos[pedidos['order_status'].isin(['shipped', 'invoiced', 'processing', 'created', 'approved'])]

print('Pedidos em andamento:', len(em_andamento))
print('Com prazo prometido já vencido na data da extração:', (em_andamento['order_estimated_delivery_date'] < fim_da_base).sum())

nao_entregues = pedidos['order_status'] != 'delivered'
motivo_contato = nao_entregues | pedidos['atrasado']

print('Pedidos não entregues:', nao_entregues.sum())
print('Pedidos atrasados:', pedidos['atrasado'].sum())
print('Total de pedidos com motivo para contato:', motivo_contato.sum(), f'({motivo_contato.mean()*100:.1f}% do total)')

# ----------------------------------------------------------------------------
# 5. Agente de Retenção — Guardião de Clientes
# ----------------------------------------------------------------------------
compras = pedidos.merge(clientes, on='customer_id')
pedidos_por_cliente = compras.groupby('customer_unique_id')['order_id'].nunique()

print('Clientes únicos:', len(pedidos_por_cliente))
print('Compraram só uma vez:', round((pedidos_por_cliente == 1).mean()*100, 1), '%')

primeira = compras.sort_values('order_purchase_timestamp').drop_duplicates('customer_unique_id')
primeira = primeira.merge(reviews[['order_id', 'review_score']], on='order_id').drop_duplicates('customer_unique_id')
primeira['voltou'] = primeira['customer_unique_id'].map(pedidos_por_cliente) > 1
primeira['experiencia'] = primeira['review_score'].apply(lambda n: 'Ruim (1-2)' if n <= 2 else 'Boa (4-5)' if n >= 4 else 'Neutra (3)')

mostrar((primeira.groupby('experiencia')['voltou'].mean() * 100).round(2))

com_janela = primeira[primeira['order_purchase_timestamp'] < '2018-03-01']
print('Clientes com 6+ meses de observação:', len(com_janela))
print('Taxa de retorno geral:', round(com_janela['voltou'].mean() * 100, 1), '%')
mostrar((com_janela.groupby('experiencia')['voltou'].mean() * 100).round(2))
