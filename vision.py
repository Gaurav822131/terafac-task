import time
import requests
import math

# Define goal (arena in index.html is 100x100, center is (0,0), so corners are about ±50)
goal = {"x": 40, "z": 40}   # Example: top-right corner
GOAL_THRESHOLD = 2.0        # stop when within 2 units

while True:
    # 1. Request capture
    try:
        r = requests.post("http://127.0.0.1:5000/capture")
        print("[REQUEST] Capture ->", r.text)
    except Exception as e:
        print("[ERROR] Capture request failed:", e)
        time.sleep(2)
        continue

    # 2. Wait a bit for simulator to respond
    time.sleep(2)

    # 3. Fetch the latest capture result (position info)
    try:
        resp = requests.get("http://127.0.0.1:5000/last_capture").json()
        if "error" in resp:
            print("[INFO] No capture yet")
            time.sleep(2)
            continue
    except Exception as e:
        print("[ERROR] Could not get last capture:", e)
        time.sleep(2)
        continue

    position = resp.get("position", {})
    x, z = position.get("x", 0), position.get("z", 0)
    print(f"[INFO] Robot at ({x:.2f}, {z:.2f})")

    # 4. Compute distance to goal
    dx = goal["x"] - x
    dz = goal["z"] - z
    dist = math.sqrt(dx*dx + dz*dz)

    if dist <= GOAL_THRESHOLD:
        print("[SUCCESS] Goal reached!")
        break

    # 5. Compute angle robot should turn toward
    target_angle = math.degrees(math.atan2(dx, dz))  # atan2(x, z) because robot forward = +z
    step_distance = min(5, dist)                     # move in small steps

    print(f"[ACTION] Turn {target_angle:.1f}°, move {step_distance:.1f}")

    # 6. Send move command
    try:
        r = requests.post("http://127.0.0.1:5000/move_rel",
                          json={"turn": target_angle, "distance": step_distance})
        print("[SERVER RESPONSE]", r.text)
    except Exception as e:
        print("[ERROR] Move request failed:", e)

    time.sleep(2)
