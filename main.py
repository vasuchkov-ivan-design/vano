
import sys
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLineEdit, QPushButton, QLabel, QDesktopWidget, QMessageBox,
    QCheckBox, QInputDialog
)
from PyQt5.QtGui import QPainter, QBrush, QPen, QFont, QColor
from PyQt5.QtCore import Qt, QTimer, QRectF
import random
import time
from database import init_db, register_user, authenticate_user

# Константы для интерфейса
WINDOW_SIZE_AUTH = (400, 450)
WINDOW_SIZE_GAME = (600, 450)
COLOR_BG = "#003000"  # Темно-зеленый
COLOR_TITLE = "#FFA500"  # Оранжевый
COLOR_TEXT = "white"
COLOR_INPUT = "black"
COLOR_BUTTON_HOVER = "#FFA500"
COLOR_PADDLE = QColor(255, 0, 0)  # Красный
COLOR_BALL = QColor(255, 165, 0)  # Оранжевый
COLOR_LINES = Qt.white
INPUT_WIDTH = 300
BUTTON_WIDTH = 150
FONT_TITLE = QFont("Arial", 24, QFont.Bold)
FONT_LABEL = QFont("Arial", 12)
FONT_GAME_TEXT = QFont("Arial", 12)
FONT_PAUSE = QFont("Arial", 20)
FONT_START = QFont("Arial", 16)

# Константы для игры
PADDLE_WIDTH = 10
PADDLE_HEIGHT = 100
BALL_SIZE = 15
PADDLE_SPEED = 9
BALL_SPEED = 5
BALL_SPEED_INCREMENT = 0.15
PADDLE_LEFT_X = 30
PADDLE_RIGHT_X_OFFSET = 30
SET_WIN_SCORE = 11
SET_WIN_MARGIN = 2
MATCH_WIN_SETS = 3
PAUSE_DELAY = 1  # Секунды
GOAL_DELAY = 1  # Секунды
SCORE_X_LEFT = 100
SCORE_X_RIGHT_OFFSET = 100
TEXT_Y_SCORE = 30
TEXT_Y_MESSAGE = 100
TEXT_Y_SECONDARY = 130

# Стили для виджетов
STYLE_INPUT = (
    f"background-color: white; color: {COLOR_INPUT}; "
    "border: 2px solid #FFFFFF; border-radius: 5px;"
)
STYLE_INPUT_MATCH = (
    f"background-color: white; color: {COLOR_INPUT}; "
    "border: 2px solid #00FF00; border-radius: 5px;"
)
STYLE_INPUT_MISMATCH = (
    f"background-color: white; color: {COLOR_INPUT}; "
    "border: 2px solid #FF0000; border-radius: 5px;"
)
STYLE_BUTTON = (
    f"QPushButton {{ background-color: {COLOR_BG}; "
    f"color: {COLOR_TEXT}; border: 2px solid #FFFFFF; "
    "border-radius: 5px; padding: 8px; } "
    f"QPushButton:hover {{ background-color: {COLOR_BUTTON_HOVER}; "
    "color: black; }"
)
STYLE_MESSAGE_BOX = (
    f"QMessageBox {{ background-color: {COLOR_BG}; "
    f"color: {COLOR_TEXT}; }} "
    f"QPushButton {{ color: {COLOR_TEXT}; "
    f"background-color: {COLOR_BG}; "
    "border: 1px solid white; padding: 5px; } "
    f"QPushButton:hover {{ background-color: {COLOR_BUTTON_HOVER}; }}"
)
STYLE_CAPTCHA = (
    f"QLineEdit {{ background-color: white; "
    f"color: {COLOR_INPUT}; border: 2px solid #FFFFFF; "
    "border-radius: 5px; min-width: 300px; } "
    f"QLabel {{ color: {COLOR_TEXT}; font-size: 14px; }}"
)


