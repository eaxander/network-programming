#! Разработчик: Дмитриев А.С., курсант 431 гр. ТАТК ГА — филлиал МГТУ ГА, 2024 г.
#! GitHub: github.com/eaxander

#! Сервер — Практическая работа №2 — Обмен текстовыми сообщениями между несколькими узлам


import socket    #! Для сетевого взаимодействия
import threading #! Для поддержки многопоточности

clients = {}    #! Словарь для хранения клиентских соединений и их имен
addresses = {}  #! Словарь для хранения адресов клиентов

#! Функция для отправки сообщения всем клиентам, кроме отправителя
def broadcast(message, sender_socket):
    for client_socket in clients:
        if client_socket != sender_socket:
            # Отправляем сообщение клиенту
            client_socket.send(message)

#! Функция для обработки подключений клиента
def handle_client(client_socket, client_address):
    try:
       # Отправляем клиенту сообщение с его IP адресом
        client_socket.sendall(f"Your IP-address is: {client_address[0]}:{client_address[1]}".encode())

        # Принимаем сообщение с никнеймом от клиента
        name = client_socket.recv(1024).decode()
        if not name:
            client_socket.close()
            return

        # Сохранение клиентского сокета и его адреса
        clients[client_socket] = name             # Сохранение никнейма клиента
        addresses[client_socket] = client_address # Сохранение адреса клиента
        update_clients_list() # Вызов функции обновления списка клиентов

        print(f"[S] Подключился новый клиент: {name} ({client_address})")
        broadcast(f"[S] Клиент {name} {client_address} присоединился к чату".encode(), client_socket)

        while True:
            message = client_socket.recv(1024) # Получение сообщения от клиента
            if not message:
                break

            decoded_message = message.decode()
            if decoded_message.startswith("TO"): # Проверка наличия команды приватного сообщения
                # Приватное сообщение
                parts = decoded_message.split("|", 2) # Разделение сообщения на части
                if len(parts) == 3:
                    recipient_info, msg = parts[1], parts[2] # Получение информации о получателе и сообщения
                    # Поиск получателя
                    recipient = next((sock for sock, info in clients.items() if f"{info} ({str(addresses[sock])})" == recipient_info), None)
                    if recipient:
                        # Отправка сообщения получателю
                        recipient.send(f"{clients[client_socket]} ({client_address[0]}:{client_address[1]}): {msg}".encode())
                else:
                    client_socket.send("[S] Ошибка! Используйте TO|address|message".encode())
            else:
                # Общее сообщение
                broadcast(f"{clients[client_socket]} ({client_address[0]}:{client_address[1]}): {decoded_message}".encode(), client_socket)
    except:
        pass
    finally:
        remove_client(client_socket) # Удаление клиента после завершения его сеанса работы

#! Функция для удаления неактивных клиентов
def remove_client(client_socket):
    if client_socket in clients:
        name = clients.pop(client_socket, None)       # Удаление клиента из словаря клиентов и получение его имени
        address = addresses.pop(client_socket, None)  # Удаление клиента из словаря адресов и получение его адреса
        update_clients_list() # Обновление списка активных клиентов
        if name and address:
            broadcast(f"[S] Клиент {name} ({address}) отключился".encode(), None)
        client_socket.close() # Закрытие сокета клиента

#! Функция для обновления списка клиентов для всех подключенных клиентов
def update_clients_list():
    client_info = [(clients[sock], str(addresses[sock])) for sock in clients] # Сбор информации о клиентах
    for client_socket in clients:
        try:
            # Отправка обновленного списка клиентов каждому клиенту
            client_socket.sendall(f"UPDATE_CLIENTS_LIST|{client_info}".encode())
        except:
            pass

#! Функция для приёма новых соединений
def accept_connections(server_socket):
    while True:
        # Приём нового соединения
        client_socket, client_address = server_socket.accept()
        # Создание и запуск нового потока для обработки клиента
        threading.Thread(target=handle_client, args=(client_socket, client_address)).start()

if __name__ == "__main__":
     # Создаем сокет сервера
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
     # Привязываем сокет к IP и порту
    server_socket.bind(('192.168.1.74', 9999))
     # Начинаем слушать входящие подключения (максимум 5 одновременных клиентов)
    server_socket.listen(5)
    print("[S] Успешный запуск сервера")

    # Запуск потока для приёма новых соединений
    accept_thread = threading.Thread(target=accept_connections, args=(server_socket,)) # Создание потока для обработки новых соединений
    accept_thread.start() # Запуск потока
    accept_thread.join()  # Ожидание завершения потока
