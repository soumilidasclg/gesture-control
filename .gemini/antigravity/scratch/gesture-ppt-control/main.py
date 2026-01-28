import asyncio
import sys
import os
from bleak import BleakClient, BleakScanner
import pyautogui
import time
from gesture_model import GestureModel

# Configuration
SERVICE_UUID = "4fafc201-1fb5-459e-8fcc-c5c9c331914b"
CHARACTERISTIC_UUID = "beb5483e-36e1-4688-b7f5-ea07361b26a8"
SIMULATION_FILE = "test_data.csv"

# Global state
gesture_model = GestureModel()
last_action_time = 0
ACTION_COOLDOWN = 1.5
data_buffer = [] 
BUFFER_SIZE = 50 

def process_and_act(packet_data):
    """
    packet_data: [emg, ax, ay, az]
    """
    global last_action_time, data_buffer
    
    # Add to buffer
    data_buffer.append(packet_data)
    if len(data_buffer) > BUFFER_SIZE:
        data_buffer.pop(0) 
        
    if len(data_buffer) == BUFFER_SIZE:
        current_time = time.time()
        if (current_time - last_action_time) > ACTION_COOLDOWN:
            
            # Predict using full buffer (N x 4)
            label, conf = gesture_model.predict(data_buffer)
            
            if conf > 0.60: 
                print(f"🤖 AI Detected: {label} ({conf:.2f})")
                
                if label == "WaveIn":
                    print("--> LEFT (Previous Slide)")
                    pyautogui.press('left')
                    last_action_time = current_time
                    data_buffer = [] 
                    
                elif label == "WaveOut":
                    print("--> RIGHT (Next Slide)")
                    pyautogui.press('right')
                    last_action_time = current_time
                    data_buffer = []

                elif label == "Fist":
                    print("--> SPACE (Play/Pause)")
                    pyautogui.press('space')
                    last_action_time = current_time
                    data_buffer = []

def handle_notification(sender, data):
    try:
        text = data.decode('utf-8')
        parts = text.strip().split(',')
        if len(parts) >= 4:
            # Extract EMG, AX, AY, AZ
            emg = float(parts[0])
            ax = float(parts[1])
            ay = float(parts[2])
            az = float(parts[3])
            
            process_and_act([emg, ax, ay, az])
    except Exception as e:
        print(f"Error: {e}")

async def run_simulation():
    print(f"\n⚠️ STARTING SIMULATION MODE ⚠️")
    print(f"Replaying data from: {SIMULATION_FILE}")
    print("Press Ctrl+C to stop.")
    print("-----------------------------------")
    
    if not os.path.exists(SIMULATION_FILE):
        print(f"❌ Error: {SIMULATION_FILE} not found!")
        return

    try:
        with open(SIMULATION_FILE, 'r') as f:
            lines = f.readlines()[1:] # Skip header
            
            while True:
                for line in lines:
                    parts = line.strip().split(',')
                    if len(parts) >= 5:
                        # Col 0 is timestamp. 
                        # Col 1=EMG, 2=AX, 3=AY, 4=AZ
                        emg = float(parts[1])
                        ax = float(parts[2])
                        ay = float(parts[3])
                        az = float(parts[4])
                        
                        process_and_act([emg, ax, ay, az])
                        
                        await asyncio.sleep(0.02) 
                        
                print("\n[Looping Simulation Data...]\n")
                
    except asyncio.CancelledError:
        print("Simulation Stopped.")

async def main():
    print("Welcome to AI Gesture Control")
    print("----------------------------")
    
    # Check for Simulation Flag or Argument
    if "--sim" in sys.argv:
        await run_simulation()
        return

    print("Scanning for MyoBand...")
    device = await BleakScanner.find_device_by_filter(
        lambda d, ad: SERVICE_UUID in ad.service_uuids
    )

    if not device:
        print(f"MyoBand not found via UUID. Scanning all...")
        devices = await BleakScanner.discover()
        for d in devices:
            if "Myo" in str(d.name):
                device = d
                break
        
    if not device:
        print("❌ MyoBand not found.")
        print("--> Switching to SIMULATION MODE automatically...")
        await asyncio.sleep(2)
        await run_simulation()
        return

    print(f"✅ Found device: {device.name}")
    print("Connecting...")

    async with BleakClient(device) as client:
        print(f"Connected: {client.is_connected}")
        await client.start_notify(CHARACTERISTIC_UUID, handle_notification)
        
        print("\n🚀 AI MODEL ACTIVE (LIVE)! 🚀")
        print("Press Ctrl+C to stop.\n")
        
        try:
            while True: await asyncio.sleep(1)
        except asyncio.CancelledError: pass
        finally: await client.stop_notify(CHARACTERISTIC_UUID)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nUser disconnected.")
    except Exception as e:
        print(f"An error occurred: {e}")
