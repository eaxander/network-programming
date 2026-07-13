#! Разработчик: Дмитриев А.С., курсант 431 гр. ТАТК ГА — филлиал МГТУ ГА
#! GitHub: github.com/eaxander

#! Практическая работа №5 — Передача двоичных файлов


#! Самостоятельные задания (☑/☒):
#! ☑ 1. Добавить механизм обработки исключительной ситуации
#! ☑ 2. Реализовать сохранение файла с исходным именем
#! ☑ 3. Реализовать передачу и прием изображений
#! ☑ 4. Обрабатывая события «серверного» компонента onConnect и onDisconnect, сохранять в логе (файле) информацию об успешном соединении и разъединении с «клиентским» компонентом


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

        self.ui.cbox_saveOriginalName.setChecked(True) # Установка флага для сохранения оригинального имени файла по умолчанию
        self.ui.le_fileName.setReadOnly(True)          # Запрет редактирования поля для имени файла
        self.setup_validators()                        # Вызов функций для установления формата ввода адреса (IP:PORT)

        # Настройка связей между элементами интерфейса и их действиями
        self.ui.cbox_saveOriginalName.stateChanged.connect(self.originalName_stateChanged) # Флажок «Сохранить исходное название файла»
        self.ui.btn_connectServer.clicked.connect(self.connect_to_server)         # Кнопка «Подключиться»
        self.ui.btn_selectFileLocation.clicked.connect(self.select_file_location) # Кнопка «Выбрать место для сохранения файла»
        self.ui.btn_saveFile.clicked.connect(self.save_file)                      # Кнопка «Сохранить файл»

    #! Функция для обработки состояния флажка «Сохранить исходное имя файла«
    def originalName_stateChanged(self):
        self.ui.le_fileName.clear()
        originalName =  self.ui.cbox_saveOriginalName.isChecked()
        if originalName:
             # Если чекбокс установлен, делаем поле имени файла только для чтения
            self.ui.le_fileName.setReadOnly(True)
        else:
            # Если чекбокс не установлен, разрешаем редактирование поля имени файла
            self.ui.le_fileName.setReadOnly(False)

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
        try:
            server_address = self.ui.le_ip.text() # Получаем IP-адрес cервера
            if self.check_current_ip(server_address):
                server_host, server_port = server_address.split(":") # Разделяем IP-адрес и порт
                # Создаем клиентский сокет и устанавливаем соединение с сервером
                self.socket_client = socket.socket()
                self.socket_client.connect((server_host, int(server_port)))
                self.append_message("[S] Подключено к серверу")
            else:
                self.append_message("[E] Указан неверный IP-адрес")
        except Exception as e:
            self.append_message(f"[E] Ошибка подключения: {str(e)}")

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

        try:
            # Проверяем, нужно ли сохранить оригинальное имя файла
            originalName =  self.ui.cbox_saveOriginalName.isChecked()
            if originalName:
                # Если да, то получаем имя файла от сервера
                filename = self.socket_client.recv(1024).decode()
            else:
                # Если нет, получаем имя файла от сервера и добавляем пользовательское имя
                filename_server = self.socket_client.recv(1024).decode()
                filename_server_expansion = filename_server.split(".")[-1] # Получаем расширение файла
                filename = f"{self.ui.le_fileName.text()}.{filename_server_expansion}" # Формируем имя файла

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
        except Exception as e:
            self.append_message(f"[E] Ошибка принятия файла: {str(e)}")

#! Запуск приложения
if __name__ == "__main__":
    app = QtWidgets.QApplication([])  # Создание экземпляра приложения Qt
    application = MainWindow() # Создание основного окна приложения
    application.show() # Отображение окна
    sys.exit(app.exec()) # Запуск главного цикла приложения и выход из программы при завершении
