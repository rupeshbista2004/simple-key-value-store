import os
import sys
import tempfile
import unittest

sys.path.insert(
    0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "src"))
)

from database import Database


class TestDatabase(unittest.TestCase):

    def setUp(self):
        self.temp_file = tempfile.NamedTemporaryFile(delete=False)
        self.temp_file.close()
        self.db = Database(self.temp_file.name)

    def tearDown(self):
        if os.path.exists(self.temp_file.name):
            os.remove(self.temp_file.name)

    def test_set_and_get(self):
        self.db.set("name", "Rupesh")
        self.assertEqual(self.db.get("name"), "Rupesh")

    def test_delete(self):
        self.db.set("name", "Rupesh")
        self.assertTrue(self.db.delete("name"))
        self.assertIsNone(self.db.get("name"))

    def test_exists(self):
        self.db.set("city", "Dallas")
        self.assertTrue(self.db.exists("city"))
        self.assertFalse(self.db.exists("country"))

    def test_multiple_operations(self):
        self.db.mset([("a", "1"), ("b", "2")])
        self.assertEqual(self.db.mget(["a", "b"]), ["1", "2"])

    def test_expiration(self):
        self.db.set("temporary", "hello")
        self.db.expire("temporary", 0)
        self.assertIsNone(self.db.get("temporary"))

    def test_range(self):
        self.db.mset([("apple", "1"), ("banana", "2"), ("carrot", "3")])
        self.assertEqual(self.db.range("a", "c"), [("apple", "1"), ("banana", "2")])

    def test_flushdb(self):
        self.db.set("name", "Rupesh")
        self.db.flushdb()
        self.assertIsNone(self.db.get("name"))

    def test_commit(self):
        self.db.begin()
        self.db.set("fruit", "Apple")
        self.assertEqual(self.db.get("fruit"), "Apple")
        self.db.commit()
        self.assertEqual(self.db.get("fruit"), "Apple")

    def test_abort(self):
        self.db.begin()
        self.db.set("color", "Blue")
        self.db.abort()
        self.assertIsNone(self.db.get("color"))

    def test_hash_operations(self):
        self.db.hset("student", "name", "Rupesh")
        self.assertEqual(self.db.hget("student", "name"), "Rupesh")
        self.assertEqual(self.db.hgetall("student"), [["name", "Rupesh"]])

    def test_list_operations(self):
        self.db.lpush("fruits", ["Apple", "Banana"])
        self.db.rpush("fruits", ["Mango"])
        self.assertEqual(self.db.lrange("fruits", 0, -1), ["Banana", "Apple", "Mango"])

    def test_counters(self):
        self.assertEqual(self.db.incr("visits"), 1)
        self.assertEqual(self.db.incr("visits"), 2)
        self.assertEqual(self.db.decr("visits"), 1)

    def test_persistence(self):
        self.db.set("name", "Rupesh")
        self.db.hset("student", "city", "Dallas")
        self.db.rpush("fruits", ["Apple", "Mango"])

        recovered_db = Database(self.temp_file.name)

        self.assertEqual(recovered_db.get("name"), "Rupesh")
        self.assertEqual(recovered_db.hget("student", "city"), "Dallas")
        self.assertEqual(recovered_db.lrange("fruits", 0, -1), ["Apple", "Mango"])


if __name__ == "__main__":
    unittest.main()
