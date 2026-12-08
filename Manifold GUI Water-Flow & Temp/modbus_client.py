from pymodbus.client import ModbusTcpClient


IP = "172.17.8.6"
PORT = 502

# Port starting addresses
PORT_ADDRESSES = [
    200,   # Port 1
    216,   # Port 2
    300,   # Port 3
    248,   # Port 4
    232,   # Port 5
    316,   # Port 6
    332,   # Port 7
    348    # Port 8
]


class ModbusReader:

    def __init__(self):
        self.client = ModbusTcpClient(
            host=IP,
            port=PORT,
            timeout=2
        )

    def connect(self):
        """Connect to Modbus device."""
        if not self.client.connected:
            return self.client.connect()

        return True

    def read_ports(self):

        data = []

        # Try to connect
        if not self.connect():
            print("ERROR: Could not connect to Modbus device")
            return [(0, 0, 0)] * len(PORT_ADDRESSES)

        for port_number, addr in enumerate(PORT_ADDRESSES, start=1):

            try:

                # Read first 3 registers.
                #
                # Register:
                # addr     = Flow
                # addr + 1 = Temperature
                # addr + 2 = Status
                #
                result = self.client.read_holding_registers(
                    address=addr,
                    count=3
                )

                if result.isError():

                    print(
                        f"Port {port_number}: "
                        f"Modbus error at address {addr}"
                    )

                    data.append((0, 0, 0))
                    continue

                reg = result.registers

                # Make sure we received 3 registers
                if len(reg) < 3:

                    print(
                        f"Port {port_number}: "
                        f"Not enough registers received"
                    )

                    data.append((0, 0, 0))
                    continue

                # -------------------------------------------------
                # RAW VALUES
                # -------------------------------------------------

                flow_raw = reg[0]
                temp_raw = reg[1]
                status = reg[2]

                # -------------------------------------------------
                # SCALING
                # -------------------------------------------------

                # Flow:
                # Example: 315 / 62.5 = 5.04
                flow = flow_raw / 62.5

                # Temperature:
                # Example: 145 / 10 = 14.5 °C
                temp = temp_raw / 10.0

                # -------------------------------------------------
                # DEBUG
                # -------------------------------------------------

                print(
                    f"Port {port_number} | "
                    f"Address {addr} | "
                    f"Flow Raw={flow_raw} | "
                    f"Flow={flow:.2f} | "
                    f"Temp Raw={temp_raw} | "
                    f"Temp={temp:.1f} °C | "
                    f"Status={status}"
                )

                # -------------------------------------------------
                # GUI DATA
                # -------------------------------------------------

                data.append(
                    (
                        flow,
                        temp,
                        status
                    )
                )

            except Exception as e:

                print(
                    f"Port {port_number}: "
                    f"Exception: {e}"
                )

                data.append((0, 0, 0))

        return data

    def close(self):
        """Close Modbus connection."""
        if self.client.connected:
            self.client.close()


# ---------------------------------------------------------
# TEST
# ---------------------------------------------------------

if __name__ == "__main__":

    reader = ModbusReader()

    try:

        ports = reader.read_ports()

        print("\n" + "=" * 60)
        print("FINAL PORT DATA")
        print("=" * 60)

        for i, (flow, temp, status) in enumerate(ports, start=1):

            print(
                f"Port {i}: "
                f"Flow = {flow:.2f}, "
                f"Temp = {temp:.1f} °C, "
                f"Status = {status}"
            )

    finally:

        reader.close()