"""Metzler DS-Z1 (jtmspro 3xxq8we8) FD50 V4 write and report paths."""

import unittest
from unittest.mock import AsyncMock, MagicMock

from custom_components.tuya_local_ble.tuya_ble.const import TuyaBLECode
from custom_components.tuya_local_ble.tuya_ble.manager import (
    TuyaBLEDeviceCredentials,
)
from custom_components.tuya_local_ble.tuya_ble.tuya_ble import (
    TuyaBLEDataPointType,
    TuyaBLEDevice,
)

# Synthetic ble_unlock_check for check code "12345678", peripheral 0x0001,
# timestamp 0x69800e80 (not a real device value).
BLE_UNLOCK_CHECK = "AAH//zEyMzQ1Njc4AWmADoAAAA=="


async def _device() -> TuyaBLEDevice:
    creds = TuyaBLEDeviceCredentials(
        "uuid000000000000", "abcdefghijklmnop", "device0", "jtmspro", "3xxq8we8",
        None, None, None, BLE_UNLOCK_CHECK,
    )
    manager = MagicMock()
    manager.get_device_credentials = AsyncMock(return_value=creds)
    ble_device = MagicMock()
    ble_device.address = "00:11:22:33:44:55"
    device = TuyaBLEDevice(manager, ble_device)
    assert await device._update_device_info()
    device._send_packet = AsyncMock()
    return device


def _sent(device: TuyaBLEDevice) -> list[str]:
    out = []
    for call in device._send_packet.await_args_list:
        code, payload = call.args[0], call.args[1]
        assert code == TuyaBLECode.FUN_SENDER_DPS_V4
        out.append(payload.hex())
    return out


class DsZ1Tests(unittest.IsolatedAsyncioTestCase):
    async def test_product_is_gated_and_releases_link(self):
        device = await _device()
        self.assertTrue(device.is_advertisement_gated)
        self.assertTrue(device.releases_idle_link)

    async def test_unlock_is_dp71_write_from_ble_unlock_check(self):
        device = await _device()
        device.datapoints.get_or_create(6, TuyaBLEDataPointType.DT_BOOL, True)
        await device._send_datapoints_v3([6])
        self.assertEqual(
            _sent(device),
            [
                "00" "00000001" "47" "00" "0013"
                "ffff" "0001" "3132333435363738" "01" "69800e80" "00" "01"
            ],
        )

    async def test_typed_v4_writes_and_dps_sn(self):
        device = await _device()
        dps = device.datapoints
        dps.get_or_create(33, TuyaBLEDataPointType.DT_BOOL, True)
        dps.get_or_create(36, TuyaBLEDataPointType.DT_VALUE, 3)
        dps.get_or_create(31, TuyaBLEDataPointType.DT_ENUM, 1)
        dps.get_or_create(46, TuyaBLEDataPointType.DT_BOOL, True)
        for dp_id in (33, 36, 31, 46):
            await device._send_datapoints_v3([dp_id])
        self.assertEqual(
            _sent(device),
            [
                "00" "00000001" "21" "01" "0001" "01",
                "00" "00000002" "24" "02" "0004" "00000003",
                "00" "00000003" "1f" "04" "0001" "01",
                "00" "00000004" "2e" "01" "0001" "01",
            ],
        )
        await device._execute_disconnect()
        self.assertEqual(device._v4_dps_sn, 0)

    async def test_unsupported_write_is_skipped(self):
        device = await _device()
        device.datapoints.get_or_create(10, TuyaBLEDataPointType.DT_BOOL, True)
        await device._send_datapoints_v3([10])
        device._send_packet.assert_not_awaited()

    async def test_v4_report_mirrors_dp47_and_battery(self):
        device = await _device()
        report = bytes.fromhex(
            "00000000" "05" "0000"
            "2f" "01" "0001" "01"
            "08" "02" "0004" "00000055"
        )
        device._parse_datapoints_v4(report)
        self.assertIs(device.datapoints[47].value, True)
        self.assertEqual(device.datapoints[118].value, 1)
        self.assertEqual(device.datapoints[8].value, 85)


if __name__ == "__main__":
    unittest.main()
