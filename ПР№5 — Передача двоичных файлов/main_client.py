#! Разработчик: Дмитриев А.С., курсант 431 гр. ТАТК ГА — филлиал МГТУ ГА
#! GitHub: github.com/eaxander

#! Практическая работа №5 — Передача двоичных файлов


#! Самостоятельные задания не реализованы


from PyQt5 import QtCore, QtGui, QtWidgets            # Для создания пользовательского интерфейса
from interface.client_interface import Ui_MainWindow  # Подключение интерфейса
import sys, socket, threading, os # Стандартные библиотеки для работы с операционной системой и процессами


#! Класс главного окна приложения
class MainWindow(QtWidgets.QMainWindow):
    def __init__(self):
        #! Инициализация интерфейса
        super(MainWindow, self).__init__()
        self.ui = Ui_MainWindow()
        self.ui.setupUi(self)

        self.socket_client = None # Инициализация переменной сокет-клиента
        self.file_location = ""   # Инициализация переменной для хранения пути к файлу

        # Настройка связей между элементами интерфейса и их действиями
        self.ui.btn_connectServer.clicked.connect(self.connect_to_server)         # Кнопка «Подключиться»
        self.ui.btn_selectFileLocation.clicked.connect(self.select_file_location) # Кнопка «Выбрать место для сохранения файла»
        self.ui.btn_saveFile.clicked.connect(self.save_file)                      # Кнопка «Сохранить файл»

    #! Функция для добавления сообщения в текстовое поле
    def append_message(self, message):
        # Добавляем переданное сообщение к тексту в текстовом поле
        self.ui.pte_message.appendPlainText(message)

    #! Функция для подключения к серверу
    def connect_to_server(self):
        # Создаем новый поток для выполнения клиентской логики в фоновом режиме
        self.client_thread = threading.Thread(target=self.run_client)
        # Запускаем поток, который выполнит функцию run_client
        self.client_thread.start()

    #! Функция для выполнения подключения клиента к серверу
    def run_client(self):
        server_address = self.ui.le_ip.text() # Получаем IP-адрес cервера
        server_host, server_port = server_address.split(":") # Разделяем IP-адрес и порт
        # Создаем клиентский сокет и устанавливаем соединение с сервером
        self.socket_client = socket.socket()
        self.socket_client.connect((server_host, int(server_port)))
        self.append_message("[S] Подключено к серверу")

    #! Функция для выбора места сохранения файла
    def select_file_location(self):
        options = QtWidgets.QFileDialog.Options() # Создаем объект параметров для диалогового окна выбора файла
        save_location = str(QtWidgets.QFileDialog.getExistingDirectory(self, "Выбрать папку"))
        if save_location:
            self.file_location = save_location # Сохраняем выбранное местоположение в атрибуте объекта
            self.append_message(f"[I] Место для сохранения файла: {save_location}")

    #! Функция для сохранения файла, полученного от сервера
    def save_file(self):
        if not self.socket_client:
            self.append_message("[E] Нет подключения к серверу")
            return

        if not self.file_location:
            self.append_message("[E] Сначала выберите место для сохранения файла")
            return

        self.append_message(f"[S] Получение файла ...")

        filename = self.socket_client.recv(1024).decode() # Получаем имя файла от сервера

        # Определяем полный путь для сохранения файла
        save_path = os.path.join(self.file_location, filename)
        self.socket_client.send(b"READY") # Уведомляем сервер о готовности к получению
        filesize = 0 # Переменная для отслеживания размера полученного файла

        # Открываем файл для записи в бинарном режиме
        with open(save_path, "wb") as file:
            read_bytes = self.socket_client.recv(1024) # Читаем данные от сервера
            while read_bytes:
                file.write(read_bytes) # Записываем прочитанные байты в файл
                filesize += len(read_bytes) # Обновляем размер полученного файла
                self.append_message(f"[S] Получено: {filesize} байт")
                read_bytes = self.socket_client.recv(1024) # Читаем следующий блок данных

        self.append_message("[S] Файл получен и сохранен")
        self.socket_client.close() # Закрываем сокет

#! Запуск приложения
if __name__ == "__main__":
    app = QtWidgets.QApplication([])  # Создание экземпляра приложения Qt
    application = MainWindow() # Создание основного окна приложения
    application.show() # Отображение окна
    sys.exit(app.exec()) # Запуск главного цикла приложения и выход из программы при завершении
