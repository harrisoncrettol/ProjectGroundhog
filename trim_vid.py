import os
import argparse
from moviepy import VideoFileClip

def trim_video(input_file, output_file, start_time, end_time):
    """
    Trims a video and saves it to a new file using MoviePy 2.x.
    """
    if not os.path.exists(input_file):
        print(f"Error: Could not find input file '{input_file}'.")
        return

    # Extract the directory path from the output file and create it if it doesn't exist
    output_dir = os.path.dirname(output_file)
    if output_dir: 
        os.makedirs(output_dir, exist_ok=True)
    # ---------------

    print(f"Loading video: {input_file}")
    
    # Load the video file
    with VideoFileClip(input_file) as video:
        
        # Cut the video between the start and end times
        trimmed_video = video.subclipped(start_time, end_time)
        
        print(f"Saving trimmed video to: {output_file}")
        
        # Write the result to a file
        trimmed_video.write_videofile(
            output_file, 
            codec="libx264", 
            audio_codec="aac"
        )
        
    print("Trimming complete!")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Trim a video file.")
    parser.add_argument("-i", "--input", required=True, help="Path to the source video.")
    parser.add_argument("-o", "--output", required=True, help="Path to save the final video.")
    parser.add_argument("-s", "--start", type=float, required=True, help="Start time in seconds.")
    parser.add_argument("-e", "--end", type=float, required=True, help="End time in seconds.")
    
    args = parser.parse_args()
    
    trim_video(args.input, args.output, args.start, args.end)