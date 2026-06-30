# ============================================================
# ANÁLISE DE DADOS - RELATÓRIO SEMANAL
# ============================================================
# Este arquivo transforma dados brutos do Firebase em
# informações úteis para o cliente usando a biblioteca Pandas.
#
# PANDAS: Biblioteca Python para análise de dados.
# Pense nela como uma "planilha Excel" dentro do Python,
# onde você pode filtrar, somar e agrupar dados facilmente.
# ============================================================

import pandas as pd  # Importa a biblioteca pandas (apelido "pd")


# ------------------------------------------------------------
# ETAPA 1: CONVERTER DADOS DO FIREBASE PARA DATAFRAME
# ------------------------------------------------------------
# O Firebase retorna dados em formato de "documentos" (dicionários).
# Precisamos converter para DataFrame (tabela) do Pandas.
#
# Analogia: É como pegar vários post-its com anotações e
# organizar tudo em uma planilha do Excel.
# ------------------------------------------------------------

def converter_docs_para_dataframe(docs):
    """
    Converte documentos do Firebase em uma tabela (DataFrame).

    Parâmetro:
        docs: Lista de documentos vindos do Firebase

    Retorna:
        DataFrame do Pandas (como uma planilha)
    """

    # Lista vazia para guardar os pedidos processados
    lista_pedidos = []

    # Para cada documento (pedido) do Firebase...
    for doc in docs:
        # Converte o documento para dicionário Python
        dados = doc.to_dict()

        # Extrai apenas os campos que nos interessam
        # .get() busca o valor, retorna None se não existir
        pedido = {
            "numero_pedido": dados.get("orderNumber"),
            "total": dados.get("total"),
            "subtotal": dados.get("subtotal"),
            "taxa_entrega": dados.get("deliveryFee"),
            "status": dados.get("status"),
            # Para campos aninhados, usamos .get() duas vezes
            "tipo_pagamento": dados.get("paymentMethod", {}).get("type"),
            "nome_pagamento": dados.get("paymentMethod", {}).get("name"),
            "tipo_entrega": dados.get("deliveryOption", {}).get("name"),
            "cliente_nome": dados.get("userData", {}).get("name"),
            "data_criacao": dados.get("createdAt"),
            "itens": dados.get("items", []),  # Lista de produtos
        }

        # Adiciona o pedido processado à lista
        lista_pedidos.append(pedido)

    # Converte a lista em DataFrame (tabela)
    # Cada item da lista vira uma LINHA
    # Cada chave do dicionário vira uma COLUNA
    return pd.DataFrame(lista_pedidos)


# ------------------------------------------------------------
# ETAPA 2: ANÁLISE FINANCEIRA
# ------------------------------------------------------------
# Calcula métricas de dinheiro: quanto vendeu, média, etc.
# ------------------------------------------------------------

def calcular_resumo_financeiro(df):
    """
    Calcula o resumo financeiro dos pedidos.

    Parâmetro:
        df: DataFrame com os pedidos

    Retorna:
        Dicionário com as métricas financeiras
    """

    # Se não houver pedidos, retorna zeros para evitar erros
    if df.empty:
        return {
            "total_vendas": 0,
            "ticket_medio": 0,
            "total_taxa_entrega": 0,
            "quantidade_pedidos": 0,
        }

    return {
        # .sum() = soma todos os valores da coluna
        "total_vendas": df["total"].sum(),
        # .mean() = calcula a média (soma / quantidade)
        "ticket_medio": df["total"].mean(),
        # Taxa de entrega total arrecadada
        "total_taxa_entrega": df["taxa_entrega"].sum(),
        # len(df) = quantidade de linhas = quantidade de pedidos
        "quantidade_pedidos": len(df),
    }


# ------------------------------------------------------------
# ETAPA 3: ANÁLISE POR TIPO DE PEDIDO
# ------------------------------------------------------------
# Agrupa pedidos por categoria (delivery vs presencial)
#
# .groupby() funciona assim:
# Imagine uma pilha de fichas coloridas. groupby('cor')
# separa as fichas por cor, depois você pode contar cada pilha.
# ------------------------------------------------------------

def analisar_por_tipo(df):
    """
    Analisa pedidos agrupados por tipo (delivery/presencial).

    Retorna:
        DataFrame com contagem e soma por tipo
    """

    if df.empty:
        return pd.DataFrame()

    # Agrupa por 'status' e calcula contagem e soma
    return df.groupby("status").agg(
        quantidade_pedidos=("total", "count"),  # count = quantidade
        total_vendas=("total", "sum"),  # sum = soma
    )


# ------------------------------------------------------------
# ETAPA 3.1: ANÁLISE POR MÉTODO DE PAGAMENTO
# ------------------------------------------------------------
# Mostra quantos pedidos e quanto foi vendido por forma de pagamento.
# ------------------------------------------------------------

