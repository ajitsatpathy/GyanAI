import sys
import os
import unittest
import tempfile

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.conversation_manager import ConversationManager
from src.config import settings

class TestConversationManager(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_path = os.path.join(self.temp_dir.name, "test_conversations.db")
        # Override db path for testing
        settings.db_path = self.db_path
        self.manager = ConversationManager()

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_user_topic_selection(self):
        user_id = 12345
        self.assertIsNone(self.manager.get_selected_topic(user_id))
        
        self.manager.set_selected_topic(user_id, "bhagavad_gita")
        self.assertEqual(self.manager.get_selected_topic(user_id), "bhagavad_gita")

    def test_conversation_history(self):
        user_id = 12345
        self.manager.add_message(user_id, "user", "What is Karma Yoga?")
        self.manager.add_message(user_id, "assistant", "Karma Yoga is the path of selfless action.")

        history = self.manager.get_history(user_id)
        self.assertEqual(len(history), 2)
        self.assertEqual(history[0]["role"], "user")
        self.assertEqual(history[0]["content"], "What is Karma Yoga?")
        self.assertEqual(history[1]["role"], "assistant")

        self.manager.clear_history(user_id)
        self.assertEqual(len(self.manager.get_history(user_id)), 0)

    def test_user_isolation(self):
        user_1 = 1001
        user_2 = 1002
        
        self.manager.set_selected_topic(user_1, "bhagavad_gita")
        self.manager.set_selected_topic(user_2, "ramayana")
        
        self.assertEqual(self.manager.get_selected_topic(user_1), "bhagavad_gita")
        self.assertEqual(self.manager.get_selected_topic(user_2), "ramayana")

        self.manager.add_message(user_1, "user", "Message from user 1")
        self.assertEqual(len(self.manager.get_history(user_1)), 1)
        self.assertEqual(len(self.manager.get_history(user_2)), 0)

if __name__ == "__main__":
    unittest.main()
