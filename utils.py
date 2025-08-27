import os
import board
from ipaddress import IPv4Address

class Utils:
    @staticmethod
    def file_exists(filename):
        try:
            os.stat(filename)
            return True
        except OSError:
            return False

    @staticmethod
    def default_if_none(value : any, default : any) -> any:
        return default if value is None else value

    @staticmethod
    def is_valid_ip(ip : str):
        try:
            IPv4Address(ip)
            return True
        except Exception as e:
            print(e)
            return False

    @staticmethod
    def is_valid_subnet(subnet : str):
        try:
            addr = IPv4Address(subnet)
        except ValueError:
            return False

        mask_int = int.from_bytes(addr.packed, 'big')
        inverted_mask = ~mask_int & 0xFFFFFFFF
        plus_one = inverted_mask + 1

        if (plus_one & (plus_one - 1)) == 0:
            return True
        else:
            return False

    @staticmethod
    def str_to_pin(pin : str) -> any:
        pin = pin.upper()

        if pin == "GP0":
            return board.GP0
        if pin == "GP1":
            return board.GP1
        if pin == "GP2":
            return board.GP2
        if pin == "GP3":
            return board.GP3
        if pin == "GP4":
            return board.GP4
        if pin == "GP5":
            return board.GP5
        if pin == "GP6":
            return board.GP6
        if pin == "GP7":
            return board.GP7
        if pin == "GP8":
            return board.GP8
        if pin == "GP9":
            return board.GP9
        if pin == "GP10":
            return board.GP10
        if pin == "GP11":
            return board.GP11
        if pin == "GP12":
            return board.GP12
        if pin == "GP13":
            return board.GP13
        if pin == "GP14":
            return board.GP14
        if pin == "GP15":
            return board.GP15
        if pin == "GP16":
            return board.GP16
        if pin == "GP17":
            return board.GP17
        if pin == "GP18":
            return board.GP18
        if pin == "GP19":
            return board.GP19
        if pin == "GP20":
            return board.GP20
        if pin == "GP21":
            return board.GP21
        if pin == "GP22":
            return board.GP22
        if pin == "GP26":
            return board.GP26
        if pin == "GP27":
            return board.GP27
        if pin == "GP28":
            return board.GP28
        
        return None