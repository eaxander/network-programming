#! Разработчик: Дмитриев А.С., курсант 431 гр. ТАТК ГА — филлиал МГТУ ГА, 2024 г.
#! GitHub: github.com/eaxander

#! Сервер — Практическая работа №1 — Обмен текстовыми сообщениями между двумя узлам


import socket    #! Для сетевого взаимодействия
import threading #! Для поддержки многопоточности

#! Функция для запуска сервера
def start_server(server_ip, server_port):
    # Создаем сокет сервера
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    # Привязываем сокет к IP и порту
    server_socket.bind((server_ip, server_port))
    # Начинаем слушать входящие подключения (максимум 5 одновременных клиентов)
    server_socket.listen(5)
    print("[S] Успешный запуск сервера")
    return server_socket

#! Функция для рассылки сообщений всем клиентам, кроме отправителя
def broadcast(message, sender, clients):
    for client in clients:
        if client != sender:
            try:
                # Отправляем сообщение клиенту
                client.send(message)
            except socket.error:
                # Если возникает ошибка, удаляем клиента из списка
                clients.remove(client)

#! Функция для обработки подключений клиента
def handle_client(client_socket, address, clients):
    print(f"[S] Подключился новый клиент: {address}")
    # Отправляем клиенту сообщение с его IP адресом
    client_socket.send(f"Your IP address is: {address[0]}:{address[1]}".encode())
    while True:
        try:
            # Принимаем сообщение от клиента
            message = client_socket.recv(1024)
            if not message:
                break
            print(f"[S] Сообщение от {address}: {message.decode()}")
            # Рассылаем сообщение всем другим клиентам
            broadcast(message, client_socket, clients)
        except socket.error:
            break

    client_socket.close()
    clients.remove(client_socket)
    print(f"[S] Клиент {address} отключился")

#! Функция для отправки сообщений с сервера всем клиентам
def send_messages(clients):
    while True:
        message = input("").encode()
        broadcast(message, None, clients)

#! Главная функция сервера
def main():
    server_ip = "192.168.1.74"  # IP адрес сервера
    server_port = 9999          # Порт сервера

    # Запускаем сервер
    server_socket = start_server(server_ip, server_port)
    clients = []

    # Запускаем поток для отправки сообщений с сервера
    threading.Thread(target = send_messages, args = (clients,)).start()

    while True:
        # Принимаем новое подключение от клиента
        client_socket, address = server_socket.accept()
        clients.append(client_socket)
        # Запускаем новый поток для обработки клиента
        threading.Thread(target = handle_client, args = (client_socket, address, clients)).start()

if __name__ == "__main__":
    main()
