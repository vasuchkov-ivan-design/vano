
import sqlite3
import hashlib

# Константы для базы данных
DATABASE_NAME = "users.db"
CREATE_TABLE_SQL = """
    CREATE TABLE IF NOT EXISTS users (
        username TEXT PRIMARY KEY,
        password_hash TEXT NOT NULL
    )
"""


def init_db():
    """Инициализирует базу данных, создавая таблицу users,
    если она не существует."""
    with sqlite3.connect(DATABASE_NAME) as conn:
        cursor = conn.cursor()
        cursor.execute(CREATE_TABLE_SQL)
        conn.commit()


def hash_password(password: str) -> str:
    """Хеширует пароль с использованием SHA-256.

    Args:
        password: Пароль в виде строки.
    Returns:
        Хеш пароля в виде строки.
    """
    return hashlib.sha256(password.encode()).hexdigest()


def register_user(username: str, password: str) -> bool:
    """Регистрирует нового пользователя в базе данных.

    Args:
        username: Имя пользователя.
        password: Пароль пользователя.
    Returns:
        True, если регистрация успешна, False,
        если пользователь уже существует.
    """
    with sqlite3.connect(DATABASE_NAME) as conn:
        cursor = conn.cursor()
        try:
            password_hash = hash_password(password)
            cursor.execute(
                "INSERT INTO users "
                "(username, password_hash) VALUES (?, ?)",
                (username, password_hash)
            )
            conn.commit()
            return True
        except sqlite3.IntegrityError:
            return False


def authenticate_user(username: str, password: str) -> bool:
    """Проверяет, существует ли пользователь с указанным
    именем и паролем.

    Args:
        username: Имя пользователя.
        password: Пароль пользователя.
    Returns:
        True, если пользователь существует и пароль верный,
        иначе False.
    """
    with sqlite3.connect(DATABASE_NAME) as conn:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT password_hash FROM users "
            "WHERE username = ?",
            (username,)
        )
        result = cursor.fetchone()
        if result:
            stored_password_hash = result[0]
            return stored_password_hash == hash_password(password)
        return False