class AuthWindow(QMainWindow):
    """Окно авторизации и регистрации для игры Ping Pong."""
    def __init__(self):
        super().__init__()
        self.authenticated_user = None
        self.is_login_mode = True
        self.failed_attempts = 0
        self._setup_ui()

    def _setup_ui(self):
        """Настраивает интерфейс окна авторизации."""
        self.setWindowTitle("Ping Pong - Авторизация/Регистрация")
        self.setFixedSize(*WINDOW_SIZE_AUTH)
        self.setStyleSheet(f"background-color: {COLOR_BG};")
        self._center_window()
        init_db()

        # Основной виджет и layout
        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        self.main_layout = QVBoxLayout(self.central_widget)
        self.main_layout.setAlignment(Qt.AlignCenter)
        self.main_layout.setSpacing(20)
        self.main_layout.setContentsMargins(10, 10, 10, 10)

        # Заголовок
        self._setup_title()
        # Поля ввода имени и пароля
        self._setup_username_input()
        # Поля ввода пароля
        self._setup_password_input()
        # Флажок "Показать пароль"
        self._setup_show_password()
        # Поле подтверждения пароля (для регистрации)
        self._setup_confirm_password_input()
        # Кнопки "Войти/Регистрация"
        self._setup_buttons()

    def _setup_title(self):
        """Настраивает заголовок окна."""
        self.title_label = QLabel("Ping Pong")
        self.title_label.setFont(FONT_TITLE)
        self.title_label.setStyleSheet(f"color: {COLOR_TITLE};")
        self.title_label.setAlignment(Qt.AlignCenter)
        self.main_layout.addWidget(self.title_label)

    def _setup_username_input(self):
        """Настраивает поле ввода имени пользователя."""
        self.username_label = QLabel("Имя пользователя:")
        self.username_label.setFont(FONT_LABEL)
        self.username_label.setStyleSheet(f"color: {COLOR_TEXT};")
        self.main_layout.addWidget(self.username_label)

        self.username_layout = QHBoxLayout()
        self.username_input = QLineEdit()
        self.username_input.setFixedHeight(35)
        self.username_input.setFixedWidth(INPUT_WIDTH)
        self.username_input.setPlaceholderText(
            "Введите имя (мин. 2 символа)"
        )
        self.username_input.setStyleSheet(STYLE_INPUT)
        self.username_input.setFocus()
        self.username_input.returnPressed.connect(self.handle_action)
        self.username_layout.addWidget(self.username_input)
        self.username_layout.addStretch()
        self.main_layout.addLayout(self.username_layout)

    def _setup_password_input(self):
        """Настраивает поле ввода пароля."""
        self.password_label = QLabel("Пароль:")
        self.password_label.setFont(FONT_LABEL)
        self.password_label.setStyleSheet(f"color: {COLOR_TEXT};")
        self.main_layout.addWidget(self.password_label)

        self.password_layout = QHBoxLayout()
        self.password_input = QLineEdit()
        self.password_input.setFixedHeight(35)
        self.password_input.setFixedWidth(INPUT_WIDTH)
        self.password_input.setPlaceholderText(
            "Введите пароль (мин. 4 символа)"
        )
        self.password_input.setEchoMode(QLineEdit.Password)
        self.password_input.setStyleSheet(STYLE_INPUT)
        self.password_input.returnPressed.connect(self.handle_action)
        self.password_layout.addWidget(self.password_input)
        self.password_layout.addStretch()
        self.main_layout.addLayout(self.password_layout)

    def _setup_show_password(self):
        """Настраивает флажок 'Показать пароль'."""
        self.show_password_layout = QHBoxLayout()
        self.show_password_check = QCheckBox("Показать пароль")
        self.show_password_check.setStyleSheet(
            f"color: {COLOR_TEXT}; font-size: 12px;"
        )
        self.show_password_check.stateChanged.connect(
            self._toggle_password_visibility
        )
        self.show_password_layout.addWidget(self.show_password_check)
        self.show_password_layout.addStretch()
        self.main_layout.addLayout(self.show_password_layout)

    def _setup_confirm_password_input(self):
        """Настраивает поле подтверждения пароля для регистрации."""
        self.confirm_password_label = QLabel("Подтвердите пароль:")
        self.confirm_password_label.setFont(FONT_LABEL)
        self.confirm_password_label.setStyleSheet(f"color: {COLOR_TEXT};")
        self.confirm_password_label.setVisible(False)
        self.main_layout.addWidget(self.confirm_password_label)

        self.confirm_password_layout = QHBoxLayout()
        self.confirm_password_input = QLineEdit()
        self.confirm_password_input.setFixedHeight(35)
        self.confirm_password_input.setFixedWidth(INPUT_WIDTH)
        self.confirm_password_input.setPlaceholderText("Повторите пароль")
        self.confirm_password_input.setEchoMode(QLineEdit.Password)
        self.confirm_password_input.setStyleSheet(STYLE_INPUT)
        self.confirm_password_input.setVisible(False)
        self.confirm_password_input.textChanged.connect(
            self._check_password_match
        )
        self.confirm_password_input.returnPressed.connect(self.handle_action)
        self.confirm_password_layout.addWidget(self.confirm_password_input)
        self.confirm_password_layout.addStretch()
        self.main_layout.addLayout(self.confirm_password_layout)

    def _setup_buttons(self):
        """Настраивает кнопки 'Войти' и 'Регистрация'."""
        self.login_or_register_button = QPushButton("Войти")
        self.login_or_register_button.setFont(FONT_LABEL)
        self.login_or_register_button.setFixedWidth(BUTTON_WIDTH)
        self.login_or_register_button.setStyleSheet(STYLE_BUTTON)
        self.login_or_register_button.setCursor(Qt.PointingHandCursor)
        self.login_or_register_button.clicked.connect(self.handle_action)

        self.toggle_mode_button = QPushButton("Регистрация")
        self.toggle_mode_button.setFont(FONT_LABEL)
        self.toggle_mode_button.setFixedWidth(BUTTON_WIDTH)
        self.toggle_mode_button.setStyleSheet(STYLE_BUTTON)
        self.toggle_mode_button.setCursor(Qt.PointingHandCursor)
        self.toggle_mode_button.clicked.connect(self._toggle_mode)

        self.buttons_layout = QHBoxLayout()
        self.buttons_layout.addWidget(self.login_or_register_button)
        self.buttons_layout.addWidget(self.toggle_mode_button)
        self.buttons_layout.setSpacing(10)
        self.main_layout.addLayout(self.buttons_layout)

    def _center_window(self):
        """Центрирует окно на экране."""
        screen = QDesktopWidget().screenGeometry()
        size = self.geometry()
        self.move(
            (screen.width() - size.width()) // 2,
            (screen.height() - size.height()) // 2
        )

    def _toggle_mode(self):
        """Переключает режим между авторизацией и регистрацией."""
        self.is_login_mode = not self.is_login_mode
        if self.is_login_mode:
            self.login_or_register_button.setText("Войти")
            self.toggle_mode_button.setText("Регистрация")
            self.toggle_mode_button.setVisible(True)
            self.confirm_password_label.setVisible(False)
            self.confirm_password_input.setVisible(False)
            self.show_password_check.setChecked(False)
            self.password_input.setEchoMode(QLineEdit.Password)
        else:
            self.login_or_register_button.setText("Регистрация")
            self.toggle_mode_button.setText("Войти")
            self.toggle_mode_button.setVisible(False)
            self.confirm_password_label.setVisible(True)
            self.confirm_password_input.setVisible(True)
            self.show_password_check.setChecked(False)
            self.password_input.setEchoMode(QLineEdit.Password)
            self.confirm_password_input.setEchoMode(QLineEdit.Password)
        self.username_input.setFocus()

    def _toggle_password_visibility(self):
        """Переключает видимость пароля в полях ввода."""
        echo_mode = QLineEdit.Normal if self.show_password_check.isChecked() \
            else QLineEdit.Password
        self.password_input.setEchoMode(echo_mode)
        if not self.is_login_mode:
            self.confirm_password_input.setEchoMode(echo_mode)

    def _check_password_match(self):
        """Проверяет совпадение паролей в режиме регистрации."""
        if self.is_login_mode:
            return
        password = self.password_input.text()
        confirm_password = self.confirm_password_input.text()
        if password and confirm_password:
            style = STYLE_INPUT_MATCH if password == confirm_password \
                else STYLE_INPUT_MISMATCH
        else:
            style = STYLE_INPUT
        self.confirm_password_input.setStyleSheet(style)

    def _verify_captcha(self):
        """Проверяет правильность ответа на капчу."""
        num1, num2 = random.randint(1, 10), random.randint(1, 10)
        answer = num1 + num2
        captcha_text = f"{num1} + {num2} = ?"

        dialog = QInputDialog(self)
        dialog.setWindowTitle("Капча")
        dialog.setLabelText(f"Решите пример: {captcha_text}")
        dialog.setStyleSheet(STYLE_CAPTCHA)
        dialog.setFixedWidth(400)
        ok = dialog.exec_()
        user_answer = dialog.textValue()

        if ok and user_answer.strip().isdigit() and \
                int(user_answer.strip()) == answer:
            self.failed_attempts = 0
            return True
        self._show_message(
            "Ошибка",
            "Неверный ответ на капчу! Попробуйте снова."
        )
        return False

    def _show_message(self, title: str, text: str):
        """Отображает сообщение в QMessageBox."""
        msg = QMessageBox(self)
        msg.setStyleSheet(STYLE_MESSAGE_BOX)
        msg.setWindowTitle(title)
        msg.setText(text)
        msg.setFixedWidth(300)
        msg.exec_()

    def _validate_input(self, username: str, password: str) -> bool:
        """Проверяет корректность введенных данных."""
        if not username or not password or username.isspace():
            self._show_message(
                "Ошибка",
                "Заполните все поля корректно "
                "(имя не может состоять только из пробелов)!"
            )
            return False
        if len(username) < 2:
            self._show_message(
                "Ошибка",
                "Имя пользователя должно содержать "
                "не менее 2 символов!"
            )
            return False
        if len(password) < 4:
            self._show_message(
                "Ошибка",
                "Пароль должен содержать "
                "не менее 4 символов!"
            )
            return False
        return True

    def handle_action(self):
        """Обрабатывает действие кнопки 'Войти' или 'Регистрация'."""
        if self.is_login_mode and self.failed_attempts > 0 and \
                not self._verify_captcha():
            return

        username = self.username_input.text().strip()
        password = self.password_input.text().strip()

        if not self._validate_input(username, password):
            return

        if self.is_login_mode:
            self._handle_login(username, password)
        else:
            self._handle_register(username, password)

    def _handle_login(self, username: str, password: str):
        """Обрабатывает попытку авторизации."""
        if authenticate_user(username, password):
            self.authenticated_user = username
            self.failed_attempts = 0
            self._show_message("Успех", f"Добро пожаловать, {username}!")
            self.close()
        else:
            self.failed_attempts += 1
            self._show_message(
                "Ошибка",
                "Неверное имя пользователя или пароль!"
            )

    def _handle_register(self, username: str, password: str):
        """Обрабатывает регистрацию пользователя."""
        confirm_password = self.confirm_password_input.text().strip()
        if not confirm_password:
            self._show_message("Ошибка", "Пожалуйста, подтвердите пароль!")
            return
        if password != confirm_password:
            self._show_message("Ошибка", "Пароли не совпадают!")
            return
        if register_user(username, password):
            self._show_message(
                "Успех",
                f"Пользователь {username} успешно зарегистрирован!"
            )
            self.username_input.clear()
            self.password_input.clear()
            self.confirm_password_input.clear()
            self._toggle_mode()
        else:
            self._show_message(
                "Ошибка",
                "Пользователь с таким именем уже существует!"
            )

    def get_authenticated_user(self) -> str:
        """Возвращает имя авторизованного пользователя."""
        return self.authenticated_user


