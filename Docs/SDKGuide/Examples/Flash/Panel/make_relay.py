"""Build the original Relay.swf example with Python 3.10+. No game files needed."""
from pathlib import Path
from struct import pack


def word(n):
    return pack("<H", n)


def bits(*fields):
    value = "".join(f"{n & ((1 << width) - 1):0{width}b}" for width, n in fields)
    value += "0" * (-len(value) % 8)
    return int(value, 2).to_bytes(len(value) // 8, "big")


def bounds(width, height):
    return bits((5, 15), (15, 0), (15, width * 20), (15, 0), (15, height * 20))


def tag(code, data=b""):
    size = len(data)
    length = pack("<I", size) if size >= 63 else b""
    return word(code * 64 + min(63, size)) + length + data


def rectangle(number, w, h, color):
    # DefineShape3 with one solid fill and four straight edges in twips.
    edges = [(6, 5), (5, 1), (1, 0), (1, 0), (1, 1)]
    for vertical, length in [(0, w), (1, h), (0, -w), (1, -h)]:
        edges.extend([(2, 3), (4, 13), (1, 0), (1, vertical), (15, length * 20)])
    shape = word(number) + bounds(w, h) + b"\x01\x00" + bytes.fromhex(color + "ff")
    return tag(32, shape + b"\x00" + bits((4, 1), (4, 0), *edges, (6, 0)))


def string(s):
    return s.encode("ascii") + b"\0"


def place(number, depth, x, y, name=""):
    matrix = bits((2, 0), (5, 15), (15, x * 20), (15, y * 20))
    flags = 0x26 if name else 0x06
    return tag(26, bytes([flags]) + word(depth) + word(number) + matrix +
               (string(name) if name else b""))


def action(code, data):
    return bytes([code]) + word(len(data)) + data


def push(value):
    return action(0x96, b"\0" + string(value) if isinstance(value, str)
                  else b"\x07" + pack("<i", value))


def variable(name):
    return push(name) + b"\x1c"


def function(name, params, body):
    header = string(name) + word(len(params)) + b"".join(map(string, params))
    return action(0x9B, header + word(len(body))) + body


def send(event):
    # fscommand("FP_Sample_Relay_" + event, "Ticket=" + _root.ticket)
    return (push("FSCommand:FP_Sample_Relay_" + event) + push("Ticket=") +
            variable("_root") + push("ticket") + b"\x4e\x21" + action(0x9A, b"\0"))


def button(number, shape, event):
    # Same hit area in every state. Fire once on release over the button.
    records = b"\x0f" + word(shape) + word(1) + b"\0\0\0"
    return tag(34, word(number) + b"\0" + word(len(records) + 2) + records +
               word(0) + word(8) + send(event) + b"\0")


def build():
    # Three lamps and controls use only vector geometry, with no shared library.
    tags = [
        rectangle(1, 334, 178, "d5b674"), rectangle(2, 328, 172, "10242d"),
        rectangle(3, 68, 19, "29444a"), rectangle(4, 64, 15, "65f7cf"),
        rectangle(5, 234, 53, "206962"), rectangle(6, 53, 53, "834b43"),
        rectangle(7, 5, 5, "fff2cc"),
        tag(39, word(8) + word(1) + place(4, 1, 0, 0) + tag(1) + tag(0)),
        button(9, 5, "Pulse"), button(10, 6, "Close"),
    ]
    def draw(number, x, y, name=""):
        tags.append(place(number, len(tags), x, y, name))

    glyphs = {
        "R": (6, 5, 6, 5, 5), "E": (7, 4, 6, 4, 7), "L": (4, 4, 4, 4, 7),
        "A": (2, 5, 7, 5, 5), "Y": (5, 5, 2, 2, 2), "P": (6, 5, 6, 4, 4),
        "U": (5, 5, 5, 5, 7), "S": (7, 4, 7, 1, 7), "X": (5, 5, 2, 5, 5)
    }
    def label(text, x, y):
        for char in text:
            for row, mask in enumerate(glyphs[char]):
                for col in range(3):
                    if mask & (4 >> col):
                        draw(7, x + col * 5, y + row * 5)
            x += 20

    draw(1, 153, 151)
    draw(2, 156, 154)
    label("RELAY", 273, 172)
    for i in range(3):
        draw(3, 190 + 96 * i, 212)
        draw(8, 192 + 96 * i, 214, f"lamp{i}")
    draw(9, 170, 253)
    draw(10, 417, 253)
    label("PULSE", 240, 267)
    label("X", 436, 267)

    # Refresh(key, remaining) stores the new ticket and lights one bar per charge.
    body = variable("_root") + push("ticket") + variable("key") + b"\x4f"
    for i in range(3):
        body += (variable("_root") + push(f"lamp{i}") + b"\x4e" + push("_visible") +
                 push(i) + variable("remaining") + b"\x48\x4f")
    # The game crops the right quarter of the stage at 4:3. Shift the
    # 640-wide panel left 80 stage units so its center stays in view.
    narrow = variable("height") + push(4) + b"\x0c" + variable("width") + push(3) + b"\x0c\x48\x12"
    shift = variable("_root") + push("_x") + push(-80) + narrow + b"\x0c\x4f"
    script = function("SetRes", ["width", "height"], shift)
    script += function("Refresh", ["key", "remaining"], body + send("Ready"))
    script += function("AcceptOrSelect", [], send("Pulse"))
    script += function("CancelOrExit", [], send("Close"))
    tags.extend([tag(12, script + b"\x07\0"), tag(1), tag(0)])
    data = bounds(640, 480) + word(24 * 256) + word(1) + b"".join(tags)
    return b"FWS\x06" + pack("<I", len(data) + 8) + data


if __name__ == "__main__":
    output = Path(__file__).with_name("Relay.swf")
    with output.open("xb") as stream:
        stream.write(build())
    print(output)
