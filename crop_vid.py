import os
import cv2
import argparse
from moviepy import VideoFileClip, ColorClip, CompositeVideoClip

def create_youtube_short(input_path, output_path):
    if not os.path.exists(input_path):
        print(f"Error: Could not find input file '{input_path}'.")
        return

    # --- THE FIX ---
    # Extract the directory path from the output file and create it if it doesn't exist
    output_dir = os.path.dirname(output_path)
    if output_dir:
        os.makedirs(output_dir, exist_ok=True)
    # ---------------

    print(f"Loading first frame of {input_path}...")
    
    # 1. Grab the first frame using OpenCV
    cap = cv2.VideoCapture(input_path)
    ret, frame = cap.read()
    cap.release()

    if not ret:
        print("Error: Could not read the video file. Check the format or codec.")
        return

    # 2. Open a window for manual cropping
    print("\n--- INSTRUCTIONS ---")
    print("1. Click and drag to draw a box around the area you want to keep.")
    print("2. Press SPACE or ENTER to confirm your selection.")
    print("3. Press 'c' to cancel and exit.")
    print("--------------------\n")
    
    roi = cv2.selectROI("Select Area for Short (Press SPACE to confirm)", frame, showCrosshair=True, fromCenter=False)
    cv2.destroyAllWindows()

    x, y, w, h = roi
    
    if w == 0 or h == 0:
        print("No area selected. Canceling process.")
        return

    print(f"Crop region selected: x={x}, y={y}, width={w}, height={h}")
    print("Processing video... This may take a few minutes depending on the video length.")

    # 3. Process the video with MoviePy
    clip = VideoFileClip(input_path)
    
    cropped_clip = clip.cropped(x1=x, y1=y, x2=x+w, y2=y+h)

    target_w = 1080
    target_h = 1920

    resized_clip = cropped_clip.resized(width=target_w)

    if resized_clip.size[1] > target_h:
        resized_clip = cropped_clip.resized(height=target_h)

    # 5. Create a black background 
    background = ColorClip(size=(target_w, target_h), color=(0, 0, 0)).with_duration(clip.duration)

    # 6. Composite the resized clip onto the center of the black background
    final_video = CompositeVideoClip([background, resized_clip.with_position("center")])
    final_video = final_video.with_audio(clip.audio)

    # 7. Render and export the final video
    print(f"\nExporting final video to {output_path}...")
    final_video.write_videofile(
        output_path, 
        codec="libx264", 
        audio_codec="aac", 
        fps=clip.fps,
        threads=4 
    )
    
    print("\nDone! Your YouTube Short is ready.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Crop and format a video for YouTube Shorts/TikTok.")
    parser.add_argument("-i", "--input", required=True, help="Input video path.")
    parser.add_argument("-o", "--output", required=True, help="Output video path.")
    
    args = parser.parse_args()
    create_youtube_short(args.input, args.output)