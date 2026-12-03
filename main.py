import cv2
import threading
import time
import asyncio
import uvicorn
import webbrowser
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.staticfiles import StaticFiles

from vision.gesture_tracker import GestureDetector
from core.stt_engine import listen_and_transcribe
from core.actions import execute_command
from core.llm_engine import ask_llm
import re
import winsound

# Initialize FastAPI Server
app = FastAPI()
app.mount("/static", StaticFiles(directory="ui/web"), name="static")
clients = set()

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    clients.add(websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        clients.remove(websocket)

class AppState:
    def __init__(self):
        self.status = "STATUS: LISTENING FOR 'KAAL'..."
        self.hud_state = "IDLE"
        self.is_processing = False

state = AppState()

# WebSocket Broadcast Helper
def broadcast_state(hud_state, status, text=""):
    state.hud_state = hud_state
    state.status = status
    msg = {"state": hud_state, "status": status, "text": text}
    
    async def _send():
        for c in list(clients):
            try:
                await c.send_json(msg)
            except:
                pass
                
    try:
        # Schedule the broadcast securely in the running asyncio loop of the uvicorn thread
        loop = asyncio.get_running_loop()
        asyncio.run_coroutine_threadsafe(_send(), loop)
    except RuntimeError:
        # If no running loop is found (which happens in this thread), create one manually
        try:
            asyncio.run(_send())
        except Exception:
            pass

def process_interaction(inline_command=None):
    """
    Background worker function for STT -> Actions/LLM pipeline.
    """
    state.is_processing = True
    
    try:
        # Step 1: Record and Transcribe
        if inline_command:
            transcription = inline_command
        else:
            broadcast_state("LISTENING", "Listening for Command...")
            transcription = listen_and_transcribe(phrase_time_limit=10, timeout=10)
        
        if not transcription:
            broadcast_state("IDLE", "No speech detected.")
            time.sleep(2)
        else:
            print(f"\n[User] {transcription}")
            
            # Step 2: System Automation OR LLM Inference
            broadcast_state("THINKING", "Processing Command...")
            action_response = execute_command(transcription)
            
            if action_response:
                response = action_response
                print(f"\n[System] {response}")
            else:
                response = ask_llm(transcription)
                print(f"\n[AI] {response}")
            
            # Step 3: Send Response to Web Avatar for TTS & Lip-Sync
            broadcast_state("SPEAKING", "Speaking...", text=response)
            
            # Simulate speech duration so state doesn't reset instantly
            time.sleep(max(3, len(response) // 15))
            
    except Exception as e:
        print(f"\n[Error] Pipeline failed: {e}")
        broadcast_state("IDLE", "Error occurred!")
        time.sleep(2)
        
    finally:
        broadcast_state("IDLE", "STATUS: LISTENING FOR 'KAAL'...")
        state.is_processing = False

def wake_word_listener():
    wake_words = ["kaal", "kal", "kall", "call", "carl", "karl", "cal", "khan", "काल", "hey kaal", "hello kaal"]
    while True:
        if state.is_processing:
            time.sleep(0.5)
            continue
        try:
            # Continuous streaming listener, stops on silence
            transcription = listen_and_transcribe(phrase_time_limit=15).lower()
            if not transcription:
                continue
                
            print(f"DEBUG TRANSCRIPTION: '{transcription}'")
            
            clean_trans = re.sub(r'[^\w\s]', '', transcription)
            matched_word = next((w for w in wake_words if w in clean_trans), None)
            
            if matched_word:
                winsound.Beep(1000, 150)
                print(">>> WAKE-WORD MATCHED! TRIGGERING KAAL <<<")
                if not state.is_processing:
                    idx = clean_trans.find(matched_word) + len(matched_word)
                    remainder = clean_trans[idx:].strip()
                    
                    inline_command = None
                    if len(remainder.split()) > 0:
                        inline_command = remainder
                        
                    thread = threading.Thread(target=process_interaction, args=(inline_command,))
                    thread.daemon = True
                    thread.start()
        except Exception:
            pass

# Global server instance for clean shutdown
config = uvicorn.Config(app, host="127.0.0.1", port=8080, log_level="error")
server = uvicorn.Server(config)

def run_server():
    # Runs the FastAPI server silently in the background
    server.run()

def main():
    print("Initializing FastAPI Backend and Camera...")
    
    # Start Wake Word Listener thread
    ww_thread = threading.Thread(target=wake_word_listener)
    ww_thread.daemon = True
    ww_thread.start()
    
    # 1. Start FastAPI server thread
    server_thread = threading.Thread(target=run_server)
    server_thread.daemon = True
    server_thread.start()
    
    # Wait a sec for the server to spin up, then launch the Browser UI
    time.sleep(1.5)
    webbrowser.open("http://127.0.0.1:8080/static/index.html")
    
    # 2. Camera setup
    cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
    success, _ = cap.read()
    if not cap.isOpened() or not success:
        cap.release()
        cap = cv2.VideoCapture(1, cv2.CAP_DSHOW)
        if not cap.isOpened() or not cap.read()[0]:
            print("Error: Could not open webcam.")
            return
            
    detector = GestureDetector()
    print("Application ready. Press 'q' on camera to quit. Say 'KAAL' to trigger.")
    
    dropped_frames = 0
    max_drops = 10
    
    while cap.isOpened():
        success, frame = cap.read()
        if not success:
            dropped_frames += 1
            if dropped_frames >= max_drops:
                break
            time.sleep(0.1)
            continue
            
        dropped_frames = 0
        gesture, processed_frame = detector.process_frame(frame)
        
        cv2.putText(processed_frame, f'Gesture: {gesture}', (10, 35), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255, 255, 0), 2)
        cv2.putText(processed_frame, state.status, (10, 80), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 0), 2)
        
        cv2.imshow("KAAL Vision Tracker", processed_frame)
        
        key = cv2.waitKey(1) & 0xFF
        if key == ord('q'):
            break
            
    # Clean shutdown sequence
    print("Shutting down cleanly...")
    cap.release()
    cv2.destroyAllWindows()
    
    # Force uvicorn server to exit and unbind port 8080
    server.should_exit = True
    server_thread.join(timeout=2)

if __name__ == "__main__":
    main()
