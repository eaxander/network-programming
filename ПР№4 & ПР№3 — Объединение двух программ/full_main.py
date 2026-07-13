#! Разработчик: Дмитриев А.С., курсант 431 гр. ТАТК ГА — филлиал МГТУ ГА
#! GitHub: github.com/eaxander

#! Практическая работа №4.3 — Объединение ПР№3 и ПР№4 в одну программу


from PyQt5 import QtCore, QtGui, QtWidgets     #! Для создания пользовательского интерфейса
from interface.interface import Ui_MainWindow  #! Подключение интерфейса

import os, sys, subprocess, socket  #! Стандартные библиотеки для работы с операционной системой и процессами
from datetime import datetime       #! Для подсчёта времени выполнения

#! Оптимизированный класс главного окна приложения
class MainWindow(QtWidgets.QMainWindow):
    def __init__(self):
        #! Инициализация интерфейса
        super(MainWindow, self).__init__()
        self.ui = Ui_MainWindow()
        self.ui.setupUi(self)

        self.ui.btn_openPing.clicked.connect(self.open_windowPing) # Кнопка «Проверка PING»
        self.ui.btn_openPort.clicked.connect(self.open_windowPort) # Кнопка «Проверка PORT»

        self.ui.btn_checkPing.clicked.connect(self.check_ping)  # Кнопка «Проверить PING»
        self.ui.btn_checkPort.clicked.connect(self.check_ports) # Кнопка «Проверить PORT»


    #! Функция для открытия окна «Проверка PING»
    def open_windowPing(self):
        window_index = self.ui.stackedWidget.currentIndex() # Текущее окна
        if window_index == 1:
            self.ui.stackedWidget.setCurrentIndex(0) # Открытие окна «Проверка PING»

            # Установление настроек по умолчанию
            self.ui.lb_inputIP_1.clear()
            self.ui.pte_result.clear()
            self.ui.spinBox_req.setValue(4)

    #! Функция для открытия окна «Проверка PORT»
    def open_windowPort(self):
        window_index = self.ui.stackedWidget.currentIndex() # Текущее окна
        if window_index == 0:
            self.ui.stackedWidget.setCurrentIndex(1) # Открытие окна «Проверка PORT»

             # Установление настроек по умолчанию
            self.ui.le_inputIP_2.clear()
            self.ui.le_startPort.clear()
            self.ui.le_endPort.clear()
            self.ui.pte_result_2.clear()


    #! ОКНО «ПРОВЕРКА PING»

    # Функция для проверки целостности и качества соединения
    def check_ping(self):
        host = self.ui.lb_inputIP_1.text()        # Получение IP-адреса или домена
        requests = self.ui.spinBox_req.value()  # Получение количества запросов

        if host:  # Проверка, что поле ввода не пустое
            try:
                # Выполнение команды ping
                process = subprocess.Popen(
                    ["ping", host, "-n", str(requests)], # Команда (Команда IP-адрес/домен -n Число запросов)
                    stdout = subprocess.PIPE,            # Перенаправление стандпртного вывод
                    stderr = subprocess.PIPE,            # Перенаправление стандпртного вывод ошибок
                    text = True,                         # Указание, что вывод будет текстовым (строка)
                    encoding = "cp866",                  # Установка кодировки для вывода на консоль Windows
                    creationflags = subprocess.CREATE_NO_WINDOW # Создание процесса без окна консоли
                )
                output, errors = process.communicate() # Ожидаем завершения процесса и получаем результаты

                # Отображение результата в текстовом поле
                self.ui.pte_result.clear()
                self.ui.pte_result.insertPlainText(output)

            except subprocess.SubprocessError:
                # Обработка ошибок при выполнении команды
                self.ui.pte_result.clear()
                self.ui.pte_result.insertPlainText("Ошибка! Не удалось подключиться к данному IP-адресу или сайту")
        else:
            # Обработка случая, когда IP-адрес не указан
            self.ui.pte_result.clear()
            self.ui.pte_result.insertPlainText("Ошибка! IP-адрес или сайт не указан!")


    #! ОКНО «ПРОВЕРКА PORT»

    #! Функция для проверки одного порта
    def check_port(self, host, port):
         # Создаем сокет для работы с сетью
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            sock.settimeout(1)
            return sock.connect_ex((host, port)) == 0

    #! Функция для проверки диапазона портов
    def check_ports_range(self, host, start_port, end_port):
        result = [] # Инициализация списка для хранения результатов
        start_time = datetime.now() # Запоминаем время начала проверки

        for port in range(start_port, end_port + 1):
            # Проверяем каждый порт с помощью функции check_port
            if self.check_port(host, port):
                result.append(f"Порт {port} используется")
            else:
                result.append(f"Порт {port} свободен")

        end_time = datetime.now() # Запоминаем время окончания проверки
        duration = end_time - start_time # Вычисляем продолжительность проверки

        # Добавляем в результат информацию о времени начала, окончания и продолжительности проверки
        result.append(f"\nВремя начала: {start_time.strftime('%H:%M:%S')}")
        result.append(f"Время окончания: {end_time.strftime('%H:%M:%S')}")
        result.append(f"Продолжительность проверки: {self.format_duration(duration)}")

        # Объединяем результаты в строку с использованием символа новой строки
        return "\n".join(result)

    #! Функция для форматирования отображения продолжительности
    def format_duration(self, duration):
        total_seconds = int(duration.total_seconds()) # Преобразуем продолжительность в секунды
        # Разделяем секунды на часы, минуты и остаток секунд
        hours, remainder = divmod(total_seconds, 3600)
        minutes, seconds = divmod(remainder, 60)

        # Форматируем строку в зависимости от времени
        if hours > 0:
            return f"{hours} час. {minutes} мин. {seconds} сек."
        elif minutes > 0:
            return f"{minutes} мин. {seconds} сек."
        else:
            return f"{seconds} сек."

    #! Функция для обработки проверки портов
    def check_ports(self):
        try:
            host = self.ui.le_inputIP_2.text()            # Получаем IP-адрес из текстового поля
            start_port = int(self.ui.le_startPort.text()) # Получение значения начального порта
            end_port = int(self.ui.le_endPort.text())     # Получение значения конечного порта

            # Проверка корректности ввода
            if start_port < 0 or end_port < 0 or start_port > end_port:
                self.ui.pte_result_2.setPlainText("Ошибка: Проверьте введенные порты")
                return

            result = self.check_ports_range(host, start_port, end_port) # Проверка диапазона портов
            self.ui.pte_result_2.setPlainText(result) # Отображаем результат в текстовом поле
            self.save_logs(result)
        except ValueError:
            self.ui.pte_result_2.setPlainText("Ошибка: Пожалуйста, введите числовые значения для портов")

    #! Функция для создания и формирования лога
    def save_logs(self, result):
        current_datetime = datetime.now().strftime("%Y-%m-%d %H.%M.%S") # Текущая дата и время
        filename = f"logs ({current_datetime}).txt" # Формируем имя файла
        try:
            with open(filename, "w", encoding = "utf-8") as file:
                text = current_datetime + "\n\n" + result
                file.write(text) # Записываем текст в файл

            print(f"Текст успешно сохранен в файл: {filename}")
        except Exception as e:
            print(f"Ошибка при сохранении в файл: {e}")



#! Запуск приложения
if __name__ == "__main__":
    app = QtWidgets.QApplication([])  # Создание экземпляра приложения Qt
    application = MainWindow() # Создание основного окна приложения
    application.show() # Отображение окна
    sys.exit(app.exec()) # Запуск главного цикла приложения и выход из программы при завершении
