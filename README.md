# sim-1 🚀

This project is a **Robot Simulator** that demonstrates autonomous robot navigation using **Python**, **WebSockets**, and **Three.js**.  
The robot moves toward a goal, avoids obstacles, detects collisions, and can even capture images from its onboard camera.

---

## 📂 Project Structure
- `server.py` → Flask + WebSocket server to connect the simulator and robot controller  
- `index.html` → 3D Robot Simulator built with Three.js  
- `autonomous_robot.py` → Python script that sends commands to the simulator and drives the robot  
- `README.md` → Documentation for the project  

---

## 🛠️ Requirements
- Python 3.8+  
- Install dependencies:
  ```bash
  pip install flask flask-socketio websocket-client
