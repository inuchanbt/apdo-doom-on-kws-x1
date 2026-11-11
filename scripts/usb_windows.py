# SPDX-License-Identifier: GPL-2.0-or-later
"""Read real CDC USB strings through a Windows parent hub, without claiming it.

Only standard descriptor requests are issued; no application, vendor, update,
driver installation, registry write or privilege change is performed.
"""
import ctypes as C
import re
import struct
import uuid


def descriptor(data, kind, minimum=2):
    if len(data) < minimum or data[1] != kind or not minimum <= data[0] <= len(data):
        raise ValueError('Invalid USB descriptor')
    return data[:data[0]]


def string_descriptor(data):
    data = descriptor(data, 3)
    if len(data) % 2:
        raise ValueError('Odd USB string descriptor length')
    return data[2:].decode('utf-16-le', errors='strict')


def english_strings(read, vid, pid, serial):
    device = descriptor(read(1, 0, 0), 1, 18)
    if len(device) != 18 or struct.unpack_from('<HH', device, 8) != (vid, pid):
        raise ValueError('USB device changed while checking its identity')
    languages = descriptor(read(3, 0, 0), 3)
    if len(languages) % 2 or 0x0409 not in struct.unpack('<' + 'H' * ((len(languages)-2)//2), languages[2:]):
        raise ValueError('USB identity is missing English/US descriptors')
    if not all(device[index] for index in (14, 15, 16)):
        raise ValueError('USB identity strings are missing')
    strings = tuple(string_descriptor(read(3, device[index], 0x0409)) for index in (14, 15, 16))
    if strings[2] != serial:
        raise ValueError('COM port and USB descriptor serial do not match')
    return strings


def _com_instance(port):
    import winreg as R
    base = chr(92).join(('SYSTEM', 'CurrentControlSet', 'Enum', 'USB'))
    pattern = re.compile(rf'VID_{port.vid:04X}&PID_{port.pid:04X}(?:&REV_[0-9A-F]{{4}})?(?:&MI_[0-9A-F]{{2}})?', re.I)
    matches = []
    with R.OpenKey(R.HKEY_LOCAL_MACHINE, base) as usb:
        for i in range(R.QueryInfoKey(usb)[0]):
            key = R.EnumKey(usb, i)
            if not pattern.fullmatch(key):
                continue
            with R.OpenKey(usb, key) as device:
                for j in range(R.QueryInfoKey(device)[0]):
                    instance = R.EnumKey(device, j)
                    try:
                        with R.OpenKey(device, instance + chr(92) + 'Device Parameters') as params:
                            name, _ = R.QueryValueEx(params, 'PortName')
                    except FileNotFoundError:
                        continue
                    if name.casefold() == port.device.casefold():
                        matches.append(chr(92).join(('USB', key, instance)))
    if len(matches) != 1:
        raise OSError('Cannot uniquely map the COM port to its USB device')
    return matches[0]


class _GUID(C.Structure):
    _fields_ = [('data1', C.c_uint32), ('data2', C.c_uint16), ('data3', C.c_uint16), ('data4', C.c_ubyte*8)]


class _Hub:
    def __init__(self, port):
        self.handle = None
        cfg = self.cfg = C.WinDLL('cfgmgr32', use_last_error=True)
        kernel = self.kernel = C.WinDLL('kernel32', use_last_error=True)
        u32, ptr = C.c_uint32, C.c_void_p
        cfg.CM_Locate_DevNodeW.argtypes = [C.POINTER(u32), C.c_wchar_p, u32]
        cfg.CM_Get_Parent.argtypes = [C.POINTER(u32), u32, u32]
        cfg.CM_Get_Device_IDW.argtypes = [u32, C.c_wchar_p, u32, u32]
        cfg.CM_Get_DevNode_Registry_PropertyW.argtypes = [u32, u32, C.POINTER(u32), ptr, C.POINTER(u32), u32]
        cfg.CM_Get_Device_Interface_List_SizeW.argtypes = [C.POINTER(u32), C.POINTER(_GUID), C.c_wchar_p, u32]
        cfg.CM_Get_Device_Interface_ListW.argtypes = [C.POINTER(_GUID), C.c_wchar_p, C.c_wchar_p, u32, u32]
        for name in ('CM_Locate_DevNodeW', 'CM_Get_Parent', 'CM_Get_Device_IDW', 'CM_Get_DevNode_Registry_PropertyW',
                     'CM_Get_Device_Interface_List_SizeW', 'CM_Get_Device_Interface_ListW'):
            getattr(cfg, name).restype = u32
        kernel.CreateFileW.argtypes = [C.c_wchar_p, u32, u32, ptr, u32, u32, ptr]
        kernel.CreateFileW.restype = ptr
        kernel.DeviceIoControl.argtypes = [ptr, u32, ptr, u32, ptr, u32, C.POINTER(u32), ptr]
        kernel.DeviceIoControl.restype = C.c_int
        kernel.CloseHandle.argtypes = [ptr]
        kernel.CloseHandle.restype = C.c_int
        node = u32()
        self._ok(cfg.CM_Locate_DevNodeW(C.byref(node), _com_instance(port), 0))
        expected = ('USB' + chr(92) + f'VID_{port.vid:04X}&PID_{port.pid:04X}' + chr(92)).casefold()
        for _ in range(8):
            if self._id(node).casefold().startswith(expected):
                break
            parent = u32()
            self._ok(cfg.CM_Get_Parent(C.byref(parent), node, 0))
            node = parent
        else:
            raise OSError('Cannot locate the physical USB device for the COM port')
        address, kind, size = u32(), u32(), u32(4)
        self._ok(cfg.CM_Get_DevNode_Registry_PropertyW(node, 29, C.byref(kind), C.byref(address), C.byref(size), 0))
        if kind.value != 4 or size.value != 4 or not 1 <= address.value <= 255:
            raise OSError('Invalid USB hub port number')
        self.port = address.value
        parent = u32()
        self._ok(cfg.CM_Get_Parent(C.byref(parent), node, 0))
        hub_id = self._id(parent)
        guid = _GUID.from_buffer_copy(uuid.UUID('f18a0e88-c30c-11d0-8815-00a0c906bed8').bytes_le)
        length = u32()
        self._ok(cfg.CM_Get_Device_Interface_List_SizeW(C.byref(length), C.byref(guid), hub_id, 0))
        if not 2 <= length.value <= 32768:
            raise OSError('Invalid USB hub interface list')
        paths = C.create_unicode_buffer(length.value)
        self._ok(cfg.CM_Get_Device_Interface_ListW(C.byref(guid), hub_id, paths, length, 0))
        found = [p for p in paths[:].split(chr(0)) if p]
        if len(found) != 1:
            raise OSError('Cannot uniquely locate the parent USB hub')
        self.handle = kernel.CreateFileW(found[0], 0xc0000000, 3, None, 3, 0, None)
        if self.handle == C.c_void_p(-1).value or self.handle is None:
            self.handle = None
            raise C.WinError(C.get_last_error())

    @staticmethod
    def _ok(code):
        if code != 0:
            raise OSError(f'Windows USB device lookup failed (CONFIGRET {code:#x})')

    def _id(self, node):
        result = C.create_unicode_buffer(512)
        self._ok(self.cfg.CM_Get_Device_IDW(node, result, len(result), 0))
        return result.value

    def read(self, kind, index, language):
        # USB_DESCRIPTOR_REQUEST: 4-byte connection index + 8-byte setup.
        header = struct.pack('<IBBHHH', self.port, 0x80, 6, kind << 8 | index, language, 255)
        buffer = C.create_string_buffer(header + bytes(255))
        returned = C.c_uint32()
        if not self.kernel.DeviceIoControl(self.handle, 0x220410, buffer, len(buffer), buffer, len(buffer), C.byref(returned), None):
            raise C.WinError(C.get_last_error())
        if not 12 <= returned.value <= len(buffer):
            raise OSError('Invalid USB descriptor response length')
        return buffer.raw[12:returned.value]

    def close(self):
        if self.handle is not None:
            self.kernel.CloseHandle(self.handle)
            self.handle = None


def device_strings(port):
    hub = _Hub(port)
    try:
        return english_strings(hub.read, port.vid, port.pid, port.serial_number)
    finally:
        hub.close()
