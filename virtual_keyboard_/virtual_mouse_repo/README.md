# Dual-Hand AR Virtual Keyboard & Mouse

An Augmented Reality (AR) driven virtual keyboard and mouse constructed using `OpenCV` and `MediaPipe` in Python. 

## Original Credit
This repository integrates a heavily refactored fork of the [KrishP08 Virtual Mouse](https://github.com/KrishP08/virtual_mouse) base mapping.

## Features
- **Dual-Hand Tracking:** Native support for both hands interacting with the HUD simultaneously (`max_num_hands=2`).
- **High-Performance Inference:** MediaPipe runs strictly under `model_complexity=0` delivering zero-latency framerates even on CPU.
- **Zero-Delay Ping (Pinch-to-type):** Eliminates archaic hover delays. Type instantaneously by pinching your thumb and index fingers together bounded inside key regions. 
- **Integrated AR Keyboard Overlay:** Replaced disjointed multi-window `Tkinter` interfaces with native `OpenCV` `cv2.addWeighted` bounding boxes acting directly on your camera feed.
- **Live Text Rendering Bar:** Text output dynamically updates across an AR translucent text window placed on your screen securely capturing your hand interactions.

## Installation
1. Install Python 3.8+
2. Install the necessary dependencies into your environment:
   \`\`\`bash
   pip install opencv-python mediapipe numpy pynput pyautogui
   \`\`\`
*(Ensure you have `numpy < 2` if you are using older MediaPipe versions)*

## Running the Keyboard
1. Navigate to `Virtual_mouse` directory.
2. Run `python virtual_keyboard.py`
3. A window will launch accessing your webcam.
4. Elevate **both** of your hands. Your pointers (index fingers) map independently. Hover over the large transparent keys and **pinch** your thumb/index fingers to type.
5. Press `Q` to quit.

## Running the Mouse
1. Run `python virtual_mouse.py`
2. Hand Gestures:
   - Index pointing: Move mouse
   - Quick Pinch (Thumb + Index): Left click
   - Pinch and Hold (Thumb + Index): Drag/Select
   - Right Click: Pinch Thumb + Middle finger
   - Scroll: Hold Index + Middle finger up and drag hand up/down.
