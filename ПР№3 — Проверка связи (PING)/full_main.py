#! Разработчик: Дмитриев А.С., курсант 431 гр. ТАТК ГА — филлиал МГТУ ГА
#! GitHub: github.com/eaxander

#! Практическая работа №3 — Проверка связи (PING)


#! Самостоятельные задания (☑/☒):
#! ☑ 1. В случае отсутствия связи с проверяемым узлом, вывести соответствующее сообщение
#! ☑ 2. Реализовать автоматическую отправку нескольких пакетов (количество задается пользователем с помощью SpinEdit)
#! ☑ 3. В конце цикла вывести среднее, минимальное и максимальное время отклика


from PyQt5 import QtCore, QtGui, QtWidgets     # Для создания пользовательского интерфейса
from interface.interface import Ui_MainWindow  # Подключение интерфейса
import os, sys, subprocess # Стандартные библиотеки для работы с операционной системой и процессами

#! Класс главного окна приложения
class MainWindow(QtWidgets.QMainWindow):
    def __init__(self):
        #! Инициализация интерфейса
        super(MainWindow, self).__init__()
        self.ui = Ui_MainWindow()
        self.ui.setupUi(self)

        # Связываем кнопку с методом check_ping
        self.ui.btn_checkPing.clicked.connect(self.check_ping)

    # Функция для проверки целостности и качества соединения
    def check_ping(self):
        host = self.ui.lb_inputIP.text()        # Получение IP-адреса или домена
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

#! Запуск приложения
if __name__ == "__main__":
    app = QtWidgets.QApplication([])  # Создание экземпляра приложения Qt
    application = MainWindow() # Создание основного окна приложения
    application.show() # Отображение окна
    sys.exit(app.exec()) # Запуск главного цикла приложения и выход из программы при завершении
