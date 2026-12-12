"""Test with isolated temporary SQLite only. Never touches production."""
import os
import tempfile
import unittest
from unittest.mock import patch
import storage

class StorageTests(unittest.TestCase):
    def test_account_attempt_persistence(self):
        with tempfile.TemporaryDirectory() as d, patch.object(storage,"DB",""), patch("storage.sqlite3.connect", wraps=storage.sqlite3.connect) as conn:
            original=conn._mock_wraps
            conn.side_effect=lambda path,**kw:original(os.path.join(d,"test.db"),**kw)
            storage.init()
            self.assertEqual(storage.signup("example@example.org","Test Student","example-test-password","student"),"ok")
            a=storage.authenticate("example@example.org","example-test-password")
            self.assertEqual(a["role"],"student")
            self.assertIsNone(storage.authenticate("example@example.org","wrong"))
            storage.attempt(a,"test","test",3,5,{})
            self.assertEqual(storage.query("SELECT score,total FROM attempts WHERE email=?",(a["email"],)),[{"score":3,"total":5}])
            self.assertNotEqual(storage.signup("example@example.org","Duplicate","example-test-password","student"),"ok")
if __name__=="__main__":unittest.main()
