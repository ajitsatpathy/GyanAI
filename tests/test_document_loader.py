import sys
import os
import unittest
import tempfile
import json

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.document_loader import DocumentLoader

class TestDocumentLoader(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.loader = DocumentLoader()

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_load_txt(self):
        file_path = os.path.join(self.temp_dir.name, "test.txt")
        with open(file_path, "w", encoding="utf-8") as f:
            f.write("Chapter 1: The field of battle.")

        docs = self.loader.load_directory(self.temp_dir.name)
        self.assertEqual(len(docs), 1)
        self.assertIn("Chapter 1: The field of battle.", docs[0].page_content)

    def test_load_json(self):
        file_path = os.path.join(self.temp_dir.name, "verse.json")
        sample_verse = [
            {
                "chapter": 2,
                "verse": 47,
                "translation": "Perform your duty without attachment.",
                "explanation": "This is Karma Yoga.",
                "source": "Gita"
            }
        ]
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(sample_verse, f)

        docs = self.loader.load_directory(self.temp_dir.name)
        self.assertEqual(len(docs), 1)
        self.assertIn("Perform your duty without attachment.", docs[0].page_content)
        self.assertEqual(docs[0].metadata["chapter"], 2)
        self.assertEqual(docs[0].metadata["verse"], 47)

if __name__ == "__main__":
    unittest.main()
