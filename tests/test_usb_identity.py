# SPDX-License-Identifier: GPL-2.0-or-later
"""Identity admission and actual Windows descriptor parsing; no USB opened."""
import ctypes
from pathlib import Path
import re
import struct
import sys
from types import SimpleNamespace as Port
import unittest
from unittest.mock import patch, Mock

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
import usb_identity as identity
import usb_link
import usb_windows as windows


def port(name='COM9',vid=identity.VID,pid=identity.PID,serial=identity.SERIAL):
    return Port(device=name,vid=vid,pid=pid,serial_number=serial,manufacturer='Microsoft',product='USB Serial Device')


def encoded_string(value):
    data=value.encode('utf-16-le')
    return bytes((len(data)+2,3))+data


def descriptors(manufacturer=identity.MANUFACTURER,product=identity.PRODUCT,serial=identity.SERIAL):
    device=struct.pack('<BBHBBBBHHHBBBB',18,1,0x0200,0xef,2,1,64,identity.VID,identity.PID,0x0100,1,2,3,1)
    return {(1,0,0):device,(3,0,0):b'\x04\x03\x09\x04',
            (3,1,0x0409):encoded_string(manufacturer),(3,2,0x0409):encoded_string(product),(3,3,0x0409):encoded_string(serial)}


class IdentityTests(unittest.TestCase):
    def test_firmware_and_host_descriptors_agree(self):
        source=(ROOT/'overlays/firmware/usb_identity.rs').read_text(encoding='utf-8')
        for name in ('VID','PID'):
            found=re.search(r'const '+name+r': u16 = (0x[0-9a-f]+);',source)
            self.assertEqual(int(found[1],16),getattr(identity,name))
        for name in ('MANUFACTURER','PRODUCT','SERIAL'):
            self.assertIn(f'const {name}: &str = "{getattr(identity,name)}";',source)

    def test_shared_identity_needs_complete_device_strings(self):
        with patch.object(identity,'device_strings',return_value=(identity.MANUFACTURER,identity.PRODUCT,identity.SERIAL)):
            self.assertEqual(identity.protocol(port()),5)
        for manufacturer,product in [(None,identity.PRODUCT),(identity.MANUFACTURER,None),
                (identity.MANUFACTURER+' extra',identity.PRODUCT),(identity.MANUFACTURER,identity.PRODUCT+' extra'),
                ('other@example.com',identity.PRODUCT),(identity.MANUFACTURER,'KM003C DOOM'),
                (identity.MANUFACTURER,'T3P DOOM V66')]:
            with self.subTest(manufacturer=manufacturer,product=product), patch.object(identity,'device_strings',return_value=(manufacturer,product,identity.SERIAL)):
                self.assertIsNone(identity.protocol(port()))
        with patch.object(identity,'device_strings') as read:
            for p in (port(pid=0x05df),port(vid=0x1209,pid=1),port(serial=None),port(serial=identity.SERIAL+'x')):
                self.assertIsNone(identity.protocol(p))
            read.assert_not_called()

    def test_legacy_is_host_only_and_keeps_protocol_selection(self):
        for serial,version in [('KWSX1DOOM01',1),('KWSX1DOOM04',4),('KWSX1DOOM05',5)]:
            self.assertEqual(identity.protocol(port(vid=0xc0de,pid=0xd00d,serial=serial)),version)
        self.assertTrue(identity.supports(1,3))
        self.assertFalse(identity.supports(4,5))
        self.assertFalse(identity.supports(None,5))
        self.assertIsNone(identity.protocol(port(vid=0x1105,pid=0x000a)))

    def test_auto_and_exact_selection_share_the_identity_gate(self):
        good=port();legacy=port('COM8',0xc0de,0xd00d,'KWSX1DOOM04')
        with patch('serial.tools.list_ports.comports',return_value=[good,legacy]), patch.object(identity,'device_strings',return_value=(identity.MANUFACTURER,identity.PRODUCT,identity.SERIAL)):
            with self.assertRaises(ValueError):usb_link.find_controller_port(0)
            self.assertEqual(usb_link.find_controller_port(0,'com9'),('COM9',5))
            self.assertEqual(usb_link.find_controller_port(0,'COM8'),('COM8',4))
            self.assertEqual(usb_link.find_port(0,5,'com9'),'COM9')
        with patch('serial.tools.list_ports.comports',return_value=[good]), patch.object(identity,'device_strings',return_value=(identity.MANUFACTURER,'KM003C DOOM',identity.SERIAL)), patch('serial.Serial') as open_port:
            with self.assertRaises(TimeoutError):usb_link.find_controller_port(0,'COM9')
            with self.assertRaises(ValueError):usb_link.serve('COM9',bytes(1024),5,None)
            open_port.assert_not_called()

    def test_selection_and_identity_are_rechecked_before_open(self):
        with patch('serial.tools.list_ports.comports',return_value=[port()]), patch.object(identity,'device_strings',side_effect=OSError('descriptor unavailable')), patch('serial.Serial') as open_port:
            with self.assertRaises(OSError):usb_link.serve('COM9',bytes(1024),5,None)
            open_port.assert_not_called()
        with patch('serial.tools.list_ports.comports',return_value=[port('COM9',0xc0de,0xd00d,'KWSX1DOOM04')]), patch('serial.Serial') as open_port:
            with self.assertRaises(ValueError):usb_link.serve('COM9',bytes(1024),5,None)
            open_port.assert_not_called()


