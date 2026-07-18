import time
import math
import random
from services.fall_detector import FallDetector

"""
Hardware simulation for testing fall detection.
Simulates accelerometer readings from a wearable band.

In production, use:
- adafruit-circuitpython-mpu6050 for MPU6050 sensor
- gpiozero for GPIO control
- Real GPS module for location
"""

fall_detector = FallDetector(
    impact_threshold=3.5,
    inactivity_threshold=0.5,
    inactivity_frames=10
)

def simulate_accelerometer_data(scenario='normal'):
    """
    Simulate accelerometer data based on scenario.
    
    Scenarios:
    - 'normal': Regular movement
    - 'fall': Sudden high impact + inactivity
    - 'jump': High impact but immediate movement after
    """
    
    if scenario == 'normal':
        # Random movement in range [-1, 1] G
        return (random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(8, 11))
    
    elif scenario == 'fall':
        # High impact (> 3.5G), then stays on ground
        # This sequence should trigger fall detection
        if fall_detector.inactivity_count == 0:
            # First: High impact
            return (random.uniform(-8, 8), random.uniform(-8, 8), random.uniform(-8, 8))
        else:
            # Then: Stay on ground (low acceleration)
            return (random.uniform(-0.3, 0.3), random.uniform(-0.3, 0.3), random.uniform(9.5, 10.5))
    
    elif scenario == 'jump':
        # High impact but person keeps moving
        if fall_detector.inactivity_count < 2:
            return (random.uniform(-5, 5), random.uniform(-5, 5), random.uniform(5, 15))
        else:
            return (random.uniform(-2, 2), random.uniform(-2, 2), random.uniform(8, 12))
    
    return (0, 0, 9.8)


def get_gps_location():
    """
    Simulate GPS location.
    In production, use actual GPS module.
    """
    return {
        'latitude': random.uniform(-90, 90),
        'longitude': random.uniform(-180, 180),
        'accuracy': random.uniform(5, 50)  # meters
    }


def run_fall_detection_test(scenario='fall', duration=30, interval=0.1):
    """
    Run fall detection test for specified duration.
    
    Args:
        scenario: Test scenario ('normal', 'fall', 'jump')
        duration: How long to run test in seconds
        interval: Time between readings in seconds
    """
    print(f"\n🧪 Starting {scenario.upper()} detection test for {duration}s")
    print("=" * 50)
    
    start_time = time.time()
    reading_count = 0
    fall_detected = False
    
    try:
        while time.time() - start_time < duration:
            x, y, z = simulate_accelerometer_data(scenario)
            location = get_gps_location()
            reading_count += 1
            
            # Detect fall
            is_fall = fall_detector.detect_fall(x, y, z)
            
            # Print debug info every 10 readings
            if reading_count % 10 == 0:
                stats = fall_detector.get_movement_stats()
                print(f"\n📊 Reading #{reading_count}")
                print(f"   Accel: ({x:6.2f}, {y:6.2f}, {z:6.2f}) G")
                print(f"   Stats: Mean={stats['mean']}, Max={stats['max']}, Trend={stats['trend']}")
                print(f"   Impact Detected: {fall_detector.impact_detected}")
                print(f"   Inactivity Count: {fall_detector.inactivity_count}")
            
            if is_fall:
                fall_detected = True
                print(f"\n✅ FALL DETECTED in scenario: {scenario}")
                print(f"   Time elapsed: {time.time() - start_time:.1f}s")
                print(f"   Location: {location}")
                break
            
            time.sleep(interval)
    
    except KeyboardInterrupt:
        print("\n⛔ Test interrupted by user")
    
    print("\n" + "=" * 50)
    print(f"Test completed:")
    print(f"   Scenario: {scenario}")
    print(f"   Total readings: {reading_count}")
    print(f"   Fall detected: {'YES ✅' if fall_detected else 'NO ❌'}")
    print(f"   Duration: {time.time() - start_time:.1f}s")
    
    return fall_detected


def send_mock_alert_to_backend(alert_data):
    """
    Send mock alert to backend API.
    
    In production, this would send real sensor data via HTTP.
    """
    import requests
    
    url = "http://localhost:5000/api/fall-detected"
    headers = {"Content-Type": "application/json"}
    
    try:
        response = requests.post(url, json=alert_data, headers=headers)
        print(f"📤 Alert sent to backend: {response.json()}")
        return response.status_code == 200
    except requests.exceptions.ConnectionError:
        print("⚠️  Backend not running on localhost:5000")
        return False


if __name__ == "__main__":
    print("🚀 Emergency Band Fall Detection - Hardware Simulator")
    print("=" * 50)
    
    # Run different test scenarios
    print("\n1️⃣  Testing NORMAL movement (should NOT detect fall)...")
    run_fall_detection_test(scenario='normal', duration=5, interval=0.1)
    
    fall_detector.reset()
    time.sleep(1)
    
    print("\n2️⃣  Testing FALL scenario (SHOULD detect fall)...")
    run_fall_detection_test(scenario='fall', duration=15, interval=0.1)
    
    fall_detector.reset()
    time.sleep(1)
    
    print("\n3️⃣  Testing JUMP scenario (should NOT detect fall)...")
    run_fall_detection_test(scenario='jump', duration=10, interval=0.1)
    
    print("\n" + "=" * 50)
    print("✅ All tests completed!")
