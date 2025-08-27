import time
import busio
import xl9535_relay
import wifi
import json
import microcontroller
import gc
from exitexception import ExitException
from config import Config
from utils import Utils
from relays import Relays
from adafruit_httpserver import Server, Request, Response
from adafruit_httpserver.status import NO_CONTENT_204, BAD_REQUEST_400
from ipaddress import IPv4Address
import socketpool

try:
    mac_bytes = wifi.radio.mac_address
    mac_hex = "{:02x}{:02x}{:02x}".format(mac_bytes[-3], mac_bytes[-2], mac_bytes[-1]).upper()   
    default_config = Config({
        "wifi_ssid": f"PicoW_{mac_hex}"
    })
    config_file = "config.json"

    if not Utils.file_exists(config_file):
        print(f"Writing default config to config file: {config_file}")
        success = Config.write(default_config, config_file)
        print("Configuration created successfully" if success else "Configration creation failed")
        if not success:
            raise ExitException(1)

    config = Config.read(config_file)

    if config.relay_sda is None or config.relay_scl is None:
        print("Invalid config relay_sda or relay_scl is not defined properly")
        raise ExitException(1)

    try:
        i2c = busio.I2C(Utils.str_to_pin(config.relay_scl), Utils.str_to_pin(config.relay_sda))
    except RuntimeError as e:
        print("I2C init failed")
        print(e)

    try:
        board_controller = xl9535_relay.XL9535_KXV5(i2c, config.relay_address)
    except Exception as e:
        print(e)

    try:
        wifi.radio.hostname = f"pw-{mac_hex}"

        if config.wifi_mode == "ap":
            print("Creating Access Point")
            wifi.radio.start_ap(config.wifi_ssid, config.wifi_password)
        if config.wifi_mode == "station":
            print(f"Connecting to SSID={config.wifi_ssid}")
            MAX_RETRIES = 5
            RETRY_DELAY_SECONDS = 3

            attempts = 0
            connection_success = False
            while not connection_success and attempts < MAX_RETRIES:
                try:
                    attempts += 1
                    print(f"Try to connect ({attempts}/{MAX_RETRIES})...")
                    wifi.radio.connect(config.wifi_ssid, config.wifi_password)
                    if config.wifi_ip_mode == "static":
                        wifi.radio.set_ipv4_address(
                            ipv4=IPv4Address(config.wifi_ip_address),
                            netmask=IPv4Address(config.wifi_ip_subnet),
                            gateway=IPv4Address(config.wifi_ip_gateway),
                            ipv4_dns=IPv4Address(config.wifi_ip_dns)
                        )
                    print("Connected.")
                    connection_success = True
                except Exception as e:
                    print(f"Connection failed: {e}")
                    if attempts < MAX_RETRIES:
                        print(f"Retrying after {RETRY_DELAY_SECONDS} seconds...")
                        time.sleep(RETRY_DELAY_SECONDS)

            if not connection_success:
                print("Connection failed. Creating default AP.")
                wifi.radio.start_ap(default_config.wifi_ssid, "")

    except Exception as e:
        print(e)
        raise ExitException(1)

    relays = Relays(board_controller, config)

    pool = socketpool.SocketPool(wifi.radio)
    server = Server(pool, "/static", debug=True)

    @server.route("/reset")
    def reset(request: Request):
        microcontroller.reset()
        return Response(request, status=NO_CONTENT_204)

    @server.route("/config",["GET","POST"])
    def config_handler(request: Request):
        if request.method == "GET":
            return Response(request, repr(config), content_type="application/json")
        
        if request.method == "POST":
            config_content = request.json()
            errors = Config.validate(config_content)

            if len(errors) == 0:
                new_config = Config(config_content)

                if not Config.write(new_config, config_file):
                    errors.append("Failed to save config")
                    print("Failed to save config")

            return Response(
                request,
                json.dumps({
                    "success": len(errors) == 0,
                    "errors": errors
                }),
                content_type="application/json"
            )
        return Response(status=BAD_REQUEST_400)

    @server.route("/relays")
    def get_relays(request: Request):
        return Response(request, repr(relays), content_type="application/json")

    @server.route("/relays/<state>")
    def set_relays(request: Request, state : str):
        relays.set_all(1 if int(state) == 1 else 0)
        
        return Response(request, status=NO_CONTENT_204)

    @server.route("/relay/<relay>/<state>")
    def set_relay(request: Request, relay: str, state: str):
        try:
            relay_index = int(relay) - 1
            if 0 <= relay_index < len(relays.values):
                relays.set(relay_index, 1 if state == "1" else 0)
                return Response(request, status=NO_CONTENT_204)
            else:
                return Response(request, "Relay not found", status=404)
        except (ValueError):
            return Response(request, "Invalid relay index", status=400)
    
    print(f"Szerver indítása a 0.0.0.0:80 címen...")
    server.serve_forever('0.0.0.0', 80)
except ExitException as e:
    print(f"App exited with code: {e.exit_code}")