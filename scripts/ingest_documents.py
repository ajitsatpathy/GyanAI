import argparse
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.document_indexer import DocumentIndexer
from src.topic_manager import TopicManager

def main():
    parser = argparse.ArgumentParser(description="Ingest documents and build vector indexes for GyanAI")
    parser.add_argument("--topic", type=str, help="Specific topic ID to index. If not provided, all enabled topics will be indexed.", default=None)
    args = parser.parse_args()

    indexer = DocumentIndexer()
    
    if args.topic:
        print(f"Indexing topic: {args.topic}")
        success = indexer.index_topic(args.topic)
        if success:
            print("Indexing completed successfully.")
        else:
            print("Indexing failed.")
    else:
        print("Indexing all enabled topics...")
        indexer.index_all_enabled_topics()
        print("Indexing completed.")

if __name__ == "__main__":
    main()
