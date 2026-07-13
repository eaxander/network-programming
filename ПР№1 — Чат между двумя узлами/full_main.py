#! Разработчик: Дмитриев А.С., курсант 431 гр. ТАТК ГА — филлиал МГТУ ГА, 2024 г.
#! GitHub: github.com/eaxander

#! Практическая работа №1 — Обмен текстовыми сообщениями между двумя узлам


#! Самостоятельные задания (☑/☒):
#! ☑ 1. Отобразить IP-адрес отправителя сообщения
#! ☑ 2. Защитить приложение от изменения полученного сообщения получателем и от неправильного ввода IP-адреса получателя
#! ☑ 3. Реализовать накопление сообщений для последующего просмотра в массиве
#! ☑ 4. Реализовать просмотр истории сообщений, отображая их по одному
#! ☑ 5. Реализовать отображение в строке статуса информации о количестве принятых сообщений и номер текущего сообщения


from PyQt5 import QtCore, QtGui, QtWidgets    #! Для создания пользовательского интерфейса
from interface.interface import Ui_MainWindow #! Подключение интерфейса

import sys       #! Для взаимодействия с системой
import socket    #! Для сетевого взаимодействия
import threading #! Для поддержки многопоточности

#! Класс главного окна приложения
class MainWindow(QtWidgets.QMainWindow):
    def __init__(self):
        #! Инициализация интерфейса
        super(MainWindow, self).__init__()
        self.ui = Ui_MainWindow()
        self.ui.setupUi(self)

        self.client_socket = None # Инициализация переменной для сокета клиента
        self.msg_num = 1          # Инициализация переменной для подсчёта сообщений

        self.setup_ui_elements() # Вызов функций для инициализации элементов интерфейса
        self.setup_connections() # Вызов функций для назначения действий для элементов интерфейса
        self.setup_validators()  # Вызов функций для установления формата ввода адреса (IP:PORT)

        self.ui.lb_myip.setText(socket.gethostname()) # Установления названия системы в текстовой метке адреса (IP:PORT)

    #! Функция для настройки элементов интерфейса
    def setup_ui_elements(self):
        self.server_ip_input = self.ui.le_ip        # QLabel - ввод IP и PORT
        self.connect_button = self.ui.btn_connect   # QPushButton - подключение к серверу
        self.message_send_button = self.ui.btn_send # QPushButton - отправка сообщения
        self.chat_display = self.ui.pte_incMsg      # QPlainTextEdit - поле для отображения входящих/исходящих сообщений
        self.message_input = self.ui.pte_outMsg     # QPlainTextEdit - поле для ввода исходящего сообщения

    #! Функция для настройки связей между элементами интерфейса и их действиями
    def setup_connections(self):
        self.connect_button.clicked.connect(self.connect_to_server) # Кнопка «Подключиться»
        self.message_send_button.clicked.connect(self.send_message) # Кнопка «Отправить»

    #! Функция для настройки валидаторов ввода (проверка строки на формат IP:PORT)
    def setup_validators(self):
        validator = QtGui.QRegExpValidator(QtCore.QRegExp("[0-9.:]*")) # Создание валидатора с ограничением на символы
        self.server_ip_input.setValidator(validator) # Применение валидатора к полю ввода адреса сервера
        self.server_ip_input.setMaxLength(21)        # Установка максимальной длины текста для поля ввода

    #! Функция для проверки корректности IP и PORT
    def check_current_ip(self, address):
        try:
            ip, port = address.split(":") # Разделение адреса на IP и PORT
            ip_octets = ip.split(".")     # Разделение IP на октеты
            if len(ip_octets) != 4 or not all(0 <= int(octet) <= 255 for octet in ip_octets): # Проверка корректности октетов IP
                return False
            if not 1025 <= int(port) <= 65535: # Проверка корректности PORT
                return False
            return True
        except ValueError: # Обработка исключения при некорректном формате адреса
            return False

    #! Функция для подключения к серверу
    def connect_to_server(self):
        global server_address
        server_address = self.server_ip_input.text() # Получение адреса из поля ввода
        if self.check_current_ip(server_address): # Проверка корректности IP и PORT
            ip, port = server_address.split(":") # Разделение адреса на IP и PORT
            self.client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM) # Создание сокета
            try:
                self.client_socket.connect((ip, int(port))) # Подключение к серверу
                self.display_message(f"[!] Успешное подключение к серверу ({server_address})")
                self.start_receiving_thread() # Запуск потока приёма сообщений
            except socket.error:
                self.display_message("[!] Ошибка подключения к серверу, повторите попытку позже")
        else:
            self.display_message("[!] Указан неверный IP-адрес")

    #! Функция для запуска потока приёма сообщений от сервера
    def start_receiving_thread(self):
        self.receive_thread = threading.Thread(target = self.receive_messages) # Создание потока для приёма сообщений
        self.receive_thread.start() # Запуск потока

    #! Функция для отображения сообщений в чат-интерфейсе
    def display_message(self, message):
        self.chat_display.appendPlainText(f"{self.msg_num} | {message}") # Добавление сообщения в чат с номером сообщения
        self.msg_num += 1 # Увеличение счётчика сообщений
        self.ui.lb_sucMsg.setText(str(self.msg_num - 1)) # Обновление поля с количеством успешно переданных сообщений
        self.ui.lb_curMsg.setText(str(self.msg_num - 1)) # Обновление поля с номером последнего сообщения в чате

    #! Функция для отправки сообщений на сервер
    def send_message(self):
        global my_ip
        if self.client_socket:
            message = self.message_input.toPlainText().strip() # Получение текста сообщения из поля ввода
            if message:
                try:
                    self.client_socket.send(message.encode()) # Отправка сообщения на сервер
                    self.display_message(f"Вы ({my_ip}) >  {message}")
                    self.message_input.clear()
                except socket.error:
                    self.display_message("[!] Не удалось отправить сообщение")

    #! Функция для приёма сообщений от сервера
    def receive_messages(self):
        while True:
            try:
                message = self.client_socket.recv(1024).decode() # Принятие сообщения от сервера
                if not message:
                    self.display_message("[!] Потеряно соединение с сервером")
                    break
                self.process_received_message(message) # Обработка полученного сообщения
            except socket.error:
                self.display_message("[!] Потеряно соединение с сервером")
                break

    #! Функция для обработки полученных сообщений
    def process_received_message(self, message):
        global my_ip, server_address
        if "Your IP address is:" in message: # Проверка на наличие информации об IP-адресе
            my_ip = message.split(": ")[1]  # Извлечение и сохранение IP-адреса
            self.ui.lb_myip.setText(my_ip)  # Обновление текстового поля с IP-адресом
        else:
            self.display_message(f"Сервер ({server_address}) > {message}")

    #! Функция для обработки закрытия потока
    def closeEvent(self, event):
        if self.client_socket: # Проверка наличия клиентского сокета
            self.client_socket.close() # Закрытие клиентского сокета
        event.accept() # Принятие события закрытия окна

#! Запуск приложения
if __name__ == "__main__":
    app = QtWidgets.QApplication([])  # Создание экземпляра приложения Qt
    application = MainWindow() # Создание основного окна приложения
    application.show() # Отображение окна
    sys.exit(app.exec()) # Запуск главного цикла приложения и выход из программы при завершении
