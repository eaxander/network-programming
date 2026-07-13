#! Разработчик: Дмитриев А.С., курсант 431 гр. ТАТК ГА — филлиал МГТУ ГА
#! GitHub: github.com/eaxander

#! Практическая работа №6 — Сервисы электронной почты


#! Самостоятельные задания (☑/☒):

#! ☑ 1. Реализовать программу-клиент, выполняющую запросы на приём почтовых сообщений от сервера по протоколу POP3. При входе программа должна запрашивать у пользователя адрес POP3-сервера, имя пользователя и пароль. Затем, в случае успешного соединения и авторизации, программа должна выдавать пронумерованный список сообщений с указанием размера каждого сообщения и далее выводить на экран выбранное пользователем сообщение
#! ☑ 2. Реализовать программу-клиент, формирующую запросы на передачу почтовых сообщений серверу по протоколу SMTP. При входе программа должна запрашивать у пользователя имя SMTP-сервера, имя пользователя, посылающего сообщение, и имя пользователя, для кого предназначается сообщение. Затем введенное пользователем с клавиатуры сообщение отсылается на сервер


from PyQt5 import QtCore, QtGui, QtWidgets    #! Для создания пользовательского интерфейса
from interface.interface import Ui_MainWindow #! Подключение интерфейса
import sys #! Стандартная библиотеки для работы с операционной системой

import poplib  #! Библиотека для работы с POP3 протоколом (получение электронной почты)
import smtplib #! Библиотека для работы с SMTP протоколом (отправка электронной почты)

from email import parser                            #! Библиотека для парсинга электронной почты
from email.header import decode_header, make_header #! Функции для декодирования и создания заголовков электронной почты
from email.mime.text import MIMEText                #! Класс для создания MIME объектов, содержащих текст


