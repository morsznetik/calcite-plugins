"""Loopback protocol 779 probe. Hold configuration open to exercise the last-slot race."""

from contextlib import contextmanager
import io
import socket
import struct


def varint(n):
    return bytes([n]) if n < 128 else bytes([128 | (n & 127)]) + varint(n >> 7)


def read_int(stream):
    value = 0
    for shift in range(0, 35, 7):
        byte = stream.read(1)
        if not byte:
            raise EOFError("Connection closed before expected packet")
        value |= (byte[0] & 127) << shift
        if byte[0] < 128:
            return value
    raise ValueError("Invalid VarInt")


@contextmanager
def configure(name):
    with socket.create_connection(("127.0.0.1", 28741), timeout=12) as sock, sock.makefile("rb") as stream:
        def send(packet, data=b""):
            body = varint(packet) + data
            sock.sendall(varint(len(body)) + body)

        def receive():
            body = io.BytesIO(stream.read(read_int(stream)))
            return read_int(body), body

        send(0, varint(779) + b"\x09localhost" + struct.pack(">H", 28741) + b"\x02")
        send(0, varint(len(name)) + name.encode("ascii") + bytes(16))
        assert receive()[0] == 2, "Login failed"
        send(3)
        while True:
            packet, body = receive()
            if packet == 15:
                send(7, b"\0")
            elif packet == 4:
                send(4, body.read())
            elif packet == 3:
                break

        def expect(position=None, message=None):
            while True:
                packet, body = receive()
                if packet == 74:
                    teleport = read_int(body)
                    xyz = body.read(24)
                    body.read(24)
                    send(0, varint(teleport) + xyz + body.read(8))
                    send(44)
                    assert position is not None, "Refused login received a play position"
                    actual = struct.unpack(">ddd", xyz)
                    assert position == actual or position == "any", actual
                    return
                if packet == 46:
                    send(28, body.read())
                elif packet == 12:
                    send(11, struct.pack(">f", 5))
                elif message and message in body.read():
                    return

        yield send, expect


def check_logins(server, log, exercise):
    with configure("Builder") as (send, expect):
        send(3)
        expect(position="any")
        exercise(server, log, [("lp user Builder permission set worlds.manage true", "Set worlds.manage true")])
        send(7, b"\x0amvtp plaza")
        expect(position=(2.5, -59, 2.5))
        send(7, b"\x0amvsetspawn")
        expect(message=b"Spawn set for plaza")
    exercise(server, log, [("", "Builder left the game")])
    with configure("SlowJoin") as (slow, refused), configure("FirstJoin") as (first, arrival):
        first(3)
        arrival(position=(2.5, -59, 2.5))
        slow(3)
        refused(message=b"World full or unavailable")
        exercise(server, log, [
            ("mvwho plaza", "plaza (1) FirstJoin"),
            ("mvmodify plaza limit 0", "Saved plaza limit = 0"),
            ("lp user FirstJoin permission set worlds.access.plaza false", "Set worlds.access.plaza false"),
        ])


def check_restart(server, log, exercise):
    with configure("FirstJoin") as (send, expect):
        send(3)
        expect(message=b"World full or unavailable")
    assert "FirstJoin joined the game" not in log.read_text()
    exercise(server, log, [("lp user FirstJoin permission set worlds.access.plaza true", "Set worlds.access.plaza true")])
    with configure("FirstJoin") as (send, expect):
        send(3)
        expect(position=(2.5, -59, 2.5))
