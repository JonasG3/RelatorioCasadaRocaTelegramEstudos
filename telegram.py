# ============================================================
# ENVIO DE MENSAGENS - TELEGRAM
# ============================================================
# Este arquivo envia o relatório para o Telegram usando o bot
# criado no BotFather.
#
# Analogia: É o "carteiro" do projeto. Ele recebe o texto pronto
# e entrega no seu chat do Telegram.
#
# Usamos a API HTTP do Telegram com a biblioteca "requests"
# (não precisa instalar bibliotecas extras pesadas).
# ============================================================

import requests  # Biblioteca para fazer requisições HTTP (acessar a internet)

from config import TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID


def enviar_mensagem(texto):
    """
    Envia uma mensagem de texto para o chat do Telegram.

    Parâmetro:
        texto: A mensagem (string) que será enviada

    Retorna:
        True se enviou com sucesso, False se deu erro
    """

    # Monta a URL da API do Telegram com o token do bot
    # Toda chamada à API tem o formato: api.telegram.org/bot<TOKEN>/<metodo>
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"

    # Dados que serão enviados na requisição
    dados = {
        "chat_id": TELEGRAM_CHAT_ID,  # Para quem enviar
        "text": texto,  # O que enviar
    }

    # Tenta enviar a mensagem; se algo der errado, avisa no terminal
    try:
        # Faz a requisição POST (envia os dados) para o Telegram
        resposta = requests.post(url, data=dados, timeout=10)

        # .raise_for_status() gera um erro se a resposta não for de sucesso
        resposta.raise_for_status()

        print("Relatorio enviado para o Telegram com sucesso!")
        return True

    except requests.exceptions.RequestException as erro:
        # Captura qualquer erro de rede/API e avisa sem quebrar o programa
        print(f"Erro ao enviar para o Telegram: {erro}")
        return False
