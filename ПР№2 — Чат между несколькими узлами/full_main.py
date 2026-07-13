#! Разработчик: Дмитриев А.С., курсант 431 гр. ТАТК ГА — филлиал МГТУ ГА
#! GitHub: github.com/eaxander

#! Практическая работа №2 — Обмен текстовыми сообщениями между несколькими узлами


#! Самостоятельные задания (☑/☒):
#! ☑ 1. Реализовать возможность отправки сообщения по выбору пользователя: всем узлам или конкретному узлу
#! ☑ 2. Реализовать накопление IP-адресов клиентов в списке и выбор адреса для отправки из списка
#! ☑ 3. Реализовать удаление IP-адреса клиента из списка выбора адреса, при его отключении
#! ☑ 4. Реализовать просмотр истории сообщений, отображая их по одному
#! ☑ 5. Реализовать идентификацию пользователей по именам


from PyQt5 import QtCore, QtWidgets           #! Для создания пользовательского интерфейса
from PyQt5.QtCore import QThread, pyqtSignal  #! Для поддержки многопоточности
from interface.interface import Ui_MainWindow #! Подключение интерфейса

import sys    #! Для взаимодействия с системой
import socket #! Для сетевого взаимодействия


#! Класс для работы с клиентским сокетом в отдельном потоке
class ClientThread(QThread):

    message_received = pyqtSignal(str)  # Сигнал для получения сообщений
    update_clients = pyqtSignal(list)   # Сигнал для обновления списка клиентов

    #! Функция для инициализации переменных и сокета
    def __init__(self, host, port, name):
        super().__init__()
        self.host = host # Сохранение адреса хоста
        self.port = port # Сохранение порта для подключения
        self.name = name # Сохранение имени клиента
        self.client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM) # Создание TCP-сокета для клиентского соединения

    #! Функция для запуска клиентского потока
    def run(self):
        self.client_socket.connect((self.host, self.port)) # Подключение к серверу
        self.client_socket.send(self.name.encode())        # Отправка имени клиента на сервер
        while True:
            message = self.client_socket.recv(1024).decode() # Получение сообщения от сервера
            if message.startswith("UPDATE_CLIENTS_LIST|"):   # Проверка, нужно ли обновить список клиентов
                clients_info = eval(message.split("|")[1])   # Преобразование строки в список
                self.update_clients.emit(clients_info) # Отправка обновленного списка клиентов через сигнал
            else:
                self.message_received.emit(message) # Отправка полученного сообщения через сигнал

    #! Функция для отправка сообщения на сервер
    def send_message(self, message):
        self.client_socket.send(message.encode())

    #! Функция для обработки закрытия потока
    def stop(self):
        self.client_socket.close() # Закрытие клиентского сокета
        self.terminate() # Завершение потока

