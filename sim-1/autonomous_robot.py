import websocket
import json
import time
import random
import math
import base64

WS_URL = "ws://localhost:8080"

goal = {"x": 45, "y": 0, "z": -45}
goal_reached = False
collision_detected = False

# Track robot position locally
robot_pos = {"x": 0, "y": 0, "z": 0}
robot_angle = 0  # in degrees


def distance(p1, p2):
    """Euclidean distance between two points"""
    return math.sqrt((p1["x"] - p2["x"])**2 +
                     (p1["y"] - p2["y"])**2 +
                     (p1["z"] - p2["z"])**2)


def update_position(turn, distance_step):
    """Update local robot position estimate"""
    global robot_angle, robot_pos
    robot_angle += turn
    rad = math.radians(robot_angle)
    robot_pos["x"] += math.sin(rad) * distance_step
    robot_pos["z"] += math.cos(rad) * distance_step


def save_image(image_data, step):
    """Save base64 robot camera image to PNG"""
    try:
        img_bytes = base64.b64decode(image_data.split(",")[1])
        filename = f"robot_view_step{step}.png"
        with open(filename, "wb") as f:
            f.write(img_bytes)
        print(f"📷 Image saved: {filename}")
    except Exception as e:
        print("Error saving image:", e)


def on_message(ws, message):
    global goal_reached, collision_detected
    data = json.loads(message)

    if data.get("type") == "goal_reached":
        print("🎯 Goal reached:", data["position"])
        goal_reached = True
        ws.close()

    elif data.get("type") == "collision":
        print("⚠️ Collision detected at:", data["position"])
        collision_detected = True

    elif data.get("type") == "capture_image_response":
        save_image(data["image"], step=data.get("timestamp", int(time.time())))


def on_open(ws):
    global goal_reached, collision_detected
    print("✅ Connected to simulator")

    ws.send(json.dumps({"command": "set_goal", "position": goal}))
    print("Goal set to:", goal)

    time.sleep(1)

    print("🚀 Starting movement toward goal...")
    step = 0

    while not goal_reached and step < 200:
        step += 1

        # Capture image every 5 steps
        if step % 5 == 0:
            ws.send(json.dumps({"command": "capture_image"}))

        # Stop if close to goal
        if distance(robot_pos, goal) < 2:
            print(f"🎯 Close to goal at step {step}, stopping...")
            ws.send(json.dumps({"command": "stop"}))
            break

        # Handle collision avoidance
        if collision_detected:
            print("🔄 Avoiding obstacle...")
            turn_angle = random.choice([-90, 90])
            ws.send(json.dumps({
                "command": "move_relative",
                "turn": turn_angle,
                "distance": 2
            }))
            update_position(turn_angle, 2)
            time.sleep(1)

            ws.send(json.dumps({
                "command": "move_relative",
                "turn": 0,
                "distance": 4
            }))
            update_position(0, 4)
            time.sleep(2)

            collision_detected = False
            continue

        # Normal forward move
        ws.send(json.dumps({
            "command": "move_relative",
            "turn": 0,
            "distance": 2
        }))
        update_position(0, 2)
        print(f"Step {step}: Move forward → position {robot_pos}")
        time.sleep(0.5)

    ws.close()
    print("✅ Run complete.")


def on_error(ws, error):
    print("❌ Error:", error)


def on_close(ws, close_status_code, close_msg):
    print("🔌 WebSocket connection closed.")


def main():
    ws = websocket.WebSocketApp(
        WS_URL,
        on_message=on_message,
        on_open=on_open,
        on_error=on_error,
        on_close=on_close
    )
    ws.run_forever()


if __name__ == "__main__":
    main()