#! Класс главного окна приложения
class MainWindow(QtWidgets.QMainWindow):
    def __init__(self):
        #! Инициализация интерфейса
        super(MainWindow, self).__init__()
        self.ui = Ui_MainWindow()
        self.ui.setupUi(self)

        self.setup_ui_elements() # Вызов функций для инициализации элементов интерфейса
        self.setup_connections() # Вызов функций для назначения действий для элементов интерфейса

    #! Функция для настройки элементов интерфейса
    def setup_ui_elements(self):
        self.email_input = self.ui.email_input             # QLineEdit - ввод E-Mail
        self.recipient_input = self.ui.recipient_input     # QLineEdit - ввод E-Mail получается
        self.password_input = self.ui.password_input       # QLineEdit - ввод пароля
        self.pop3_server_input = self.ui.pop3_server_input # QLineEdit - ввод сервера POP3
        self.smtp_server_input = self.ui.smtp_server_input # QLineEdit - ввод сервера SMTP

        self.message_list = self.ui.message_list               # QListWidget - отображение списка писем
        self.message_display = self.ui.message_display         # QTextEdit - отображение конкретного письма
        self.email_message_input = self.ui.email_message_input # QTextEdit - ввод письма

        self.get_messages_button = self.ui.get_messages_button # QPushButton - кнопка для отображения списка писеи
        self.send_button = self.ui.send_button                 # QPushButton - кнопка для отправки сообщения

    #! Функция для настройки связей между элементами интерфейса и их действиями
    def setup_connections(self):
        self.get_messages_button.clicked.connect(self.get_messages) # Кнопка «Получить письма»
        self.send_button.clicked.connect(self.send_message)         # Кнопка «Отправить письмо»
        self.message_list.itemClicked.connect(self.display_message) # Отображение письма при нажатии

    #! Функция для получения списка писем
    def get_messages(self):
        pop3_server = self.pop3_server_input.text() # Получение адреса POP3 сервера
        email = self.email_input.text()             # Получение адреса электронной почты пользователя
        password = self.password_input.text()       # Получение пароля от почты пользователя

        try:
            # Подключение к POP3 серверу
            pop_conn = poplib.POP3_SSL(pop3_server)
            pop_conn.user(email)     # Авторизация: вводим электронную почту
            pop_conn.pass_(password) # Авторизация: вводим пароль

            # Получение списка сообщений
            messages = pop_conn.list()[1]
            self.message_list.clear()

            for i, msg in enumerate(messages):
                msg_num, msg_size = msg.decode().split() # Распаковываем номер и размер сообщения
                self.message_list.addItem(f"Сообщение {msg_num} — {msg_size} bytes") # Добавляем сообщение в список
            pop_conn.quit() # Закрываем соединение с сервером
        except Exception as e:
            QtWidgets.QMessageBox.critical(self, "Ошибка", str(e))

    #! Функция для отображения сообщения
    def display_message(self, item):
        pop3_server = self.pop3_server_input.text() # Получение адреса POP3 сервера
        email = self.email_input.text()             # Получение адреса электронной почты пользователя
        password = self.password_input.text()       # Получение пароля от почты пользователя

        try:
            # Повторное подключение к POP3 серверу для извлечения выбранного письма
            pop_conn = poplib.POP3_SSL(pop3_server)
            pop_conn.user(email)     # Авторизация: вводим электронную почту
            pop_conn.pass_(password) # Авторизация: вводим пароль

            # Получаем номер сообщения
            msg_num = item.text().split()[1] # Извлечение номера сообщения из текста элемента списка
            response, lines, octets = pop_conn.retr(int(msg_num)) # Извлечение сообщения с указанным номером

            # Собираем сообщение в строку
            raw_message = b"\n".join(lines).decode("utf-8", errors="ignore")

            # Парсим и декодируем письмо
            email_message = parser.Parser().parsestr(raw_message) # Парсинг сырого сообщения
            decoded_subject = str(make_header(decode_header(email_message["Subject"]))) # Декодирование заголовка "Subject"
            from_header = str(make_header(decode_header(email_message["From"]))) # Декодирование заголовка "From"
            body = "" # Инициализация переменной для тела письма

            if email_message.is_multipart():
                for part in email_message.walk(): # Проход по всем частям сообщения
                    content_type = part.get_content_type() # Получение типа контента
                    if content_type == "text/plain":
                        body = part.get_payload(decode=True).decode("utf-8", errors="ignore") # Декодирование тела письма
            else:
                body = email_message.get_payload(decode=True).decode("utf-8", errors="ignore") # Декодирование тела письма
            # Отображаем содержимое письма
            self.message_display.setText(f"От: {from_header}\nТема: {decoded_subject}\n\n{body}")
            pop_conn.quit() # Закрываем соединение с сервером
        except Exception as e:
            QtWidgets.QMessageBox.critical(self, "Ошибка", str(e))

    #! Функция для отправки сообщения
    def send_message(self):
        smtp_server = self.smtp_server_input.text() # Получение адреса SMTP сервера
        email = self.email_input.text()             # Получение адреса электронной почты пользователя
        password = self.password_input.text()       # Получение пароля от почты пользователя
        recipient = self.recipient_input.text()     # Получение адреса электронной почты получателя
        message_content = self.email_message_input.toPlainText() # Получение содержимого сообщения

        # Создание MIME-сообщения
        message = MIMEText(message_content)
        message["Subject"] = "Сообщение от клиента SMTP" # Установка темы сообщения
        message["From"] = email   # Установка адреса отправителя
        message["To"] = recipient # Установка адреса получателя

        try:
            # Подключение к SMTP серверу через защищённое соединение
            with smtplib.SMTP_SSL(smtp_server) as smtp:
                smtp.login(email, password) # Авторизация на SMTP сервере
                smtp.sendmail(email, recipient, message.as_string()) # Отправка сообщения
            QtWidgets.QMessageBox.information(self, "Успешно", "Сообщение отправлено!")
            self.email_message_input.clear()
        except Exception as e:
            QtWidgets.QMessageBox.critical(self, "Ошибки", str(e))

#! Запуск приложения
if __name__ == "__main__":
    app = QtWidgets.QApplication([])  # Создание экземпляра приложения Qt
    application = MainWindow() # Создание основного окна приложения
    application.show() # Отображение окна
    sys.exit(app.exec()) # Запуск главного цикла приложения и выход из программы при завершении