#! Класс главного окна приложения
class MainWindow(QtWidgets.QMainWindow):
    def __init__(self):
        #! Инициализация интерфейса
        super(MainWindow, self).__init__()
        self.ui = Ui_MainWindow()
        self.ui.setupUi(self)

        self.status_client_ip = True # Инициализация переменной для флага отображения IP-адреса клиента
        self.msg_num = 1             # Инициализация переменной для подсчёта сообщений

        self.setup_ui_elements()                      # Вызов функций для инициализации элементов интерфейса
        self.setup_connections()                      # Вызов функций для назначения действий для элементов интерфейса
        self.ui.lb_myip.setText(socket.gethostname()) # Установления названия системы в текстовой метке адреса (IP:PORT)

    #! Функция для настройки элементов интерфейса
    def setup_ui_elements(self):
        self.name_input = self.ui.le_nickname      # QLineEdit - ввод имени пользователя
        self.connect_button = self.ui.btn_connect  # QPushButton - подключение к серверу
        self.send_button = self.ui.btn_send        # QPushButton - отправка сообщения
        self.chat_display = self.ui.pte_incMsg     # QPlainTextEdit - поле для отображения входящих/исходящих сообщений
        self.message_input = self.ui.pte_outMsg    # QPlainTextEdit - поле для ввода исходящего сообщения
        self.combo_users = self.ui.cbox_ip         # QComboBox - список с именами пользователей и их IP-адресами

    #! Функция для настройки связей между элементами интерфейса и их действиями
    def setup_connections(self):
        self.connect_button.clicked.connect(self.connect_to_server) # Кнопка «Подключиться»
        self.send_button.clicked.connect(self.send_message)         # Кнопка «Отправить»

    #! Функция для подключения к серверу
    def connect_to_server(self):
        self.client_name = self.name_input.text() # Получение имени клиента из текстового поля
        if not self.client_name:
            return

        host = '192.168.1.74' # Указание IP-адреса сервера
        port = 9999           # Указание порта сервера

        self.client_thread = ClientThread(host, port, self.client_name)     # Создание клиентского потока
        self.client_thread.message_received.connect(self.display_message)   # Подключение сигнала для получения сообщений
        self.client_thread.update_clients.connect(self.update_clients_list) # Подключение сигнала для обновления списка клиентов
        self.client_thread.start() # Запуск клиентского потока

    #! Функция для отображения сообщения в чате
    def display_message(self, message):
        if self.status_client_ip:
            self.get_client_ip(message) # Получение IP клиента
        self.chat_display.appendPlainText(f"{self.msg_num} | {message}") # Добавление сообщения в чат с номером сообщения
        self.message_count() # Обновление счётчика сообщений

    #! Функция для получения и отображения IP-адреса клиента
    def get_client_ip(self, message):
        message_split = message.split(":")
        if message_split[0] == "Your IP-address is": # Проверка на наличие информации об IP-адресе
            self.client_address = f"{message_split[1][1:]}:{message_split[2]}" # Извлечение и сохранение IP-адреса
            self.ui.lb_myip.setText(self.client_address) # Обновление текстового поля с IP-адресом
            self.status_client_ip = False # Обновление статуса, чтобы больше не запрашивать IP

    #! Функция для обновления списка клиентов в интерфейсе
    def update_clients_list(self, clients):
        self.combo_users.clear()
        self.combo_users.addItem("All") # Добавление элемента All для выбора всех клиентов
        for nickname, address in clients:
            self.combo_users.addItem(f"{nickname} ({address})") # Добавление каждого клиента в выпадающий список (Никнейм (IP:PORT))

    #! Функция для отправки сообщения из текстового поля в чат
    def send_message(self):
        message = self.message_input.toPlainText() # Получение текста сообщения из текстового поля
        if message:
            to_user = self.combo_users.currentText() # Получение выбранного пользователя из выпадающего списка
            if to_user == "All":
                self.client_thread.send_message(message)  # Отправка сообщения всем пользователям
            else:
                self.client_thread.send_message(f"TO|{to_user}|{message}") # Форматирование и отправка сообщения конкретному пользователю
            self.display_message(f"{self.client_name} ({self.client_address}) (Вы): {message}") # Отображение отправленного сообщения в чате с указанием имени и адреса
            self.message_input.clear()

    #! Функция для обработки закрытия потока
    def closeEvent(self, event):
        if hasattr(self, 'client_thread'): # Проверка, существует ли клиентский поток
            self.client_thread.stop() # Остановка клиентского сокета
        event.accept() # Принятие события закрытия окна

    #! Функция для отображения количества сообщений
    def message_count(self):
        self.msg_num += 1 # Увеличение счётчика сообщений
        self.ui.lb_sucMsg.setText(str(self.msg_num - 1)) # Обновление поля с количеством успешно переданных сообщений
        self.ui.lb_curMsg.setText(str(self.msg_num - 1)) # Обновление поля с номером последнего сообщения в чате

#! Запуск приложения
if __name__ == "__main__":
    app = QtWidgets.QApplication([])  # Создание экземпляра приложения Qt
    application = MainWindow() # Создание основного окна приложения
    application.show() # Отображение окна
    sys.exit(app.exec()) # Запуск главного цикла приложения и выход из программы при завершении
