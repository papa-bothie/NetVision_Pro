
import sys
from PyQt5.QtWidgets import QApplication

def test_imports():
    print("Testing PyQt5...")
    app = QApplication(sys.argv)
    print("PyQt5 OK.")
    
    print("Testing pyshark import...")
    import pyshark
    print("pyshark imported.")
    
    print("Testing asyncio import...")
    import asyncio
    print("asyncio imported.")

if __name__ == "__main__":
    test_imports()
