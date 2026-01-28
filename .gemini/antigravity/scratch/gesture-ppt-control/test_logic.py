import sys
from unittest.mock import MagicMock

# Mock dependencies before importing main
sys.modules["bleak"] = MagicMock()
sys.modules["pyautogui"] = MagicMock()

from main import GestureController
import time

def test_logic():
    print("Testing Gesture Logic...")
    controller = GestureController()
    
    # Test 1: Idle data (no gesture)
    # EMG, AX, AY, AZ
    assert controller.process_data("100,0.1,0.2,0.9") is None
    print("PASS: Idle data ignored")
    
    # Test 2: Strong Y acceleration (Gesture)
    # AY = 0.9 > 0.8 Threshold
    assert controller.process_data("120,0.1,0.9,0.5") == 'right'
    print("PASS: Gesture detected")
    
    # Test 3: Cooldown check
    # Should ignore immediately subsequent gesture
    assert controller.process_data("120,0.1,0.95,0.5") is None
    print("PASS: Cooldown active")
    
    # Wait for cooldown
    print("Waiting for cooldown...")
    time.sleep(1.1)
    
    # Test 4: Gesture after cooldown
    assert controller.process_data("120,0.1,-0.9,0.5") == 'right'
    print("PASS: Gesture detected after cooldown")

    print("\nAll Tests Passed!")

if __name__ == "__main__":
    test_logic()
