import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import unittest
from src.config import settings
from src.topic_manager import TopicManager

class TestConfig(unittest.TestCase):
    def test_settings_loaded(self):
        self.assertIsNotNone(settings.app.name)
        self.assertEqual(settings.app.name, "GyanAI")

    def test_topic_manager(self):
        manager = TopicManager()
        # assuming config/topics.json is present
        topics = manager.get_all_topics(only_enabled=False)
        self.assertTrue(len(topics) > 0)
        
        bg_topic = manager.get_topic("bhagavad_gita")
        self.assertIsNotNone(bg_topic)
        self.assertEqual(bg_topic.id, "bhagavad_gita")
        self.assertTrue(bg_topic.enabled)

if __name__ == '__main__':
    unittest.main()
