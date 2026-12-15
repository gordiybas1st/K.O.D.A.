"""UART эталон для испытания целостности и свежести команд Motion."""
import binascii
import struct
from dataclasses import dataclass

HEADER = struct.Struct("<BBHIIIBh")
CRC = struct.Struct("<H")
ACTIONS = ("stop", "stand", "sit", "lie", "walk_forward", "turn")


def cobs_encode(data):
    encoded = bytearray([0])
    start = 0
    for byte in data:
        if byte:
            encoded.append(byte)
        else:
            encoded[start] = len(encoded)-start
            start = len(encoded)
            encoded.append(0)
    encoded[start] = len(encoded)-start
    return bytes(encoded)


def cobs_decode(data):
    raw = bytearray()
    offset = 0
    while offset < len(data):
        size = data[offset]
        end = offset+size
        if not size or end > len(data):
            raise ValueError("invalid COBS")
        raw.extend(data[offset+1:end])
        if size < 255 and end < len(data):
            raw.append(0)
        offset = end
    return bytes(raw)


def encode(session, sequence, challenge, action, argument=0):
    payload = HEADER.pack(1,1,HEADER.size,session,sequence,challenge,ACTIONS.index(action),argument)
    return cobs_encode(payload + CRC.pack(binascii.crc_hqx(payload,0xffff))) + b"\x00"


@dataclass
class Receiver:
    session: int
    challenge: int
    issued_ms: int
    last_sequence: int = -1

    def receive(self, frame, now_ms):
        if not 1 < len(frame) <= 64 or frame[-1] or 0 in frame[:-1]:
            raise ValueError("invalid boundary")
        raw = cobs_decode(frame[:-1])
        if len(raw) != HEADER.size + CRC.size:
            raise ValueError("unexpected frame size")
        payload, crc_bytes = raw[:-2], raw[-2:]
        if binascii.crc_hqx(payload,0xffff) != CRC.unpack(crc_bytes)[0]:
            raise ValueError("bad CRC")
        v, kind, size, session, seq, challenge, action, argument = HEADER.unpack(payload)
        if (v,kind,size) != (1,1,HEADER.size) or session != self.session:
            raise ValueError("unknown version, type, or session")
        if challenge != self.challenge or not 0 <= now_ms-self.issued_ms < 200 or seq <= self.last_sequence:
            raise ValueError("stale command")
        if action >= len(ACTIONS) or argument != 0:
            raise ValueError("only fixed validated trajectories supported")
        self.last_sequence = seq
        return ACTIONS[action]