class PingPong(QMainWindow):
    """Основное окно игры Ping Pong."""
    def __init__(self, username: str = "Player"):
        super().__init__()
        self.username = username
        self._setup_game()
        self._setup_state()

    def _setup_game(self):
        """Настраивает параметры окна и игры."""
        self.setWindowTitle("Ping Pong")
        self.setFixedSize(*WINDOW_SIZE_GAME)
        self._center_window()

        # Параметры ракеток и мяча
        self.paddle_width = PADDLE_WIDTH
        self.paddle_height = PADDLE_HEIGHT
        self.ball_size = BALL_SIZE
        self.paddle_speed = PADDLE_SPEED
        self.ball_speed = BALL_SPEED

        # Начальные позиции
        self.left_paddle_y = 175
        self.right_paddle_y = 175
        self.ball_x = 292
        self.ball_y = 217
        self.ball_dx = 0
        self.ball_dy = 0

        # Таймер для обновления игры
        self.timer = QTimer()
        self.timer.timeout.connect(self._update_game)
        self.timer.start(16)  # ~60 FPS

    def _setup_state(self):
        """Инициализирует состояние игры."""
        self.left_score = 0
        self.right_score = 0
        self.left_sets = 0
        self.right_sets = 0
        self.is_paused = False
        self.is_game_started = False
        self.game_over = False
        self.set_over = False
        self.last_score_time = 0
        self.resume_time = 0
        self.left_paddle_dy = 0
        self.right_paddle_dy = 0

    def _center_window(self):
        """Центрирует окно игры на экране."""
        screen = QDesktopWidget().screenGeometry()
        size = self.geometry()
        self.move(
            (screen.width() - size.width()) // 2,
            (screen.height() - size.height()) // 2
        )

    def paintEvent(self, event):
        """Отрисовывает элементы игры."""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        # Отрисовка фона
        painter.setBrush(QBrush(QColor(COLOR_BG)))
        painter.drawRect(0, 0, self.width(), self.height())

        # Отрисовка линий
        painter.setPen(QPen(COLOR_LINES, 2, Qt.SolidLine))
        self._draw_borders(painter)
        painter.drawLine(self.width() // 2, 0, self.width() // 2,
                         self.height())

        # Отрисовка ракеток
        painter.setBrush(QBrush(COLOR_PADDLE))
        painter.setPen(QPen(COLOR_LINES, 2, Qt.SolidLine))
        painter.drawRect(PADDLE_LEFT_X, int(self.left_paddle_y),
                         self.paddle_width, self.paddle_height)
        painter.drawRect(
            self.width() - PADDLE_RIGHT_X_OFFSET - self.paddle_width,
            int(self.right_paddle_y), self.paddle_width, self.paddle_height
        )

        # Отрисовка мяча
        painter.setBrush(QBrush(COLOR_BALL))
        painter.setPen(QPen(Qt.NoPen))
        rect = QRectF(self.ball_x, self.ball_y, self.ball_size, self.ball_size)
        painter.drawEllipse(rect)

        # Отрисовка счета
        self._draw_scores(painter)

        # Отрисовка сообщений
        self._draw_game_state(painter)

    def _draw_borders(self, painter: QPainter):
        """Отрисовывает границы игрового поля."""
        painter.drawLine(0, 0, self.width(), 0)
        painter.drawLine(0, self.height() - 1, self.width(),
                         self.height() - 1)
        painter.drawLine(0, 0, 0, self.height())
        painter.drawLine(self.width() - 1, 0, self.width() - 1,
                         self.height())

    def _draw_scores(self, painter: QPainter):
        """Отрисовывает счет и сеты игроков."""
        painter.setPen(QPen(COLOR_LINES))
        painter.setFont(FONT_GAME_TEXT)
        l_text = "%s:%d %d" % (self.username, self.left_score, self.left_sets)
        r_text = "Guest:%d %d" % (self.right_score, self.right_sets)
        painter.drawText(SCORE_X_LEFT, TEXT_Y_SCORE, l_text)
        text_width = painter.fontMetrics().width(r_text)
        painter.drawText(
            self.width() - SCORE_X_RIGHT_OFFSET - text_width,
            TEXT_Y_SCORE,
            r_text
        )

    def _draw_game_state(self, painter: QPainter):
        """Отрисовывает сообщения о состоянии игры."""
        painter.setPen(QPen(COLOR_LINES))
        if self.is_paused:
            painter.setFont(FONT_PAUSE)
            text = "Paused"
            x = (self.width() - painter.fontMetrics().width(text)) // 2
            painter.drawText(x, TEXT_Y_MESSAGE, text)
        elif not any((self.is_game_started, self.set_over, self.game_over)):
            painter.setFont(FONT_START)
            text = "Press Enter to Start"
            x = (self.width() - painter.fontMetrics().width(text)) // 2
            painter.drawText(x, TEXT_Y_MESSAGE, text)
        elif self.set_over and not self.game_over:
            painter.setFont(FONT_PAUSE)
            text = "Set Over!"
            x = (self.width() - painter.fontMetrics().width(text)) // 2
            painter.drawText(x, TEXT_Y_MESSAGE, text)
            painter.setFont(FONT_START)
            text = "Press Enter to Continue"
            x = (self.width() - painter.fontMetrics().width(text)) // 2
            painter.drawText(x, TEXT_Y_SECONDARY, text)
        elif self.game_over:
            painter.setFont(FONT_PAUSE)
            winner = "Player Wins!" if self.left_sets >= 3 else "Guest Wins!"
            x = (self.width() - painter.fontMetrics().width(winner)) // 2
            painter.drawText(x, TEXT_Y_MESSAGE, winner)
            painter.setFont(FONT_START)
            text = "Press Enter to Restart"
            x = (self.width() - painter.fontMetrics().width(text)) // 2
            painter.drawText(x, TEXT_Y_SECONDARY, text)

    def keyPressEvent(self, event):
        """Обрабатывает нажатия клавиш для управления игрой."""
        if event.key() == Qt.Key_Escape and self.is_game_started:
            self.is_paused = not self.is_paused
            if not self.is_paused:
                self.resume_time = time.time()
            self.update()
            return

        if event.key() == Qt.Key_Return:
            self._handle_enter_key()
            return

        # Управление левой ракеткой (W/Ц или S/Ы)
        if event.key() in (Qt.Key_W, 1062):  # 1062 - код для "Ц"
            self.left_paddle_dy = -self.paddle_speed
        elif event.key() in (Qt.Key_S, 1067):  # 1067 - код для "Ы"
            self.left_paddle_dy = self.paddle_speed

        # Управление правой ракеткой (Up/Down)
        if event.key() == Qt.Key_Up:
            self.right_paddle_dy = -self.paddle_speed
        elif event.key() == Qt.Key_Down:
            self.right_paddle_dy = self.paddle_speed

    def _handle_enter_key(self):
        """Обрабатывает нажатие Enter для старта/рестарта игры."""
        if not any((self.is_game_started, self.set_over, self.game_over)):
            self.is_game_started = True
            self.is_paused = False
            self._reset_ball()
        elif self.set_over and not self.game_over:
            self.left_score = 0
            self.right_score = 0
            self.set_over = False
            self.is_game_started = True
            self._reset_ball()
        elif self.game_over:
            self.left_score = 0
            self.right_score = 0
            self.left_sets = 0
            self.right_sets = 0
            self.is_game_started = False
            self.game_over = False
            self.set_over = False
            self._reset_ball()
        self.update()

    def keyReleaseEvent(self, event):
        """Обрабатывает отпускание клавиш для остановки ракеток."""
        if event.key() in (Qt.Key_W, Qt.Key_S, 1062, 1067):
            self.left_paddle_dy = 0
        if event.key() in (Qt.Key_Up, Qt.Key_Down):
            self.right_paddle_dy = 0

    def _update_game(self):
        """Обновляет состояние игры."""
        if self.is_paused or not self.is_game_started or \
                self.game_over or self.set_over:
            return

        current_time = time.time()
        if current_time - self.last_score_time < GOAL_DELAY or \
                current_time - self.resume_time < PAUSE_DELAY:
            return

        # Обновление позиций ракеток
        self.left_paddle_y += self.left_paddle_dy
        self.right_paddle_y += self.right_paddle_dy
        self.left_paddle_y = max(0, min(self.left_paddle_y,
                                        self.height() - self.paddle_height))
        self.right_paddle_y = max(0, min(self.right_paddle_y,
                                         self.height() - self.paddle_height))

        # Обновление позиции мяча
        self.ball_x += self.ball_dx
        self.ball_y += self.ball_dy

        # Отскок от стен
        if self.ball_y <= 0 or self.ball_y >= self.height() - self.ball_size:
            self.ball_dy = -self.ball_dy

        # Отскок от ракеток
        if (self.ball_x <= PADDLE_LEFT_X + self.paddle_width and
                self.left_paddle_y <= self.ball_y + self.ball_size / 2 <=
                self.left_paddle_y + self.paddle_height):
            self.ball_dx = abs(self.ball_dx) + BALL_SPEED_INCREMENT
            self.ball_dy += BALL_SPEED_INCREMENT if self.ball_dy > 0 \
                else -BALL_SPEED_INCREMENT
        elif (self.ball_x >= self.width() - PADDLE_RIGHT_X_OFFSET -
              self.ball_size and
              self.right_paddle_y <= self.ball_y + self.ball_size / 2 <=
              self.right_paddle_y + self.paddle_height):
            self.ball_dx = -abs(self.ball_dx) - BALL_SPEED_INCREMENT
            self.ball_dy += BALL_SPEED_INCREMENT if self.ball_dy > 0 \
                else -BALL_SPEED_INCREMENT

        # Проверка голов
        if self.ball_x <= 0:
            self.right_score += 1
            self.last_score_time = time.time()
            self._check_game_over()
            if not self.set_over and not self.game_over:
                self._reset_ball()
        elif self.ball_x >= self.width():
            self.left_score += 1
            self.last_score_time = time.time()
            self._check_game_over()
            if not self.set_over and not self.game_over:
                self._reset_ball()

        self.update()

    def _reset_ball(self):
        """Сбрасывает мяч в начальную позицию."""
        self.ball_x = 292
        self.ball_y = 217
        self.left_paddle_y = 175
        self.right_paddle_y = 175
        if self.is_game_started and not self.game_over:
            self.ball_dx = self.ball_speed * random.choice((1, -1))
            self.ball_dy = self.ball_speed * random.choice((1, -1))
        else:
            self.ball_dx = 0
            self.ball_dy = 0

    def _check_game_over(self):
        """Проверяет завершение сета или матча."""
        if (self.left_score >= SET_WIN_SCORE or
                self.right_score >= SET_WIN_SCORE) and \
                abs(self.left_score - self.right_score) >= SET_WIN_MARGIN:
            self.set_over = True
            self._reset_ball()
            if self.left_score > self.right_score:
                self.left_sets += 1
            else:
                self.right_sets += 1
            if self.left_sets >= MATCH_WIN_SETS or \
                    self.right_sets >= MATCH_WIN_SETS:
                self.game_over = True
                self.is_game_started = False
            self.update()


if __name__ == '__main__':
    app = QApplication(sys.argv)
    auth_window = AuthWindow()
    auth_window.show()
    app.exec_()

    if auth_window.get_authenticated_user():
        game = PingPong(username=auth_window.get_authenticated_user())
        game.show()
        sys.exit(app.exec_())
