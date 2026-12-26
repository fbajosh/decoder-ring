"""DecoderRing teaching example. No device access, files or personal data."""

from datetime import datetime, timedelta, timezone
from io import BytesIO
from struct import Struct, pack, unpack

HEADER = Struct("<3sBI")
CHANNEL = bytes.fromhex("0a 0a 3f")
EPOCH = datetime(1990, 1, 1, tzinfo=timezone.utc)
DEMO_TIME = int((datetime(2020, 1, 1, tzinfo=timezone.utc) - EPOCH).total_seconds())


def field(tag, value):
    return pack("<BI", tag, value)


def example_body():
    """Make two ID 10 records in one group, followed by one ID 225 record."""
    out = bytearray([10])
    for index, bpm in enumerate([72, 79]):
        t = DEMO_TIME + index * 600
        stamp = field(5, t) + field(1, t) + field(2, t) + field(3, 0)
        spot = stamp + bytes([32, bpm, 33, bpm, 34, bpm, 35, 1, 37, 64, 83])
        out.extend(pack("<BI", 1 - index, len(spot)) + spot)

    # Deliberately give the companion HR a different value at the same time.
    t = DEMO_TIME
    temp = pack("<IIff", t, t + 59, 33.5, 0.0)
    companion = pack("<IIBH", t, t + 59, 71, 845)
    prefix = field(1, t) + field(5, t + 59) + field(2, t + 59) + field(3, 0)
    thermal = (prefix + bytes(17) + field(165, len(temp)) + temp
               + field(166, len(companion)) + companion)
    out.extend(pack("<BBI", 225, 0, len(thermal)) + thermal)
    return bytes(out)


def notifications(body, size=17):
    if size < 1:
        raise ValueError("fragment size must be positive")
    yield HEADER.pack(CHANNEL, 8, 0)
    count = 0
    for offset in range(0, len(body), size):
        count += 1
        yield HEADER.pack(CHANNEL, 9, count) + body[offset:offset + size]
    yield HEADER.pack(CHANNEL, 10, count + 1)


def assemble(packets):
    """Read one isolated transfer. Reject gaps and unexpected traffic."""
    parts = []
    finished = False
    for seq, packet in enumerate(packets):
        if finished or len(packet) < HEADER.size:
            raise ValueError("unexpected or truncated notification")
        channel, marker, number = HEADER.unpack_from(packet)
        if channel != CHANNEL or number != seq:
            raise ValueError("wrong channel or sequence")
        if seq == 0:
            if marker != 8:
                raise ValueError("missing begin")
        elif marker == 9 and len(packet) > HEADER.size:
            parts.append(packet[HEADER.size:])
        elif marker == 10:
            finished = True
        else:
            raise ValueError("unexpected marker or empty fragment")
    if not finished:
        raise ValueError("missing end")
    return b"".join(parts)


def take(stream, length):
    chunk = stream.read(length)
    if len(chunk) != length:
        raise ValueError("truncated record")
    return chunk


def array(stream, tag, fmt):
    actual, length = unpack("<BI", take(stream, 5))
    row = Struct(fmt)
    if actual != tag or length % row.size:
        raise ValueError("invalid array tag or byte count")
    return list(row.iter_unpack(take(stream, length)))


def decode(body):
    """Strict subset for the two demonstration layouts. Return only on success."""
    stream = BytesIO(body)
    result = []
    while raw_id := stream.read(1):
        kind = raw_id[0]
        if kind not in (10, 225):
            raise ValueError("unsupported demo record ID")
        more = 1
        while more:
            more, size = unpack("<BI", take(stream, 5))
            if more > 1:
                raise ValueError("invalid continuation")
            record = take(stream, size)
            if kind == 10:
                if (size != 31 or record[:20:5] != bytes([5, 1, 2, 3])
                        or record[20:26:2] != bytes([32, 33, 34])
                        or record[26:] not in (bytes.fromhex("2301254053"),
                                               bytes.fromhex("2301254453"))
                        or record[1:5] != record[6:10] or record[1:5] != record[11:15]
                        or len(set(record[21:26:2])) != 1):
                    raise ValueError("unsupported spot layout")
                result.append(("spot_bpm", int.from_bytes(record[6:10], "little"), record[21]))
            else:
                fields = BytesIO(record)
                if take(fields, 37)[:20:5] != bytes([1, 5, 2, 3]):
                    raise ValueError("unexpected thermal header")
                for start, _, value, _ in array(fields, 165, "<IIff"):
                    result.append(("skin_c", start, value))
                if fields.tell() < size:
                    for start, _, bpm, rri in array(fields, 166, "<IIBH"):
                        result.extend([("thermal_bpm", start, bpm), ("thermal_rri", start, rri)])
                if fields.tell() != size:
                    raise ValueError("unknown trailing fields")
    return result


if __name__ == "__main__":
    for name, second, value in decode(assemble(notifications(example_body()))):
        print((EPOCH + timedelta(seconds=second)).isoformat(), name, value)
