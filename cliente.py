import socket
import threading

HOST = '127.0.0.1'
PORTA = 5000

cliente = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
cliente.connect((HOST, PORTA))


# Recebe mensagens do servidor
def receber_mensagens():
    while True:
        try:
            mensagem = cliente.recv(1024).decode()
            print(mensagem)
        except:
            print("Erro na conexão")
            cliente.close()
            break


# Envia lances
def enviar_lances():
    while True:
        entrada = input()

        if entrada.lower() == "sair":
            cliente.send("SAIR".encode())
            break

        # Envia como comando de lance
        cliente.send(f"LANCE {entrada}".encode())


# Threads para envio e recebimento simultâneo
threading.Thread(target=receber_mensagens).start()
threading.Thread(target=enviar_lances).start()