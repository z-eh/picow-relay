# SPDX-FileCopyrightText: 2024 Mike Causer, port to CircuitPython by Gemini
# SPDX-License-Identifier: MIT

"""
CircuitPython driver for XL9535 KxV5 Relay boards.
Original MicroPython library by Mike Causer: https://github.com/mcauser/micropython-xl9535-kxv5-relay
"""

from adafruit_bus_device.i2c_device import I2CDevice

# Registers
_XL9535_OUTPUT_PORT0 = 0x02
_XL9535_INVERSION_PORT0 = 0x04
_XL9535_CONFIG_PORT0 = 0x06

class XL9535_KXV5:
    """Driver for the XL9535 KxV5 relay board."""

    def __init__(self, i2c, address=0x20):
        # In CircuitPython, we use I2CDevice to handle bus locking
        self._i2c_device = I2CDevice(i2c, address)
        self._buf1 = bytearray(1)
        self._buf2 = bytearray(2)
        self._buf3 = bytearray(3)
        self.init()

    def _write_register(self, reg, data):
        """Helper to write data to a specific register."""
        buffer = bytearray(len(data) + 1)
        buffer[0] = reg
        buffer[1:] = data
        with self._i2c_device as i2c:
            i2c.write(buffer)

    def _read_register_into(self, reg, buf):
        """Helper to read data from a register into a buffer."""
        self._buf1[0] = reg
        with self._i2c_device as i2c:
            i2c.write_then_readinto(self._buf1, buf)

    def init(self):
        """Initializes the board to a default safe state."""
        # Set inversion off
        self._buf2[0] = 0x00
        self._buf2[1] = 0x00
        self._write_register(_XL9535_INVERSION_PORT0, self._buf2)

        # All relays off
        self.relays(0)
        
        # All circuits enabled
        self.circuits(0xFFFF)

    def relay(self, num, value=None):
        """Get or set the state of a single relay."""
        if not 0 <= num <= 15:
            raise ValueError("Relay number must be 0-15")
        
        current_state = self.relays()
        
        if value is None:
            # Get relay status
            return (current_state >> num) & 1 == 1
        
        # Set relay status
        if value:
            new_state = current_state | (1 << num)
        else:
            new_state = current_state & ~(1 << num)
        
        self.relays(new_state)

    def relays(self, value=None):
        """Get or set the state of all relays at once using a 16-bit integer."""
        if value is None:
            # Get all relays
            self._read_register_into(_XL9535_OUTPUT_PORT0, self._buf2)
            return (self._buf2[1] << 8) | self._buf2[0]
        
        # Set all relays
        if not 0 <= value <= 65535:
            raise ValueError("Value must be 0-65535")
            
        self._buf2[0] = value & 0xFF
        self._buf2[1] = (value >> 8) & 0xFF
        self._write_register(_XL9535_OUTPUT_PORT0, self._buf2)


    def circuit(self, num, value=None):
        """Get or set the enabled status of a single circuit."""
        if not 0 <= num <= 15:
            raise ValueError("Circuit number must be 0-15")
        
        current_state = self.circuits()
        
        if value is None:
            # Get circuit status
            return (current_state >> num) & 1 == 1
            
        # Set circuit status
        if value:
            new_state = current_state | (1 << num)
        else:
            new_state = current_state & ~(1 << num)
            
        self.circuits(new_state)

    def circuits(self, value=None):
        """Get or set the enabled status of all circuits at once."""
        if value is None:
            # Get all circuits
            self._read_register_into(_XL9535_CONFIG_PORT0, self._buf2)
            # The register is inverted (0=enabled), so we XOR to make it intuitive (1=enabled)
            raw_value = (self._buf2[1] << 8) | self._buf2[0]
            return raw_value ^ 0xFFFF
        
        # Set all circuits
        if not 0 <= value <= 65535:
            raise ValueError("Value must be 0-65535")
        
        # Invert the value to match the hardware's logic (0=enabled)
        inverted_value = value ^ 0xFFFF
        self._buf2[0] = inverted_value & 0xFF
        self._buf2[1] = (inverted_value >> 8) & 0xFF
        self._write_register(_XL9535_CONFIG_PORT0, self._buf2)