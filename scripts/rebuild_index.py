import sys
import os

# Simply reuse the ingest_documents logic
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from ingest_documents import main

if __name__ == "__main__":
    main()