class DescriptorTests(unittest.TestCase):
    def test_windows_reads_0409_strings_and_checks_vid_pid_serial(self):
        values=descriptors();read=Mock(side_effect=lambda kind,index,language:values[kind,index,language])
        self.assertEqual(windows.english_strings(read,identity.VID,identity.PID,identity.SERIAL),(identity.MANUFACTURER,identity.PRODUCT,identity.SERIAL))
        self.assertEqual(read.call_args_list[-3].args,(3,1,0x0409))
        self.assertEqual(ctypes.sizeof(windows._GUID),16)
        with self.assertRaises(ValueError):windows.english_strings(read,identity.VID,0x05df,identity.SERIAL)
        with self.assertRaises(ValueError):windows.english_strings(read,identity.VID,identity.PID,'other unit')

    def test_missing_language_strings_and_malformed_descriptors_fail_closed(self):
        for key,bad in [((3,0,0),b'\x04\x03\x11\x04'),((3,0,0),b'\x03\x03\x09'),
                ((3,1,0x0409),b'\x05\x03a\0b'),((3,1,0x0409),b'\xff\x03'),
                ((3,2,0x0409),b'\x02\x01'),((1,0,0),b'\x12\x01')]:
            values=descriptors();values[key]=bad
            with self.subTest(key=key,bad=bad),self.assertRaises(ValueError):
                windows.english_strings(lambda kind,index,language:values[kind,index,language],identity.VID,identity.PID,identity.SERIAL)
        values=descriptors();values[1,0,0]=values[1,0,0][:14]+b'\0'+values[1,0,0][15:]
        with self.assertRaises(ValueError):windows.english_strings(lambda *key:values[key],identity.VID,identity.PID,identity.SERIAL)

    def test_hub_handle_is_closed_when_descriptor_read_fails(self):
        hub=Mock();hub.read.side_effect=OSError('unplugged')
        with patch.object(windows,'_Hub',return_value=hub):
            with self.assertRaises(OSError):windows.device_strings(port())
        hub.close.assert_called_once()

    def test_windows_com_mapping_is_exact_and_ambiguous_mapping_is_rejected(self):
        separator=chr(92)
        base=separator.join(('SYSTEM','CurrentControlSet','Enum','USB'))
        device='VID_16C0&PID_05E1&MI_00'
        class Key:
            def __init__(self,path):self.path=path
            def __enter__(self):return self
            def __exit__(self,*_):pass
        nodes={base:[device],base+separator+device:['unit']}
        params={base+separator+device+separator+'unit'+separator+'Device Parameters':'COM9'}
        def open_key(parent,name):
            path=(parent.path+separator+name) if isinstance(parent,Key) else name
            if path not in nodes and path not in params:raise FileNotFoundError(path)
            return Key(path)
        registry=Port(HKEY_LOCAL_MACHINE=1,OpenKey=open_key,QueryInfoKey=lambda k:(len(nodes[k.path]),0,0),
                      EnumKey=lambda k,i:nodes[k.path][i],QueryValueEx=lambda k,n:(params[k.path],1))
        with patch.dict(sys.modules,winreg=registry):
            self.assertEqual(windows._com_instance(port()),separator.join(('USB',device,'unit')))
            with self.assertRaises(OSError):windows._com_instance(port('COM90'))
            nodes[base+separator+device].append('other')
            params[base+separator+device+separator+'other'+separator+'Device Parameters']='COM9'
            with self.assertRaises(OSError):windows._com_instance(port())


if __name__=='__main__':unittest.main()
