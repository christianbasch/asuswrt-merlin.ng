import unittest

from preflight import check_device


class DeviceCheck(unittest.TestCase):
    report = """RT-AC87U
dev:    size   erasesize  name
mtd0: 00100000 00020000 "boot"
mtd1: 03e00000 00020000 "linux"
mtd2: 03c00000 00020000 "rootfs"
"""

    def test_linux_size_is_hex_and_includes_rootfs(self):
        size = 62 * 1024 * 1024
        self.assertEqual(check_device(self.report, size), size)
        with self.assertRaisesRegex(SystemExit, "exceeds"):
            check_device(self.report, size + 1)

    def test_rejects_unconfirmed_layouts(self):
        for report in (
            self.report.replace("RT-AC87U", "RT-AC68U"),
            self.report.replace("linux", "other"),
            self.report.replace("rootfs", "linux"),
            self.report.replace("03e00000", "invalid"),
            self.report + 'mtd3: 03e00000 00020000 "linux2"\n',
            self.report + 'mtd3: 03c00000 00020000 "rootfs2"\n',
        ):
            with self.subTest(report=report), self.assertRaises(SystemExit):
                check_device(report, 1)
