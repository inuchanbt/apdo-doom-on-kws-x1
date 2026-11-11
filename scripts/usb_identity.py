# SPDX-License-Identifier: GPL-2.0-or-later
"""Shared CDC identity, with a host-only path for already installed firmware."""
import os

VID = 0x16c0
PID = 0x05e1
MANUFACTURER = 'usb.pd.epr.240w@gmail.com'
PRODUCT = 'KWS-X1 DOOM'
SERIAL = 'KWSX1DOOM05'
LEGACY_ID = (0xc0de, 0xd00d)
LEGACY_VERSIONS = {'KWSX1DOOM01': 1, 'KWSX1DOOM04': 4, 'KWSX1DOOM05': 5}


def device_strings(port):
    if os.name == 'nt':
        # pySerial's Windows manufacturer is the driver's registry Mfg value,
        # not necessarily USB iManufacturer. Read real descriptors via the hub.
        from usb_windows import device_strings as read
        return read(port)
    return port.manufacturer, port.product, port.serial_number


def protocol(port):
    pair = (port.vid, port.pid)
    if pair == LEGACY_ID:
        return LEGACY_VERSIONS.get(port.serial_number)
    if pair != (VID, PID) or port.serial_number != SERIAL:
        return None
    if device_strings(port) != (MANUFACTURER, PRODUCT, SERIAL):
        return None
    return 5


def supports(actual, requested):
    return actual is not None and (actual == requested or actual == 1 and requested in (1, 2, 3))