def analisar_por_pagamento(df):
    """
    Analisa pedidos agrupados por método de pagamento.

    Retorna:
        DataFrame com contagem e soma por pagamento
    """

    if df.empty:
        return pd.DataFrame()

    # Agrupa pelo nome do pagamento (mais legível para o cliente)
    return df.groupby("nome_pagamento").agg(
        quantidade_pedidos=("total", "count"),
        total_vendas=("total", "sum"),
    )


# ------------------------------------------------------------
# ETAPA 4: ANÁLISE DE PRODUTOS VENDIDOS
# ------------------------------------------------------------
# Descobre quais produtos venderam mais.
#
# .explode() "explode" uma lista em várias linhas.
# Exemplo: Um pedido com 2 itens vira 2 linhas separadas.
# ------------------------------------------------------------

def analisar_produtos(df):
    """
    Analisa os produtos mais vendidos.

    Retorna:
        Series do Pandas com ranking de produtos por quantidade
    """

    if df.empty:
        return pd.Series(dtype="int64")

    # Cria cópia do DataFrame para não alterar o original
    df_itens = df.copy()

    # "Explode" a coluna 'itens' - cada item vira uma linha
    df_itens = df_itens.explode("itens")

    # Extrai nome e quantidade de cada item
    # .apply() aplica uma função a cada linha
    # lambda x: é uma "mini-função" anônima
    df_itens["nome_produto"] = df_itens["itens"].apply(
        lambda x: x.get("name") if isinstance(x, dict) else None
    )
    df_itens["quantidade"] = df_itens["itens"].apply(
        lambda x: x.get("quantity", 1) if isinstance(x, dict) else 0
    )

    # Agrupa por produto e soma as quantidades
    # .sort_values() ordena do maior para menor
    ranking = df_itens.groupby("nome_produto")["quantidade"].sum()
    ranking = ranking.sort_values(ascending=False)

    return ranking


# ------------------------------------------------------------
# ETAPA 5: GERAR RELATÓRIO FORMATADO
# ------------------------------------------------------------
# Junta todas as análises e exibe um resumo legível no terminal.
# ------------------------------------------------------------

def formatar_moeda(valor):
    """Formata números como moeda brasileira (R$)."""

    return f"R$ {valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def gerar_relatorio_texto(df):
    """
    Monta o relatório semanal completo como uma única string (texto).

    Esse texto serve tanto para exibir no terminal quanto para
    enviar pelo Telegram.

    Parâmetro:
        df: DataFrame com os pedidos já convertidos

    Retorna:
        String com o relatório formatado
    """

    # Executa cada etapa de análise
    resumo = calcular_resumo_financeiro(df)
    por_tipo = analisar_por_tipo(df)
    por_pagamento = analisar_por_pagamento(df)
    produtos = analisar_produtos(df)

    # Lista de linhas do relatório (depois juntamos tudo com quebra de linha)
    linhas = []

    linhas.append("=" * 44)
    linhas.append("   RELATORIO SEMANAL - Casa da Roca")
    linhas.append("=" * 44)
    linhas.append("RESUMO FINANCEIRO")
    linhas.append(f"- Total de Vendas: {formatar_moeda(resumo['total_vendas'])}")
    linhas.append(f"- Ticket Medio: {formatar_moeda(resumo['ticket_medio'])}")
    linhas.append(f"- Taxa de Entrega: {formatar_moeda(resumo['total_taxa_entrega'])}")
    linhas.append(f"- Quantidade de Pedidos: {resumo['quantidade_pedidos']}")
    linhas.append("-" * 44)
    linhas.append("TIPO DE PEDIDO")

    if por_tipo.empty:
        linhas.append("- Nenhum pedido encontrado")
    else:
        for status, linha in por_tipo.iterrows():
            linhas.append(
                f"- {status}: {int(linha['quantidade_pedidos'])} pedido(s) - "
                f"{formatar_moeda(linha['total_vendas'])}"
            )

    linhas.append("-" * 44)
    linhas.append("PRODUTOS MAIS VENDIDOS")

    if produtos.empty:
        linhas.append("- Nenhum produto encontrado")
    else:
        for posicao, (nome, quantidade) in enumerate(produtos.items(), start=1):
            linhas.append(f"{posicao}. {nome} - {int(quantidade)} unidade(s)")

    linhas.append("-" * 44)
    linhas.append("TIPO DE PAGAMENTO")

    if por_pagamento.empty:
        linhas.append("- Nenhum pagamento encontrado")
    else:
        for nome_pagamento, linha in por_pagamento.iterrows():
            linhas.append(
                f"- {nome_pagamento}: {int(linha['quantidade_pedidos'])} pedido(s) - "
                f"{formatar_moeda(linha['total_vendas'])}"
            )

    linhas.append("=" * 44)

    # Junta todas as linhas em um único texto, separadas por quebra de linha
    return "\n".join(linhas)


def gerar_relatorio(df):
    """
    Gera o relatório semanal e exibe no terminal.

    Parâmetro:
        df: DataFrame com os pedidos já convertidos
    """

    # Reutiliza o texto montado e apenas imprime no terminal
    print(gerar_relatorio_texto(df))
