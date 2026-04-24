import socket
import threading

# Configurações do servidor
HOST = '127.0.0.1'
PORTA = 5000

# Lista de clientes conectados
clientes_conectados = []

# Estado do leilão
item_leilao = None
maior_lance = 0
nome_vencedor = None
leilao_ativo = False

# Histórico dos lances
historico_lances = []

# Lock para evitar problema de concorrência
lock = threading.Lock()


# Envia mensagem para todos os clientes conectados
def enviar_para_todos(mensagem):
    for cliente in clientes_conectados:
        try:
            cliente.send(mensagem.encode())
        except:
            clientes_conectados.remove(cliente)


# Função que trata cada cliente (thread separada)
def tratar_cliente(conexao, endereco):
    global maior_lance, nome_vencedor

    print(f"[NOVA CONEXÃO] {endereco}")
    clientes_conectados.append(conexao)

    # Identificar cliente
    conexao.send("Digite seu nome: ".encode())
    nome_cliente = conexao.recv(1024).decode()

    while True:
        try:
            mensagem = conexao.recv(1024).decode()

            # Cliente enviando lance
            if mensagem.startswith("LANCE"):
                valor_lance = int(mensagem.split()[1])

                # Protege acesso concorrente
                with lock:
                    if not leilao_ativo:
                        conexao.send("Leilão não está ativo\n".encode())
                        continue

                    if valor_lance > maior_lance:
                        maior_lance = valor_lance
                        nome_vencedor = nome_cliente

                        registro = f"{nome_cliente} fez um lance de R$ {valor_lance}"
                        historico_lances.append(registro)

                        enviar_para_todos(f"[NOVO LANCE] {registro}\n")
                    else:
                        conexao.send("Lance menor que o atual\n".encode())

            elif mensagem == "SAIR":
                break

        except:
            break

    print(f"[DESCONECTADO] {endereco}")
    clientes_conectados.remove(conexao)
    conexao.close()


# Thread para controlar o leilão pelo terminal do servidor
def controle_servidor():
    global item_leilao, leilao_ativo

    while True:
        comando = input()

        # Iniciar leilão
        if comando.startswith("INICIAR"):
            item_leilao = comando.split(" ", 1)[1]
            leilao_ativo = True

            enviar_para_todos(f"[LEILÃO INICIADO] Item: {item_leilao}\n")

        # Encerrar leilão
        elif comando == "ENCERRAR":
            leilao_ativo = False

            mensagem_final = f"[ENCERRADO] Vencedor: {nome_vencedor} com R$ {maior_lance}\n"
            enviar_para_todos(mensagem_final)

            # Salvar histórico
            with open("historico_leilao.txt", "w") as arquivo:
                arquivo.write(f"Item: {item_leilao}\n\n")

                for lance in historico_lances:
                    arquivo.write(lance + "\n")

                arquivo.write(f"\nVencedor: {nome_vencedor} - R$ {maior_lance}\n")

            print("[INFO] Histórico salvo no arquivo.")


# Inicialização do servidor
servidor = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
servidor.bind((HOST, PORTA))
servidor.listen()

print("[SERVIDOR ONLINE] Aguardando conexões...")

# Thread para comandos do servidor
threading.Thread(target=controle_servidor, daemon=True).start()

# Aceitar clientes
while True:
    conexao, endereco = servidor.accept()
    thread = threading.Thread(target=tratar_cliente, args=(conexao, endereco))
    thread.start()