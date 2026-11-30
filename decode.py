"""Decode a captured device management request/response to JSON.

Usage: python decode.py <file.bin>      (a *.resp.bin or *.req.bin from --dump)
"""

import sys
from pathlib import Path

from google.protobuf.json_format import MessageToJson

from interfaces import device_management_backend_pb2 as dm

CANDIDATES = (
    ("response", dm.DeviceManagementResponse),
    ("request", dm.DeviceManagementRequest),
)


def decode(path: Path) -> None:
    data = path.read_bytes()

    for label, cls in CANDIDATES:
        message = cls()
        try:
            message.ParseFromString(data)
        except Exception:
            continue

        fields = [field.name for field, _ in message.ListFields()]
        if not fields:
            continue

        print(f"# {label}: {', '.join(fields)}")
        print(MessageToJson(message, indent=2))
        return

    print(f"{path}: not a device management message ({len(data)} bytes)")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    decode(Path(sys.argv[1]))
