import cv2
import urllib.request
import os
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision

MODEL_PATH = "hand_landmarker.task"
MODEL_URL = "https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task"

class GestureDetector:
    def __init__(self):
        # Automatically download the task model if it doesn't exist locally
        if not os.path.exists(MODEL_PATH):
            print(f"Downloading {MODEL_PATH}...")
            urllib.request.urlretrieve(MODEL_URL, MODEL_PATH)
            print("Download complete.")
            
        base_options = python.BaseOptions(model_asset_path=MODEL_PATH)
        options = vision.HandLandmarkerOptions(
            base_options=base_options,
            num_hands=1,
            min_hand_detection_confidence=0.7,
            min_hand_presence_confidence=0.5,
            min_tracking_confidence=0.5
        )
        self.detector = vision.HandLandmarker.create_from_options(options)
        
    def process_frame(self, frame):
        """
        Processes a BGR frame, detects hand landmarks using Tasks API, and identifies gestures.
        Returns: (gesture_name, annotated_frame)
        """
        # Convert BGR to RGB and wrap in an mp.Image object
        img_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=img_rgb)
        
        # Detect hands
        detection_result = self.detector.detect(mp_image)
        
        gesture = "None"
        if detection_result.hand_landmarks:
            for hand_landmarks in detection_result.hand_landmarks:
                # Determine Gestures
                tip_ids = [8, 12, 16, 20]
                pip_ids = [6, 10, 14, 18]
                
                fingers_up = []
                for tip, pip in zip(tip_ids, pip_ids):
                    # hand_landmarks is a list of NormalizedLandmark objects
                    fingers_up.append(hand_landmarks[tip].y < hand_landmarks[pip].y)
                        
                # Thumb logic
                thumb_up = hand_landmarks[4].y < hand_landmarks[5].y
                
                if all(fingers_up):
                    gesture = "Open Palm"
                elif not any(fingers_up) and thumb_up:
                    gesture = "Thumbs Up"
                    
                # Manually draw simple landmarks (red dots) for visualization
                for lm in hand_landmarks:
                    x = int(lm.x * frame.shape[1])
                    y = int(lm.y * frame.shape[0])
                    cv2.circle(frame, (x, y), 5, (0, 0, 255), -1)
                
        return gesture, frame

if __name__ == "__main__":
    print("Starting webcam... Press 'q' to quit.")
    cap = cv2.VideoCapture(0)
    
    if not cap.isOpened():
        print("Error: Could not open webcam.")
        exit()
        
    detector = GestureDetector()
    
    while cap.isOpened():
        success, frame = cap.read()
        if not success:
            print("Failed to read frame from webcam.")
            break
            
        gesture, processed_frame = detector.process_frame(frame)
        
        cv2.putText(processed_frame, f'Gesture: {gesture}', (20, 50), 
                    cv2.FONT_HERSHEY_SIMPLEX, 1.5, (0, 255, 0), 3)
                    
        cv2.imshow("Gesture Tracker Test", processed_frame)
        
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
            
    cap.release()
    cv2.destroyAllWindows()
