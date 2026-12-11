# Metzler DS-Z1 fingerprint/NFC mailbox lock (`3xxq8we8`)

## Tested device

- Category: `jtmspro`
- Product ID: `3xxq8we8`
- Product name: `DS-Z1` (board `X1-V1.0`, BLE SoC `FR8018HA`)
- Transport: TuyaOS FD50, protocol `4.7`, classic login (flag `0x04` / session `0x05`)
- Battery powered, advertises for roughly 10-15 s after a wake-up (finger, card, keypad)

## What is mapped

| DP | Code | Entity |
|---:|---|---|
| 6 → 71 | `ble_unlock_check` | Lock: unlock (DP71 V4 write built from `ble_unlock_check`) |
| 46 | `manual_lock` | Lock: lock (typed bool V4 write) |
| 47 → 118 | `lock_motor_state` | Lock state (`True` = unlocked, `False` = locked) |
| 8 | `residual_electricity` | Battery (%) |
| 9 | `battery_state` | Battery state |
| 21 | `alarm_lock` | Alarm |
| 12 / 15 | `unlock_fingerprint` / `unlock_card` | Last fingerprint / card slot |
| 22 | `hijack` | Duress alarm |
| 40 | `closed_opened` | Door (open / closed) |
| 33 | `automatic_lock` | Auto-lock switch |
| 36 | `auto_lock_time` | Auto-lock time (s) |
| 31 | `beep_volume` | Lock volume (`mute`, `normal`) |

Settings writes use the V4 framing `00 <dpsSn:4> <dp> <type> <len:2> <value>` with the real
Tuya type byte and a per-connection `dpsSn` counter.

The lock is advertisement-gated and the link is released 15 s after each status read or
command to save battery.

## `ble_unlock_check` without the Tuya cloud

For a cloud-bound lock the value comes from the Tuya cloud. A locally paired lock has
none, so set your own check code first through DP70 `check_code_set`:

```text
DP70 (23 B): ffff | 0001 | 00*8 | 00 | ffff | <8 ASCII digits>
```

The lock answers with a 16-byte DP70 report, status byte (offset 15) `0x00` = success.
`ble_unlock_check` for `devices.json` is then the 19-byte DP71 reply layout, base64 encoded:

```text
0001 | ffff | <code:8> | 01 | <unix_ts:4 BE> | 00 | 00
```

The DS-Z1 accepts a static timestamp, so this value can stay in `devices.json`.
Never publish a real `ble_unlock_check`.

## Example `devices.json`

Placeholders only:

```json
{
  "AA:BB:CC:DD:EE:FF": {
    "address": "AA:BB:CC:DD:EE:FF",
    "uuid": "<device uuid>",
    "local_key": "<local key>",
    "device_id": "<device id>",
    "category": "jtmspro",
    "product_id": "3xxq8we8",
    "device_name": "Mailbox Lock",
    "product_model": "X1",
    "product_name": "DS-Z1",
    "ble_unlock_check": "<base64 DP71 value>"
  }
}
```
