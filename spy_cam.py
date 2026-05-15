import cv2
import time
import os
from datetime import datetime

# --- CONFIGURATION ---
MIN_AREA = 800            
RECORD_TIMEOUT = 30.0      
OUTPUT_DIR = "OutputVideos" 


if not os.path.exists(OUTPUT_DIR):
    os.makedirs(OUTPUT_DIR)

def main():
    # --- HARDWARE INITIALIZATION ---
    print("[SYSTEM] Booting optical sensors. Optimizing for Edge Computing...")
    cap = None
    for i in range(4):
        test_cap = cv2.VideoCapture(i)
        if test_cap.isOpened():
            # Sweet Spot: 720p HD.
            test_cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
            test_cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
            test_cap.set(cv2.CAP_PROP_FPS, 30)
            
            ret, frame = test_cap.read()
            if ret and frame is not None:
                print(f"[SUCCESS] Live optical feed found at port {i}!")
                cap = test_cap
                break
        test_cap.release()

    if cap is None:
        print("[FATAL ERROR] No cameras detected. Check USB connection.")
        return

    time.sleep(2.0)

    # Verify actual resolution
    frame_width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    frame_height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fps = cap.get(cv2.CAP_PROP_FPS)
    if fps == 0 or fps != fps: 
        fps = 30.0 

    print(f"[DIAGNOSTIC] Capture Resolution: {frame_width}x{frame_height} @ {fps}fps")

    fourcc = cv2.VideoWriter_fourcc(*'MJPG') 
    backSub = cv2.createBackgroundSubtractorMOG2(history=500, varThreshold=50, detectShadows=True)

    cv2.namedWindow("Groundhog Optical Feed", cv2.WINDOW_NORMAL)
    cv2.resizeWindow("Groundhog Optical Feed", 960, 540) 

    # State Machine
    recording = False
    out = None
    last_motion_time = None
    auto_mode = True  

    print(f"[SYSTEM] HUD online. Refer to video screen for controls.")

    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                break

            # --- THE CLEAN CLONE (Saved to disk) ---
            clean_frame = frame.copy()

            # --- 1. THE MATH PROXY ---
            math_frame = cv2.resize(frame, (640, 360))
            
            blurred = cv2.GaussianBlur(math_frame, (21, 21), 0)
            fgMask = backSub.apply(blurred)
            _, thresh = cv2.threshold(fgMask, 200, 255, cv2.THRESH_BINARY)
            thresh = cv2.dilate(thresh, None, iterations=2)
            contours, _ = cv2.findContours(thresh.copy(), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

            motion_detected = False
            largest_contour = None
            max_area = 0

            for c in contours:
                area = cv2.contourArea(c)
                if area > max_area and area > MIN_AREA:
                    max_area = area
                    largest_contour = c

            # --- 2. UPSCALING THE HUD ---
            if largest_contour is not None and auto_mode:
                motion_detected = True
                
                (x, y, w, h) = cv2.boundingRect(largest_contour)
                x, y, w, h = x * 2, y * 2, w * 2, h * 2
                
                cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
                cv2.putText(frame, "TARGET ACQUIRED", (x, y - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)

            # --- 3. RECORDING LOGIC ---
            current_time = time.time()

            if motion_detected and auto_mode:
                last_motion_time = current_time
                if not recording:
                    filename_time = datetime.now().strftime("%Y%m%d_%H%M%S")
                    filename = os.path.join(OUTPUT_DIR, f"target_{filename_time}.avi")
                    out = cv2.VideoWriter(filename, fourcc, fps, (frame_width, frame_height))
                    recording = True
                    print(f"[AUTO] Motion triggered. Saving pristine HD feed to {filename}...")

            if recording:
                out.write(clean_frame)
                
                if auto_mode and last_motion_time and (current_time - last_motion_time) > RECORD_TIMEOUT:
                    print("[AUTO] Target lost. Terminating recording.")
                    recording = False
                    out.release()
                    out = None

            # --- 4. HUD OVERLAY ---
            cv2.rectangle(frame, (10, 10), (300, 150), (0, 0, 0), -1)
            cv2.putText(frame, f"SYS: GROUNDHOG_TRACKER_V5", (20, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
            
            status_color = (0, 0, 255) if recording else (0, 255, 0)
            mode_text = "AUTO" if auto_mode else "MANUAL"
            state_text = "REC (ACTIVE)" if recording else "STANDBY"
            cv2.putText(frame, f"MODE: {mode_text} | {state_text}", (20, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.5, status_color, 2)
            cv2.putText(frame, "CONTROLS:", (20, 90), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1)
            cv2.putText(frame, "[M] Toggle Auto", (20, 110), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (200, 200, 200), 1)
            cv2.putText(frame, "[R] Record | [S] Stop", (20, 125), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (200, 200, 200), 1)
            cv2.putText(frame, "[Q] Quit System", (20, 140), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (200, 200, 200), 1)

            # --- 5. LIVE FEED ---
            cv2.imshow("Groundhog Optical Feed", frame)
            
            key = cv2.waitKey(1) & 0xFF
            if key == ord('q'): 
                break
            elif key == ord('m'): 
                auto_mode = not auto_mode
                print(f"[SYS] Auto-Tracking: {'ON' if auto_mode else 'OFF'}")
            elif key == ord('r') and not recording: 
                filename_time = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = os.path.join(OUTPUT_DIR, f"manual_{filename_time}.avi")
                out = cv2.VideoWriter(filename, fourcc, fps, (frame_width, frame_height))
                recording = True
                auto_mode = False 
                print(f"[MANUAL] Tape rolling to {filename}...")
            elif key == ord('s') and recording: 
                recording = False
                if out is not None:
                    out.release()
                    out = None
                print("[MANUAL] Recording stopped.")

    except KeyboardInterrupt:
        pass
    finally:
        if out is not None:
            out.release()
        if cap is not None:
            cap.release()
        cv2.destroyAllWindows()
        print("[SYSTEM] Offline.")

if __name__ == "__main__":
    main()