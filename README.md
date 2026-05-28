# Jaw movement Camera for Wheelchair command-prototype
This project is a prototype for assistive technology prototype for people with motor disabilities or limited upper-limb mobility. Simple jaw movements captured through a laptop camera can be converted into wheelchair-style commands such as forward movement, turning, and stopping using Mediapipe. The current version is a safe software proof-of-concept and is not directly connected to a real wheelchair. Developing further into a working system
# Commands used
- Mouth Open -> FORWARD
- Jaw Left -> TURN LEFT
- Jaw Right -> TURN RIGHT
- Neutral / No Face -> STOP

# Technologies used
- Python
- OpenCV
- MediaPipe
- Laptop RGB Camera

# To Run

Install dependencies:

```powershell
pip install -r requirements.txt