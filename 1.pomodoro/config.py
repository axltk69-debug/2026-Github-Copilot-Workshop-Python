import os


class Config:
    WORK_DURATION = int(os.getenv("WORK_DURATION", "1500"))
    BREAK_DURATION = int(os.getenv("BREAK_DURATION", "300"))
    DB_PATH = os.getenv("DB_PATH", "pomodoro.db")
    TESTING = False


class DevelopmentConfig(Config):
    DEBUG = True


class TestConfig(Config):
    TESTING = True
    DB_PATH = ":memory:"
