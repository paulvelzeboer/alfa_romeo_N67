
#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import struct
from dataclasses import dataclass
from typing import List, Optional


@dataclass
class Key:
    value: int  # u4

    @property
    def code(self) -> int:
        """
        Reproduces the Kaitai 'instances: code' expression for a key.
        Equivalent to the KSY bit-masking and shifting logic.
        """
        v = self.value

        # Each group builds one nibble-positioned contribution and masks it.
        # Group 1 -> 0x?000
        g1 = (((v & 0x00007000) + ((v & 0x00700000) >> 8)) & 0x00007000)

        # Group 2 -> 0x0?00
        g2 = ((((v & 0x00070000) >> 8) + (v & 0x00000700)) & 0x00000700)

        # Group 3 -> 0x00?0
        g3 = ((((v & 0x70000000) >> 24) + ((v & 0x00700000) >> 16)) & 0x00000070)

        # Group 4 -> 0x000?
        g4 = ((((v & 0x07000000) >> 24) + ((v & 0x00000700) >> 8)) & 0x00000007)

        return (g1 | g2 | g3 | g4)


@dataclass
class N67Dump:
    unknown_1: bytes        # 4 bytes
    keys: List[Key]         # 7 items
    unknown_2: bytes        # 4 bytes
    rolling_code_original: int  # u4
    unknown_3: bytes        # 28 bytes
    rolling_code_present: int   # u4
    unknown_4: bytes        # 40 bytes
    next_load_location: int  # u1
    door_opening_count: int  # u1
    unknown_5: bytes        # 2 bytes
    locked_bits: int         # u1
    unknown_6: bytes        # 11 bytes

    # ---- Derived fields (instances in KSY) ----

    @property
    def locked(self) -> bool:
        return self.locked_bits == 0

    @property
    def keys_loaded(self) -> int:
        # integer division as in KSY
        return self.next_load_location // 2

    @property
    def next_key_address(self) -> int:
        return self.next_load_location * 2 + 4

    @property
    def alarm_unlock_code(self) -> Optional[Key]:
        # Guard against out-of-range
        kl = self.keys_loaded
        if 1 <= kl <= len(self.keys):
            return self.keys[kl - 1]
        return None

    @staticmethod
    def parse(data: bytes) -> "N67Dump":
        """
        Parse from a 128-byte buffer (big-endian).
        """
        if len(data) < 128:
            raise ValueError(f"Expected at least 128 bytes, got {len(data)}")

        off = 0

        def take(n: int) -> bytes:
            nonlocal off
            chunk = data[off:off + n]
            if len(chunk) != n:
                raise ValueError("Unexpected end of data")
            off += n
            return chunk

        # unknown_1: 4 bytes
        unknown_1 = take(4)

        # keys: 7 * u4 (big-endian)
        keys = []
        for _ in range(7):
            (val,) = struct.unpack(">I", take(4))
            keys.append(Key(val))

        # unknown_2: 4 bytes
        unknown_2 = take(4)

        # rolling_code_original: u4
        (rolling_code_original,) = struct.unpack(">I", take(4))

        # unknown_3: 8 + 16 + 4 = 28 bytes
        unknown_3 = take(28)

        # rolling_code_present: u4
        (rolling_code_present,) = struct.unpack(">I", take(4))

        # unknown_4: 8 + 16 + 16 = 40 bytes
        unknown_4 = take(40)

        # next_load_location: u1
        (next_load_location,) = struct.unpack(">B", take(1))

        # door_opening_count: u1
        (door_opening_count,) = struct.unpack(">B", take(1))

        # unknown_5: 2 bytes
        unknown_5 = take(2)

        # locked_bits: u1
        (locked_bits,) = struct.unpack(">B", take(1))

        # unknown_6: 11 bytes
        unknown_6 = take(11)

        # Sanity: total should be 128 bytes consumed
        if off != 128:
            raise ValueError(f"Parsed {off} bytes, expected 128")

        return N67Dump(
            unknown_1=unknown_1,
            keys=keys,
            unknown_2=unknown_2,
            rolling_code_original=rolling_code_original,
            unknown_3=unknown_3,
            rolling_code_present=rolling_code_present,
            unknown_4=unknown_4,
            next_load_location=next_load_location,
            door_opening_count=door_opening_count,
            unknown_5=unknown_5,
            locked_bits=locked_bits,
            unknown_6=unknown_6,
        )


def hexdump(b: bytes) -> str:
    return " ".join(f"{x:02X}" for x in b)


if __name__ == "__main__":
    import sys
    if len(sys.argv) != 2:
        print(f"Usage: {sys.argv[0]} dump.bin")
        sys.exit(1)

    path = sys.argv[1]
    with open(path, "rb") as f:
        data = f.read(128)

    obj = N67Dump.parse(data)

    print("=== n67_dump ===")
    print(f"Locked: {obj.locked} (locked_bits=0x{obj.locked_bits:02X})")
    print(f"Keys loaded in N67: {obj.keys_loaded}")
    print(f"Next key address: {obj.next_key_address}")
    print(f"Door opening count: {obj.door_opening_count}")
    print(f"Rolling code (original): 0x{obj.rolling_code_original:08X}")
    print(f"Rolling code (present):  0x{obj.rolling_code_present:08X}")
    print()

    for i, k in enumerate(obj.keys):
        print(f"Key[{i}]: value=0x{k.value:08X}  code={k.code:04X}")

    # Alarm unlock code (last loaded key), if valid
    auc = obj.alarm_unlock_code
    if auc is not None:
        idx = obj.keys_loaded - 1
        print(f"\nAlarm unlock code -> Key[{idx}]: value=0x{auc.value:08X}, code=0x{auc.code:04X}")
    else:
        print("\nAlarm unlock code -> <none> (keys_loaded out of range)")

    # Show unknown regions as hex if you want to inspect later:
    print("\n-- Unknown blocks (hex) --")
    print(f"unknown_1 (4):  {hexdump(obj.unknown_1)}")
    print(f"unknown_2 (4):  {hexdump(obj.unknown_2)}")
    print(f"unknown_3 (28): {hexdump(obj.unknown_3)}")
    print(f"unknown_4 (40): {hexdump(obj.unknown_4)}")
    print(f"unknown_5 (2):  {hexdump(obj.unknown_5)}")
