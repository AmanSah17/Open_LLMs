import cv2
import mediapipe as mp
import numpy as np
import time
from pynput.keyboard import Key, Controller as KeyboardController
import math

class AdvancedGestureKeyboard:
    def __init__(self):
        # Initialize MediaPipe with better settings for speed and dual-hands
        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=2,  # Support for two hands
            model_complexity=0,  # 0 indicates Lite model for faster inference
            min_detection_confidence=0.7,
            min_tracking_confidence=0.5
        )
        self.mp_draw = mp.solutions.drawing_utils
        
        # Initialize keyboard controller
        self.keyboard = KeyboardController()
        
        # Camera setup
        self.cap = cv2.VideoCapture(0)
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
        self.cap.set(cv2.CAP_PROP_FPS, 30)
        
        # Enhanced keyboard layouts
        self.current_layout = "qwerty"
        self.keyboard_layouts = {
            "qwerty": [
                ['1', '2', '3', '4', '5', '6', '7', '8', '9', '0'],
                ['Q', 'W', 'E', 'R', 'T', 'Y', 'U', 'I', 'O', 'P'],
                ['A', 'S', 'D', 'F', 'G', 'H', 'J', 'K', 'L'],
                ['Z', 'X', 'C', 'V', 'B', 'N', 'M'],
                ['SPACE', 'BACKSPACE', 'ENTER', 'CLEAR', 'QWERTY']
            ],
            "symbols": [
                ['!', '@', '#', '$', '%', '^', '&', '*', '(', ')'],
                ['-', '=', '[', ']', '\\', ';', "'", ',', '.', '/'],
                ['<', '>', '?', ':', '"', '{', '}', '|'],
                ['SPACE', 'BACKSPACE', 'ENTER', 'CLEAR', 'QWERTY']
            ]
        }
        
        # Performance tracking and Text display
        self.typing_stats = {'keys_typed': 0}
        self.typed_text = ""
        
        # Cooldown management for pinch-to-type (prevents mass spamming)
        self.key_cooldowns = {}
        self.pinch_cooldown = 0.5  # Seconds required between subsequent pinches of the SAME key
        
        self.kb_y_ratio = 0.4  # Keyboard starts spanning the bottom 60% of the screen
        
    def calculate_distance(self, point1, point2):
        return math.sqrt((point1.x - point2.x)**2 + (point1.y - point2.y)**2)
    
    def detect_advanced_gesture(self, landmarks):
        if not landmarks:
            return "none"
        
        thumb_tip = landmarks[4]
        thumb_pip = landmarks[3]
        index_tip = landmarks[8]
        index_pip = landmarks[6]
        middle_tip = landmarks[12]
        middle_pip = landmarks[10]
        ring_tip = landmarks[16]
        ring_pip = landmarks[14]
        pinky_tip = landmarks[20]
        pinky_pip = landmarks[18]
        
        fingers = []
        if thumb_tip.x > landmarks[3].x:
            fingers.append(thumb_tip.x > thumb_pip.x)
        else:
            fingers.append(thumb_tip.x < thumb_pip.x)
        fingers.append(index_tip.y < index_pip.y)
        fingers.append(middle_tip.y < middle_pip.y)
        fingers.append(ring_tip.y < ring_pip.y)
        fingers.append(pinky_tip.y < pinky_pip.y)
        
        thumb_index_dist = self.calculate_distance(thumb_tip, index_tip)
        total_fingers = sum(fingers)
        
        if thumb_index_dist < 0.05:  # Slightly more forgiving pinch window
            gesture = "select"
        elif total_fingers == 1 and fingers[1]:
            gesture = "point"
        else:
            gesture = "none"
            
        return gesture

    def get_precise_pointing_position(self, landmarks, frame_shape):
        if not landmarks:
            return None
        index_tip = landmarks[8] # Always point with the index tip
        h, w = frame_shape[:2]
        pixel_x = int(index_tip.x * w)
        pixel_y = int(index_tip.y * h)
        return (pixel_x, pixel_y)

    def calculate_key_boxes(self, frame_shape):
        h, w = frame_shape[:2]
        kb_start_y = int(h * self.kb_y_ratio)
        kb_height = h - kb_start_y
        
        layout = self.keyboard_layouts[self.current_layout]
        total_rows = len(layout)
        row_height = kb_height // total_rows
        
        boxes = []
        for row_idx, row in enumerate(layout):
            y = kb_start_y + row_idx * row_height
            num_keys = len(row)
            col_width = w // num_keys
            for col_idx, key in enumerate(row):
                x = col_idx * col_width
                boxes.append({
                    'key': key,
                    'x': x,
                    'y': y,
                    'w': col_width,
                    'h': row_height
                })
        return boxes

    def map_to_keyboard(self, point, frame_shape):
        if not point:
            return None
        px, py = point
        boxes = self.calculate_key_boxes(frame_shape)
        for box in boxes:
            if box['x'] <= px <= box['x'] + box['w'] and box['y'] <= py <= box['y'] + box['h']:
                return box['key']
        return None

    def draw_keyboard_overlay(self, frame, hovered_keys, pressed_keys):
        """Draw keys and highlight them based on multi-hand interactions"""
        h, w = frame.shape[:2]
        boxes = self.calculate_key_boxes(frame.shape)
        
        # Transparent overlay
        overlay = frame.copy()
        
        for box in boxes:
            key = box['key']
            x, y, bw, bh = box['x'], box['y'], box['w'], box['h']
            
            # Base color
            bg_color = (60, 60, 60)
            if key == 'SPACE': bg_color = (80, 50, 50)
            elif key in ['BACKSPACE', 'ENTER', 'CLEAR', 'QWERTY']: bg_color = (50, 80, 50)
            
            # State colors (Pressed > Hovered)
            if key in pressed_keys:
                bg_color = (0, 255, 0) # Green for active pinch (pressed)
            elif key in hovered_keys:
                bg_color = (255, 150, 150) # Light highlight for point
                
            # Draw rounded/filled rectangle
            margin = 5
            pt1 = (x + margin, y + margin)
            pt2 = (x + bw - margin, y + bh - margin)
            cv2.rectangle(overlay, pt1, pt2, bg_color, -1)
            cv2.rectangle(overlay, pt1, pt2, (200, 200, 200), 2)
            
            # Text properties
            text = key if key != 'QWERTY' else ('SYMBOLS' if self.current_layout == 'qwerty' else 'QWERTY')
            fontFace = cv2.FONT_HERSHEY_SIMPLEX
            fontScale = 1.0 if len(text) > 1 else 1.5
            thickness = 2 if len(text) > 1 else 3
            
            (text_w, text_h), _ = cv2.getTextSize(text, fontFace, fontScale, thickness)
            text_x = x + (bw - text_w) // 2
            text_y = y + (bh + text_h) // 2
            
            cv2.putText(overlay, text, (text_x, text_y), fontFace, fontScale, (255, 255, 255), thickness)
            
        # Blend overlay (alpha blending)
        alpha = 0.65
        cv2.addWeighted(overlay, alpha, frame, 1 - alpha, 0, frame)
        
    def draw_text_input_bar(self, frame):
        """Draw the real-time typed string on the camera feed"""
        h, w = frame.shape[:2]
        bar_y_start = int(h * 0.25)
        bar_height = int(h * 0.1)
        
        overlay = frame.copy()
        # White transluscent bar
        cv2.rectangle(overlay, (20, bar_y_start), (w-20, bar_y_start + bar_height), (230, 230, 230), -1)
        # Blend
        cv2.addWeighted(overlay, 0.7, frame, 0.3, 0, frame)
        
        cv2.rectangle(frame, (20, bar_y_start), (w-20, bar_y_start + bar_height), (100, 100, 100), 2)
        
        # Print text inside the bar
        display_text = self.typed_text
        if len(display_text) > 40: # simple clamping for display
            display_text = "..." + display_text[-37:]
            
        # Blinking cursor effect
        if int(time.time() * 2) % 2 == 0:
            display_text += "|"
            
        cv2.putText(frame, display_text, (40, bar_y_start + int(bar_height * 0.65)), 
                    cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 0, 0), 3)

    def type_key(self, key):
        try:
            if key == 'SPACE':
                self.keyboard.press(Key.space)
                self.keyboard.release(Key.space)
                self.typed_text += " "
            elif key == 'BACKSPACE':
                self.keyboard.press(Key.backspace)
                self.keyboard.release(Key.backspace)
                self.typed_text = self.typed_text[:-1]
            elif key == 'ENTER':
                self.keyboard.press(Key.enter)
                self.keyboard.release(Key.enter)
                self.typed_text += " [ENTER] "
            elif key == 'CLEAR':
                self.typed_text = ""
            elif key == 'QWERTY':
                self.current_layout = 'symbols' if self.current_layout == 'qwerty' else 'qwerty'
                return
            else:
                letter = key.title() if len(key)==1 else key
                self.keyboard.type(key.lower() if len(key)==1 else key)
                self.typed_text += key if len(key)==1 else ("["+key+"]")
            
            self.typing_stats['keys_typed'] += 1
            print(f"Typed: {key}")
            
        except Exception as e:
            print(f"Error typing key {key}: {e}")

    def run(self):
        print("Starting Multi-Hand AR Keyboard with Fast Inference...")
        
        # Generate some distinct colors for multiple hands (e.g., Red and Blue pointers)
        hand_colors = [(0, 0, 255), (255, 0, 0)] 
        
        while self.cap.isOpened():
            ret, frame = self.cap.read()
            if not ret:
                break
            
            frame = cv2.flip(frame, 1)
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = self.hands.process(rgb_frame)
            
            hovered_keys = set()
            pressed_keys = set()
            current_time = time.time()
            
            if results.multi_hand_landmarks:
                for idx, hand_landmarks in enumerate(results.multi_hand_landmarks):
                    # Color coding for multi-hands (Red for first detected, Blue for second)
                    color = hand_colors[min(idx, len(hand_colors)-1)]
                    
                    self.mp_draw.draw_landmarks(frame, hand_landmarks, self.mp_hands.HAND_CONNECTIONS)
                    gesture = self.detect_advanced_gesture(hand_landmarks.landmark)
                    pointing_pos = self.get_precise_pointing_position(hand_landmarks.landmark, frame.shape)
                    
                    if pointing_pos:
                        key = self.map_to_keyboard(pointing_pos, frame.shape)
                        if key:
                            # If pinching over a key => SELECT / TYPE IT!
                            if gesture == "select":
                                pressed_keys.add(key)
                                
                                # Enforce cool-down so keeping pinch held down doesn't spam 100 characters per second
                                last_typed = self.key_cooldowns.get(key, 0)
                                if current_time - last_typed > self.pinch_cooldown:
                                    self.type_key(key)
                                    self.key_cooldowns[key] = current_time
                                    
                            # If merely pointing over a key => HOVER IT!
                            elif gesture == "point" or gesture == "open":
                                hovered_keys.add(key)
                                
                        # Draw pointer indicator
                        cv2.circle(frame, pointing_pos, 8, color, -1)
                        if gesture == "select":
                            cv2.circle(frame, pointing_pos, 18, (0, 255, 0), 4) # Strong Green ring on Pinch
                        else:
                            cv2.circle(frame, pointing_pos, 15, color, 2)
                            
            
            # Draw HUD
            self.draw_keyboard_overlay(frame, hovered_keys, pressed_keys)
            self.draw_text_input_bar(frame)
            
            # Info text at top
            cv2.putText(frame, f"Keys typed: {self.typing_stats['keys_typed']}", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
            cv2.putText(frame, "Pinch index and thumb to TYPE", (10, 70), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 255), 2)
            cv2.putText(frame, "Press 'q' locally to quit", (10, 110), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
            
            cv2.imshow('Dual-Hand AR Virtual Keyboard', frame)
            
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
                
        self.cap.release()
        cv2.destroyAllWindows()

if __name__ == "__main__":
    keyboard = AdvancedGestureKeyboard()
    keyboard.run()
