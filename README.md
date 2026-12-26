# DecoderRing

An independent reference for reading Samsung Galaxy Ring health history over Bluetooth Low Energy. The observations come from standalone and paired syncs on a single Galaxy Ring model. Other firmware and hardware revisions may behave differently.

A spot heart rate, a one-minute summary and a workout sample can all describe the same minute. The Ring also puts a second HR series inside a temperature record. This guide shows how to tell those sources apart, how to recover their timestamps and where a decoder can lose data.

| If you want to… | Start here |
|---|---|
| Identify the data service and assemble a history message | [Bluetooth and framing](docs/transport.md) |
| Decode a record using byte offsets and units | [Record layouts](docs/records.md) |
| See what was compared against Samsung data | [Validation and open questions](docs/evidence.md) |
| Try a worked example without a Ring | [Synthetic examples](examples/synthetic.py) |

## Try it offline

With Python 3.10 or later, run these commands from the repository root. They use only the standard library and generated data.

```sh
python3 examples/synthetic.py
python3 -m unittest discover -s examples -v
```

The example creates one history message containing two spot readings and a temperature record, splits it across notifications, then recovers the measurements. Change the fragment size to see why a Bluetooth notification boundary tells you nothing about a record boundary.

## What we learned

- An automatically detected walk contained roughly ten-second HR samples in the exercise record itself. A reader that only imports the heart-rate record misses that detail.
- A sleep summary gives the session boundaries. A separate record contains motion-related fields and interval data. No discrete stage stream appeared in the captures studied here.
- A successful history request can end with a short summary and zero measurement fragments. A repeat request can also return records already received.
- We can identify a raw oxygen record. We have no validated conversion to an SpO₂ percentage.

These are protocol observations. Health scores, sleep classifiers and estimates that fill gaps between measurements are downstream choices.

## Related work

[SamsungOpenRing’s protocol reference](https://github.com/TheVellichor/SamsungOpenRing/blob/master/docs/RFC-SGR-001-Samsung-Galaxy-Ring-Protocol.md) provided the starting point for service identification and the record catalog. These notes focus on field layouts and comparisons we could reproduce during independent integration testing. The [Bluetooth SIG Heart Rate Service](https://www.bluetooth.com/specifications/specs/heart-rate-service-1-0/) describes the standard live measurement path.

[Contributions](CONTRIBUTING.md) are welcome, especially independent checks on other firmware. Please keep personal logs private.

[MIT license](LICENSE) for this repository’s original documentation and examples. This project is independent of Samsung, SamsungOpenRing and OpenStrap. No vendor software, OpenStrap source, personal recordings or app binaries are included.
