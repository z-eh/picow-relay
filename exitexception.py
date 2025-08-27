class ExitException(Exception):
    def __init__(self, exit_code : int = 0):
        self.exit_code = exit_code