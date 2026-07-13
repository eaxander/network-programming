#! Разработчик: Дмитриев А.С., курсант 431 гр. ТАТК ГА — филлиал МГТУ ГА
#! GitHub: github.com/eaxander

#! Практическая работа №5 — Передача двоичных файлов


from PyQt5 import QtCore, QtGui, QtWidgets            # Для создания пользовательского интерфейса
from interface.server_interface import Ui_MainWindow  # Подключение интерфейса
import sys, socket, threading, os # Стандартные библиотеки для работы с операционной системой и процессами


#! Класс главного окна приложения
class MainWindow(QtWidgets.QMainWindow):
    def __init__(self):
        #! Инициализация интерфейса
        super(MainWindow, self).__init__()
        self.ui = Ui_MainWindow()
        self.ui.setupUi(self)

        self.filename = ""        # Инициализация переменной для хранения имени открытого файла
        self.server_thread = None # Инициализация переменной для хранения потока сервера
        self.socket_server = None # Инициализация переменной для хранения сокета сервера
        self.con_client = None    # Инициализация переменной для хранения соединения с клиентом

        # Настройка связей между элементами интерфейса и их действиями
        self.ui.btn_selectFile.clicked.connect(self.select_file)   # Кнопка «Выбрать файл»
        self.ui.btn_startServer.clicked.connect(self.start_server) # Кнопка «Открыть сервер»
        self.ui.btn_sendFile.clicked.connect(self.send_file)       # Кнопка «Отправить файл»

    #! Функция для добавления сообщения в текстовое поле
    def append_message(self, message):
        # Добавляем переданное сообщение к тексту в текстовом поле
        self.ui.pte_message.appendPlainText(message)

    #! Функция для выбора файла
    def select_file(self):
        options = QtWidgets.QFileDialog.Options() # Создаем объект параметров для диалогового окна выбора файла
        file_name, _ = QtWidgets.QFileDialog.getOpenFileName(self, "Выбрать файл", "", "All Files (*)", options=options)
        if file_name:
            self.filename = file_name # Сохраняем выбранное местоположение в атрибуте объекта
            self.append_message(f"[I] Выбран файл: {file_name}")

    #! Функция для запуска сервера
    def start_server(self):
        if not self.filename:
            self.append_message("[E] Сначала выберите файл")
            return

        self.server_thread = threading.Thread(target=self.run_server) # Создаем поток для запуска сервера
        self.server_thread.start() # Запускаем сервер в новом потоке

    #! Функция для выполнения сервера
    def run_server(self):
        try:
            # Указываем IP-адрес и порт сервера
            server_host = "192.168.1.74"
            server_port = 9999

            # Создаем сокет сервера
            self.socket_server = socket.socket()
            self.socket_server_bind = socket.socket()

            self.socket_server.bind((server_host, server_port)) # Привязываем сервер к указанному адресу и порту
            self.socket_server.listen(5) # Ожидаем входящие соединения, максимальная очередь - 5
            self.append_message("[S] Сервер работает и ожидает подключение")

            # Принимаем подключение от клиента, возвращает новый сокет и адрес клиента
            self.con_client, _ = self.socket_server.accept()
            self.append_message("[I] Клиент подключён")
        except Exception as e:
            self.append_message(f"[E] Ошибка сервера: {str(e)}")

    #! Функция для отправки файла клиенту
    def send_file(self):
        if not self.con_client:
            self.append_message("[E] Клиент не подключён")
            return

        if not self.filename:
            self.append_message("[E] Сначала выберите файл")
            return

        self.append_message("[S] Передача файла ...")

        try:
            # Открываем файл в бинарном режиме для чтения
            with open(self.filename, "rb") as file:
                filename_only = self.filename.split('/')[-1] # Извлекаем имя файла (без пути)
                self.con_client.send(filename_only.encode()) # Отправляем имя файла клиенту
                self.con_client.recv(1024)  # Ожидание подтверждения

                # Инициализируем переменные для отслеживания общего размера переданных данных
                total_size = len(filename_only.encode()) # Начинаем с размера имени файла
                read_bytes = file.read(1024) # Читаем первые 1024 байта файла

                # Цикл для отправки файла пока есть данные для чтения
                while read_bytes:
                    self.con_client.send(read_bytes) # Отправляем текущие 1024 байта
                    total_size += len(read_bytes)    # Обновляем общий размер переданных данных
                    self.append_message(f"[S] Отправлено: {total_size} байт")
                    read_bytes = file.read(1024) # Читаем следующие 1024 байта

            self.append_message("[S] Файл отправлен клиенту")
            self.con_client.close()    # Закрываем соединение с клиентом
            self.socket_server.close() # Закрываем серверный сокет
        except Exception as e:
            self.append_message(f"[E] Ошибка отправки файла: {str(e)}")

    #! Функция для обработки события закрытия окна
    def closeEvent(self, event):
        if self.socket_server:
            self.socket_server.close() # Закрываем серверный сокет, если он был создан
        if self.server_thread and self.server_thread.is_alive():
            self.server_thread.join() # Ожидаем завершения работы серверного потока
        event.accept() # Принимаем событие закрытия (закрываем окно)

#! Запуск приложения
if __name__ == "__main__":
    app = QtWidgets.QApplication([])  # Создание экземпляра приложения Qt
    application = MainWindow() # Создание основного окна приложения
    application.show() # Отображение окна
    sys.exit(app.exec()) # Запуск главного цикла приложения и выход из программы при завершении
