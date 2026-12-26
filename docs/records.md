# Health record layouts

[Overview](../README.md) · [Framing](transport.md) · [Evidence](evidence.md)

Offsets below start at the **first byte of the record body**, after the ID, continuation flag and any length. Numbers are decimal unless prefixed with `0x` or shown as hex bytes. Multi-byte numbers are little-endian. `u` and `i` mean unsigned and signed integers. `f32` is a 32-bit IEEE 754 float. Array formats use Python’s [struct notation](https://docs.python.org/3/library/struct.html).

Ring timestamps in these history bodies are unsigned seconds from **1990-01-01 00:00 UTC**. Add 631152000 to get Unix seconds. For example, Ring time zero is Unix time 631152000. Convert to local time once, after decoding. Timestamps in an app export may be milliseconds.

| Decimal | Hex | Body | Signal |
|---:|---:|---|---|
| 7 | 07 | 57 bytes | [Steps](#steps) |
| 10 | 0A | Variable | [Spot and minute HR](#heart-rate) |
| 12 | 0C | Variable | [Exercise](#exercise) |
| 16 | 10 | 59 bytes | [Sleep window](#sleep-window) |
| 19 | 13 | 36 bytes observed, length prefixed | [Stress](#stress) |
| 148 | 94 | Variable | [Activity level](#windowed-signals) |
| 149 | 95 | Variable | [Respiratory rate](#windowed-signals) |
| 150 | 96 | Variable | [HRV](#windowed-signals) |
| 225 | E1 | Variable | [Temperature and secondary HR](#temperature) |
| 226 | E2 | Variable | [Raw oxygen](#oxygen) |
| 227 | E3 | Variable | [Raw sleep](#raw-sleep) |

## Shared time header

IDs 7, 10, 12 and 19 use tag bytes 5, 1, 2 and 3 at offsets 0, 5, 10 and 15. The u32 at 6 is the start, the one at 11 the end. In these samples the u32 at 1 repeats the end. The four bytes after tag 3 are separate from the timestamps. Other IDs use different tag orders.

## Steps

The following fields follow the shared header. Tags occupy the byte immediately before the listed value.

| Offset | Tag | Type | Meaning |
|---:|---:|---|---|
| 21 | 16 | u32 | Steps in this interval |
| 26 | 17 | f32 | Distance in meters |
| 31 | 18 | f32 | Speed in meters per second |
| 36 | 19 | f32 | Samsung calorie field |
| 41 | 20 | u32 | Running steps |
| 46 | 21 | u32 | Walking steps |
| 51 | 22 | u32 | Active duration in milliseconds |
| 56 | 23 | u8 | Version field |

Walking plus running matched the interval count. Some intervals span long idle gaps. Dividing steps by the wall-clock interval can give a very different result from dividing by active duration. Sum distinct, non-overlapping bins for a daily total. Do not add workout steps a second time.

## Heart rate

IDs are easy to confuse here. Heart rate is decimal 10 (`0x0A`). Decimal 16 (`0x10`) is a sleep window.

**Spot check.** A 31-byte body has equal timestamps at 1, 6 and 11. The bpm bytes at 21, 23 and 25 agree. Their preceding tags are 32, 33 and 34. The last five bytes observed were `23 01 25 40 53` or `23 01 25 44 53`. Both forms can appear at the same timestamp with the same value. The meaning of the flag difference is unresolved.

**Minute series.** The count is a u8 at 27. Bytes 29–31 are `41 53 24`. A u32 at 32 gives the array size in bytes. It should equal four times the count and the remaining length. Starting at 36, each row is four unsigned bytes in this order.

```text
minute index | reported bpm | minimum bpm | maximum bpm
```

The timestamp is the record start plus 60 times the minute index. A gap in indices is a gap in the data. Check that the indices increase and the reported value lies between its bounds. One four-byte row represents one summary. It does not contain 60 independent samples.

## Exercise

| Offset | Type | Meaning |
|---:|---|---|
| 21 | f32 | Energy field, kcal |
| 26 | u64 | Duration in milliseconds |
| 35 | f32 | Distance in meters |
| 40 | u32 | Exercise code, 1001 for the observed walk |
| 81 | u32 | Array byte count |
| 85 | Repeated `<IffB` | Timestamp, speed, cadence, HR |

Each entry is 13 bytes. Some HR slots had no usable value. The tested walk included a short tail at or beyond the declared end. Keep the original bytes and select the half-open session interval [start, end) for analysis. The capture does not establish how the firmware decides to start a workout or whether a phone changes sensor polling.

## Sleep window

| Offset | Type | Meaning |
|---:|---|---|
| 1 | u32 | Original start |
| 6 | u32 | Original end |
| 16 | u32 | End repeated |
| 45 | u32 | Sleep latency in seconds |
| 50 | u32 | Bedtime detection delay in seconds |
| 55 | u32 | Wake detection delay in seconds |

The last three tags are 87, 88 and 89. Preserve the original window and each delay separately. The window measures time in bed. Counting all of it as time asleep or subtracting every delay from it changes the meaning.

## Stress

The 36-byte layout contains score, minimum and maximum at bytes 21, 23 and 25, with preceding tags 96, 102 and 103. Zero appears in Samsung’s records too. Its physiological meaning is unresolved. Preserve the original score and source.

## Windowed signals

For these three families the subtype is at 7. The enclosing start and end are u32 values at 18 and 23. Tag 16 at 37 introduces a u32 byte count at 38. Rows start at 42. The row timestamps are absolute Ring seconds.

| ID | Subtype | Width | Format | Fields |
|---:|---:|---:|---|---|
| 148 | 7 | 12 | `<fII` | Activity level in native units, start, end |
| 149 | 6 | 12 | `<fII` | Breaths per minute, start, end |
| 150 | 8 | 16 | `<ffII` | SDNN in ms, RMSSD in ms, start, end |

Check that the array fits and its length is divisible by the row width. Adjacent records can repeat windows. Some HRV windows overlap by design. Other windows extend past the enclosing end. Flag those separately instead of clipping timestamps or silently dropping them. Activity level is a scalar. It does not identify a calibrated acceleration axis.

## Temperature

This record contains **two arrays** in the observed layout. The header has start at 1 and end at 11.

1. Byte 37 is tag 165 (`A5`). Read the u32 byte length at 38. Starting at 42, each 16-byte row is `<IIff` with start, end, a skin temperature value in °C and another float whose meaning remains open.
2. Let `p = 42 + first_byte_length`. If present, tag 166 (`A6`) at p introduces a second u32 byte length at p + 1. Rows at p + 5 use `<IIBH` with start, end, HR and an interval field corresponding to Samsung’s `rri`. Each row takes 11 bytes.

Both arrays use minute windows ending 59 seconds after the start. Match them by timestamp. The second series contains zero placeholders and can disagree with ID 10. Keep it separate from both ordinary HR and the beat intervals in ID 227. Temperature smoothing belongs in a separate processing step.

## Oxygen

ID 226 identifies a raw oxygen payload in the record catalog. The conversion to SpO₂ remains unverified. Retain the bytes privately. A byte that happens to fall between 90 and 100 is insufficient evidence of a percentage.

## Raw sleep

The first 45 bytes are a header. Byte 17 is tag 5 and the u32 at 18 identifies the session end. Byte 40 is tag 8. The u32 at 41 is the number of frame bytes. Treat the rest of the header as sensitive.

At each frame position read eight u32 values, then a u8 count at relative offset 32. Read that many `<Bh` pairs beginning at relative offset 33. The first field is a one-byte marker and the second a **signed** interval in milliseconds. The pair `FF FF FF` represents (255, −1), a missing entry. Advance by `33 + 3 × count` and repeat to the declared end.

A 30-second grid starting at the reported session start plus the bedtime detection delay aligns with the activity series in the recordings studied. The eighth motion field is a candidate movement proxy. The grid and the interpretation of that field are inferences. Neither assigns a sleep stage.
