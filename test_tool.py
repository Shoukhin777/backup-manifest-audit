# Created and owned by Shoukhin.
import hashlib
import json
import pathlib
import tempfile
import unittest
from tool import inventory,compare,validate,valid_path

class Tests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root=pathlib.Path(self.tmp.name)
    def sample(self):
        (self.root/"sub").mkdir()
        (self.root/"empty").mkdir()
        (self.root/"sub"/"sample.bin").write_bytes(b"example")
        return inventory(self.root)
    def test_hash(self):
        r=self.sample()
        self.assertEqual(r["entries"]["sub/sample.bin"],{"kind":"file","size":7,"sha256":hashlib.sha256(b"example").hexdigest()})
        self.assertEqual(r["entries"]["empty"],{"kind":"directory"})
    def test_match(self):
        a=self.sample()
        self.assertTrue(compare(a,inventory(self.root))["match"])
    def test_changes(self):
        a=self.sample()
        (self.root/"sub"/"sample.bin").write_bytes(b"different")
        (self.root/"empty").rmdir()
        (self.root/"extra").touch()
        r=compare(a,inventory(self.root))
        self.assertEqual(r["counts"],{"missing":1,"extra":1,"changed":1})
        self.assertNotIn("sample.bin",json.dumps(r))
    def test_paths(self):
        a=self.sample()
        (self.root/"sub"/"sample.bin").unlink()
        self.assertEqual(compare(a,inventory(self.root),True)["paths"]["missing"],["sub/sample.bin"])
    def test_symlink(self):
        try:
            (self.root/"alias").symlink_to(self.root,target_is_directory=True)
        except (OSError,NotImplementedError):
            self.skipTest("symlink creation not available")
        with self.assertRaises(ValueError): inventory(self.root)
    def test_path_validation(self):
        for s in ("", ".", "..", "../other", "/absolute", "a/../b", "a//b", "a\\b","C:example","a\x00b"):
            self.assertFalse(valid_path(s),s)
    def test_invalid_manifest(self):
        for entry in ({"version":True,"entries":{}},{"version":1,"entries":{"../x":{"kind":"directory"}}},{"version":1,"entries":{"a/b":{"kind":"directory"}}},{"version":1,"entries":{"a":{"kind":"file","size":True,"sha256":"a"*64}}}):
            with self.assertRaises(ValueError): validate(entry)
    def test_empty(self):
        self.assertEqual(inventory(self.root),{"version":1,"entries":{}})
    def test_type_change(self):
        (self.root/"item").mkdir()
        a=inventory(self.root)
        (self.root/"item").rmdir()
        (self.root/"item").touch()
        self.assertEqual(compare(a,inventory(self.root))["counts"]["changed"],1)
