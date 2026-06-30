# ============================================================
# BUSCA DE DADOS - RELATÓRIO SEMANAL
# ============================================================
# Este arquivo busca os pedidos dos últimos 7 dias no Firebase
# e envia os dados para o módulo de análise (analise.py).
#
# Analogia: É o funcionário que vai ao arquivo e traz as pastas.
# Ele não organiza os dados — só busca e repassa para análise.
# ============================================================

from datetime import datetime, timedelta, timezone

from firebase import db
from firebase_admin import firestore

from analise import converter_docs_para_dataframe, gerar_relatorio_texto
from telegram import enviar_mensagem

# ------------------------------------------------------------
# ETAPA 1: DEFINIR O PERÍODO DA SEMANA
# ------------------------------------------------------------
# Pegamos a data/hora atual e calculamos 7 dias atrás.
# Assim, o relatório sempre cobre a última semana.
# ------------------------------------------------------------

fim = datetime.now(timezone.utc)  # Data e hora atual (UTC)
inicio = fim - timedelta(days=7)  # Data e hora 7 dias atrás

# ------------------------------------------------------------
# ETAPA 2: BUSCAR PEDIDOS NO FIREBASE
# ------------------------------------------------------------
# Consulta a coleção ORDERS com filtros de data.
# Traz todos os pedidos dentro do período definido acima.
# ------------------------------------------------------------

docs = (
    db.collection("ORDERS")  # Coleção de pedidos
    .where(filter=firestore.FieldFilter("createdAt", ">=", inicio))
    .where(filter=firestore.FieldFilter("createdAt", "<=", fim))
    .stream()  # Stream de documentos
)

# Converte o stream em lista para poder reutilizar os dados
lista_docs = list(docs)

# ------------------------------------------------------------
# ETAPA 3: ANALISAR, EXIBIR E ENVIAR O RELATÓRIO
# ------------------------------------------------------------
# Transforma os dados brutos em tabela (Pandas), gera o texto
# do relatório, mostra no terminal e envia para o Telegram.
# ------------------------------------------------------------

if not lista_docs:
    print("Nenhum pedido encontrado no período da última semana.")
else:
    # Converte os dados brutos em tabela (DataFrame)
    df_pedidos = converter_docs_para_dataframe(lista_docs)

    # Monta o texto do relatório uma única vez
    relatorio = gerar_relatorio_texto(df_pedidos)

    # Mostra o relatório no terminal
    print(relatorio)

    # Envia o mesmo relatório para o Telegram
    enviar_mensagem(relatorio)
