class InvalidInitDataError(Exception):
    def __init__(self, message: str = "Invalid Telegram InitData") -> None:
        self.message = message
        super().__init__(self.message)