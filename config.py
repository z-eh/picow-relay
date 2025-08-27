import json
from utils import Utils

class Config:
    def __init__(self, config : dict):
        self.relay_size = int(Utils.default_if_none(config.get("relay_size"), "4"))
        self.relay_address = int(Utils.default_if_none(config.get("relay_address"), "32"))
        self.relay_scl = Utils.default_if_none(config.get("relay_scl"), "GP5")
        self.relay_sda = Utils.default_if_none(config.get("relay_sda"), "GP4")
        self.wifi_mode = Utils.default_if_none(config.get("wifi_mode"), "ap")
        self.wifi_ssid = Utils.default_if_none(config.get("wifi_ssid"), "PicoW")
        self.wifi_password = Utils.default_if_none(config.get("wifi_password"), "")
        self.wifi_ip_mode = Utils.default_if_none(config.get("wifi_ip_mode"), "dhcp")
        self.wifi_ip_address = Utils.default_if_none(config.get("wifi_ip_address"), "")
        self.wifi_ip_subnet = Utils.default_if_none(config.get("wifi_ip_subnet"), "")
        self.wifi_ip_gateway = Utils.default_if_none(config.get("wifi_ip_gateway"), "")
        self.wifi_ip_dns = Utils.default_if_none(config.get("wifi_ip_dns"), "")

    @staticmethod
    def validate(config : dict) -> list[str]:
        errors = list()

        if config is None or type(config) is not dict:
            errors.append("config is empty or not a dictionary")

        if config["wifi_mode"] not in ["ap", "station"]:
            errors.append("wifi_mode only valid as: ap, station")

        if len(config["wifi_ssid"]) == 0:
            errors.append("wifi_ssid minimum length is 1")
        
        if Utils.str_to_pin(config["relay_scl"]) is None:
            errors.append("invalid pin for relay_scl")
        
        if Utils.str_to_pin(config["relay_sda"]) is None:
            errors.append("invalid pin for relay_sda")

        if config["wifi_ip_mode"] not in ["dhcp", "static"]:
            errors.append("wifi_ip_mode only valid as: dhcp, static")

        if config["wifi_ip_mode"] == "static":
            if not Utils.is_valid_ip(config["wifi_ip_address"]):
                errors.append("wifi_ip_address is not valid")

            if not Utils.is_valid_ip(config["wifi_ip_gateway"]):
                errors.append("wifi_ip_gateway is not valid")

            if not Utils.is_valid_ip(config["wifi_ip_dns"]):
                errors.append("wifi_ip_dns is not valid")

            if not Utils.is_valid_subnet(config["wifi_ip_subnet"]):
                errors.append("wifi_ip_subnet is not valid")

        return errors

    @staticmethod
    def write(config : Config, filename : str) -> bool:
        try:
            with open(filename, "w") as file:
                file.write(repr(config))

            return True
        except:
            return False

    @staticmethod
    def read(filename : str) -> Config | None:
        try:
            with open(filename, "r") as file:
                return Config(json.load(file))
        except:
            return None
        
    @staticmethod
    def to_dict(config : Config) -> dict:
        return {
            "relay_size": config.relay_size,
            "relay_address": config.relay_address,
            "relay_scl": config.relay_scl,
            "relay_sda": config.relay_sda,
            "wifi_mode": config.wifi_mode,
            "wifi_ssid": config.wifi_ssid,
            "wifi_password": config.wifi_password,
            "wifi_ip_mode": config.wifi_ip_mode,
            "wifi_ip_address": config.wifi_ip_address,
            "wifi_ip_subnet": config.wifi_ip_subnet,
            "wifi_ip_gateway": config.wifi_ip_gateway,
            "wifi_ip_dns": config.wifi_ip_dns
        }

    def __repr__(self):
        return json.dumps(Config.to_dict(self))