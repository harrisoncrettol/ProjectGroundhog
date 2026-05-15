import os
import cv2
import sys
import argparse

def select_objects(frame):
    """Handles the manual annotation of the Groundhog and the Bird."""
    print("\n--- NEW ANNOTATION ---")
    print("1. Draw a box around the Groundhog.")
    print("2. Press ENTER or SPACE to confirm the box (or 'c' to cancel and skip).")
    bbox_groundhog = cv2.selectROI("Video Tracker", frame, fromCenter=False, showCrosshair=True)

    print("\n1. Draw a box around the Baby Bird.")
    print("2. Press ENTER or SPACE to confirm the box (or 'c' to cancel and skip).")
    bbox_bird = cv2.selectROI("Video Tracker", frame, fromCenter=False, showCrosshair=True)

    # Re-initialize the trackers with the new bounding boxes
    tracker_groundhog = cv2.TrackerCSRT_create()
    tracker_bird = cv2.TrackerCSRT_create()

    if bbox_groundhog != (0, 0, 0, 0):
        tracker_groundhog.init(frame, bbox_groundhog)
    if bbox_bird != (0, 0, 0, 0):
        tracker_bird.init(frame, bbox_bird)

    return tracker_groundhog, tracker_bird, bbox_groundhog, bbox_bird

def main(input_file, output_file):
    if not os.path.exists(input_file):
        print(f"Error: Could not find input file '{input_file}'.")
        sys.exit()

    # Ensure the output directory exists before OpenCV tries to write to it
    output_dir = os.path.dirname(output_file)
    if output_dir:
        os.makedirs(output_dir, exist_ok=True)

    cap = cv2.VideoCapture(input_file)

    if not cap.isOpened():
        print(f"Error: Could not open {input_file}.")
        sys.exit()

    # Get video properties for the VideoWriter
    fps = cap.get(cv2.CAP_PROP_FPS)
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    
    # Initialize the VideoWriter
    fourcc = cv2.VideoWriter_fourcc(*'mp4v') 
    out = cv2.VideoWriter(output_file, fourcc, fps, (width, height))

    # Read the very first frame to kick off the initial annotation
    ret, frame = cap.read()
    if not ret:
        print("Error: Could not read the first frame.")
        sys.exit()

    # Trigger the initial selection UI
    tracker_g, tracker_b, bbox_g, bbox_b = select_objects(frame)

    while True:
        ret, frame = cap.read()
        if not ret:
            print(f"End of video reached. Saving to {output_file}...")
            break

        # --- Update Groundhog Tracker ---
        if bbox_g != (0, 0, 0, 0):
            success_g, bbox_g = tracker_g.update(frame)
            if success_g:
                p1 = (int(bbox_g[0]), int(bbox_g[1]))
                p2 = (int(bbox_g[0] + bbox_g[2]), int(bbox_g[1] + bbox_g[3]))
                cv2.rectangle(frame, p1, p2, (0, 255, 0), 2)
                cv2.putText(frame, "Goober", (p1[0], p1[1] - 10), 
                            cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)

        # --- Update Bird Tracker ---
        if bbox_b != (0, 0, 0, 0):
            success_b, bbox_b = tracker_b.update(frame)
            if success_b:
                p1 = (int(bbox_b[0]), int(bbox_b[1]))
                p2 = (int(bbox_b[0] + bbox_b[2]), int(bbox_b[1] + bbox_b[3]))
                cv2.rectangle(frame, p1, p2, (255, 0, 0), 2)
                cv2.putText(frame, "Baby Bird", (p1[0], p2[1] + 20), 
                            cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 0, 0), 2)

        # Write the annotated frame BEFORE drawing the UI instructions
        out.write(frame)

        # Draw UI instructions on the screen
        cv2.putText(frame, "Press 's' to pause and re-draw boxes", (10, 25), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        cv2.putText(frame, "Press 'q' to quit early", (10, 55), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)

        cv2.imshow("Video Tracker", frame)

        key = cv2.waitKey(30) & 0xFF
        
        if key == ord('q'):
            print(f"Tracking stopped early. Saving progress to {output_file}...")
            break
        elif key == ord('s'):
            tracker_g, tracker_b, bbox_g, bbox_b = select_objects(frame)

    cap.release()
    out.release() 
    cv2.destroyAllWindows()

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Track groundhogs and birds in a video.")
    parser.add_argument("-i", "--input", required=True, help="Input video file.")
    parser.add_argument("-o", "--output", default="tracked_output.mp4", help="Output video file.")
    args = parser.parse_args()
    
    main(args.input, args.output)