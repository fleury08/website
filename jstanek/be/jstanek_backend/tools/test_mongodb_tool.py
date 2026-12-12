import unittest
from datetime import datetime

from . import mongodb_tool


class TestMongoDBTool(unittest.TestCase):

    def test_parse(self):
        valid_modbo = mongodb_tool.MongoDbContainer(object_id="654575eeeb4cdcc6ccc65f08")
        valid_dt = datetime(2023, 11, 3, 23, 36, 30, 0, None)
        self.assertEqual(mongodb_tool.mongo_id_parse(valid_modbo),valid_dt)

        invalid_modbo = mongodb_tool.MongoDbContainer(object_id="")
        self.assertRaises(ValueError, mongodb_tool.mongo_id_parse, invalid_modbo)

        short_modbo = mongodb_tool.MongoDbContainer(object_id="654575eeeb4cdcc6ccc65f")
        self.assertRaises(ValueError, mongodb_tool.mongo_id_parse, short_modbo)

        long_modbo = mongodb_tool.MongoDbContainer(object_id="654575eeeb4cdcc6ccc65f080")
        self.assertRaises(ValueError, mongodb_tool.mongo_id_parse, long_modbo)

        none_modbo = mongodb_tool.MongoDbContainer(object_id=None)
        self.assertRaises(ValueError, mongodb_tool.mongo_id_parse, none_modbo)
        self.assertRaises(ValueError, mongodb_tool.mongo_id_parse, None)

    def test_parse_timestamp_extraction(self):
        # first 8 hex chars = 0x5f5e1000 = 1600000000
        obj_id = "5f5e1000" + "0" * 16
        container = mongodb_tool.MongoDbContainer(object_id=obj_id)
        dt = mongodb_tool.mongo_id_parse(container)
        self.assertEqual(dt, datetime.fromtimestamp(0x5f5e1000))

    def test_parse_naive_datetime(self):
        container = mongodb_tool.MongoDbContainer(object_id="654575eeeb4cdcc6ccc65f08")
        dt = mongodb_tool.mongo_id_parse(container)
        self.assertIsNone(dt.tzinfo)  # [AI ASSISTED CODE] timezone-naive

