# Bluetooth and framing

[Overview](../README.md) · [Record layouts](records.md) · [Validation](evidence.md)

## Two ways to receive heart rate

| Path | Service | Characteristic | Use |
|---|---|---|---|
| Live HR | `180D` | `2A37` notify | Measurements while the device is actively reporting |
| History | `1B1B` | `797ae4e9-2e58-4fe8-b48d-b5c79599fb9b` notify | Ring protocol replies and history |
| History | `1B1B` | `63e30bad-4206-4596-839f-e47cbf7a4b5d` write | Ring protocol requests |

Select the characteristic **under its parent service**. In the tested device the notification UUID also appeared under `1B1A`, identified as firmware transfer in [SamsungOpenRing §4](https://github.com/TheVellichor/SamsungOpenRing/blob/master/docs/RFC-SGR-001-Samsung-Galaxy-Ring-Protocol.md). A log line with just the UUID cannot settle which service emitted it.

On Android, enabling notifications on `2A37` succeeded before any measurements arrived. A walking exercise using the Ring as an HR monitor produced live notifications. A synthetic value of `06 48 00 00 00 00` reports contact detected and 72 bpm. The flags select an 8-bit HR and do not announce RR intervals. Do not decode trailing padding as beats. We have no evidence that enabling notifications alone starts continuous measurement.

## History exchange

The following observations describe an already initialized device. Pairing, setup, clock configuration and capabilities precede a history request. On iOS, failed subscription attempts included insufficient authentication and insufficient encryption. Neither failure means history is empty. We subsequently received stored data on iOS without keeping the Android phone connected.

| Stage | Observed bytes or behavior |
|---|---|
| Initial status | Nine bytes matching `01 01 43 01 pp 02 ?? 03 ??`. Byte 4 is battery percent when in 0–100. |
| Health response | Prefix `0A 0A 01 A0` |
| History request | Prefix `0A 0A 01 03`. In the observed 34-byte request, bytes 18–21 store the start time in Ring seconds, little-endian. Zero requested full history. |
| Request accepted | Prefix `0A 0A 01 43 E0 03 00 04 02 01 01` |
| Data | One or more sequences with prefix `0A 0A 3F` |
| Summary-only case | Acceptance followed by a 35-byte notification starting `0A 0A 01 82 02 E0` and ending `07 01`, with no intervening fragments. Check the full exchange before classifying it. |

A summary alone establishes zero data packets for that request. It does not establish that the device has no stored measurements. No retention duration or deletion behavior has been verified. The tested reader did not issue a command to clear history.

## Reassembly

All offsets are zero-based. A history notification has an eight-byte header.

| Bytes | Format | Meaning |
|---|---|---|
| 0–2 | `0A 0A 3F` | History channel |
| 3 | `08`, `09`, `0A` | Begin, fragment, end |
| 4–7 | u32 LE | Sequence number, zero at begin |
| 8 onward | Bytes | Append only for a fragment |

For example, a transfer with two fragments has sequence numbers 0, 1, 2, 3. Begin at zero, require the next sequence number at each step and concatenate fragment bodies in order. A new begin interrupts any unfinished message. Quarantine incomplete messages. A single sync can contain multiple complete transfers.

## Reading the assembled bytes

Each group starts with one record ID. Then read a continuation byte, a length when applicable, and one body. A continuation of 1 means another body of the **same ID** follows, starting at its continuation byte. A 0 ends the group. The next byte, if present, is a new ID.

```text
ID | 01 | length | body A | 00 | length | body B | next ID …
```

IDs 7 and 16 omit the length and use fixed bodies of 57 and 59 bytes, respectively. The other [observed IDs](records.md) use a little-endian u32 body length. The length excludes its own four bytes. An unknown ID may have a different framing rule. A guessed length can misalign every later record. Preserve the assembled message privately and stop decoding at that point.

## Repeat syncs

Store measurement time separately from download time. Use a committed measurement timestamp for incremental requests and allow overlap for late records. A one-day lookback worked in the trial. This is a client policy. Keep repeated transfers idempotent. Distinguish the device, record family, field, timestamp and applicable window. If two records disagree, retain both sources for investigation. Do not advance a cursor just because the request was accepted.
