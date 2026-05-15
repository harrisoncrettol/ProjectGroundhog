# Groundhog Spy Cam

![Goober Tracking Demo](Videos/goober_demo.gif)

A collection of Python scripts I put together to automatically record, edit, and track Goober, a groundhog living under my porch. 

Instead of scrubbing through hours of blank video, I built this toolkit to only record when Goober is moving, trim down the clips, format them for my phone, and draw a tracking box around the little guy.

## The Tech Stack

* **Hardware:** Built for an old laptop running Xubuntu and a standard USB webcam.
* **Core Tech:** Python, OpenCV (MOG2 Background Subtraction).

## The Groundhog Workflow

This project is broken down into a four-step pipeline:

### Step 1: Catching Goober on Video (`spy_cam.py`)
This is the live motion-detection camera. I hook up a webcam, point it at the porch, and run this script. It constantly watches the feed but only hits "record" when it detects movement, saving the clips into an `OutputVideos/` folder.
* **To run:** `python spy_cam.py`
* *(Press 'm' to toggle automatic recording, or 'q' to quit).*

### Step 2: Cutting the Dead Air (`trim_vid.py`)
Sometimes the motion tracker catches a few seconds of nothing before or after Goober appears. This is a quick command-line tool to chop the video down to just the good parts.
* **To run:** `python trim_vid.py -i Videos/test1.mp4 -o Videos/tmp/trimmed.mp4 -s 2 -e 10`
* *(This example keeps the footage from the 2-second mark to the 10-second mark).*

### Step 3: Tracking the Action (`post_process_tracking.py`)
The final touch. This script opens the trimmed video and pauses on the first frame. I draw a box around Goober, press Enter, and the script tracks him frame-by-frame, drawing a labeled green box for the final video.
* **To run:** `python post_process_tracking.py -i Videos/tmp/trimmed.mp4 -o Videos/tmp/tracked.mp4`

### Step 4: Making it Phone-Friendly (`crop_vid.py`)
My webcam shoots in widescreen, but I want these clips vertical for YouTube Shorts or TikTok. This script opens the video, lets me click and drag a box over the area I want to keep, and then renders out a 1080x1920 vertical video.
* **To run:** `python crop_vid.py -i Videos/tmp/tracked.mp4 -o FINAL_OUTPUT.mp4`

---

## How to Install

If you want to run this yourself to track your own yard wildlife, clone this repository and install the dependencies:

```bash
pip install -r requirements.txt