import json
from xl9535_relay import XL9535_KXV5
from config import Config

class Relays:
    def __init__(self, board : XL9535_KXV5, config : Config):
        self.board = board
        self.reinitialize(config)

    def reinitialize(self, config : Config):
        self.size = config.relay_size
        self.values = []

        for i in range(self.size):
            self.values.append(0)

    def set(self, index : int, value : int):
        self.values[index] = value
        self.board.relay(index, value == 1)

    def set_all(self, value : int):
        for i in range(len(self.values)):
            self.values[i] = value
            self.board.relay(i, value == 1)

    def __repr__(self):
        return json.dumps(self.values)