# Evidence and open questions

[DecoderRing](../README.md) · [Transport](transport.md) · [Record layouts](records.md)

The comparisons cover one Galaxy Ring model. We checked Bluetooth notifications against corresponding Samsung Health exports and Ring plugin diagnostics. Separate standalone transfers provided additional checks. We omit capture-specific counts and timing details because they can reveal information about the wearer.

## Matched against a second representation

| Field | Check | Result |
|---|---|---|
| Steps | Join ID 7 to the Samsung pedometer records by interval start | The compared bins agreed on count, running steps, walking steps, duration, distance, speed and calories within the precision of their fields. |
| Stress | Compare ID 19 scores at matching timestamps | The compared scores agreed, including zero values. |
| Sleep summary | Compare ID 16 with the original sleep boundaries and timing fields in Samsung Health | The original boundaries agreed to the second. The processed end was earlier. The three delays matched after unit conversion. |
| Raw sleep | Compare ID 227 frame contents and signed interval pairs with Samsung’s raw sleep JSON | The frame contents and interval entries matched, including missing entries. |
| Temperature companion array | Compare both timestamps, HR and interval with the Samsung temperature export’s `hr_rri` array | The compared tuples agreed. |
| Activity | Compare ID 148 with the Ring plugin log | The activity levels and interval boundaries matched. The physical units remain unknown. |

Matching Samsung’s representation checks the decoding. Both representations originate from the same sensor, so these checks say nothing about physiological accuracy.

## Additional observations

- **Heart rate.** Different spot flags can appear with the same timestamp and value. Some exercise rows fell outside the session or lacked usable HR. Valid exercise readings were roughly ten seconds apart.
- **Two HR series.** Positive HR values from the thermal companion array often differed from ordinary HR at the same timestamp. Some had no counterpart. Keep source labels.
- **Windows.** Activity and HRV records can repeat start times. Breathing and HRV windows sometimes began after the enclosing end. The late HRV timestamps still need independent confirmation.
- **Sleep.** The eighth motion field aligned best with the separate activity series at the proposed start time across the tested shifts. This is preliminary support for alignment. No distinct stage records were observed. The absence of a record in these samples cannot establish what other firmware emits.

## Replication priorities

| Question | Useful independent check |
|---|---|
| Does the second temperature float have a stable meaning? | Compare both floats against separately named fields in a matching export. Report units, row count and error distribution. |
| How is raw oxygen encoded? | Align ID 226 with timestamped raw export rows from several nights. Check missing markers and channel order before attempting scaling. |
| What controls exercise recording? | Compare a phone-free walk, a phone-connected walk and a manually initiated workout. Compare ID 12 timing, valid HR rows and spot cadence. |
| How long does the Ring retain records? | Track oldest and newest record ages by ID across ordinary syncs. Report whether the same time range was requested. Repeated packets alone cannot reveal capacity. |
| What do the HR flags mean? | Count paired and unpaired flag variants across firmware releases and compare their values and timing. |
| Are stages ever sent directly? | Report record IDs and lengths around a sleep session, alongside whether the corresponding export contains stages. |

See [how to contribute](../CONTRIBUTING.md) for a privacy-preserving report format.
