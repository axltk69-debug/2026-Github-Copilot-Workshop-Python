class PomodoroException(Exception):
    pass


class InvalidTimerStateError(PomodoroException):
    pass


class SessionNotFoundError(PomodoroException):
    pass
