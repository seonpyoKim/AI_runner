"""A capture never falls back to a monitor, microphone or keyboard hook."""
import json
import math
import subprocess

from analysis.storage import output


def capture_args(video, seconds):
    source = ("gfxcapture=window_exe='(?i)^trgame[.]exe$':capture_cursor=0:"
              "display_border=1:max_framerate=60,hwdownload,format=bgra,"
              "scale=trunc(iw/2)*2:trunc(ih/2)*2,format=yuv420p[v]")
    return ["ffmpeg", "-hide_banner", "-loglevel", "error", "-nostdin", "-n",
            "-filter_complex", source, "-map", "[v]", "-an", "-t", str(seconds),
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "17",
            "-enc_time_base", "filter", "-fps_mode", "passthrough", str(output(video))]


def timestamps(path):
    info = subprocess.check_output([
        "ffprobe", "-v", "error", "-select_streams", "v:0", "-show_frames",
        "-show_entries", "frame=best_effort_timestamp_time", "-of", "json", str(path)])
    pts = [round(float(frame["best_effort_timestamp_time"]) * 1000, 6)
           for frame in json.loads(info)["frames"]]
    if len(pts) < 2 or not all(map(math.isfinite, pts)) or any(
            b <= a for a, b in zip(pts, pts[1:])):
        raise ValueError("Missing or non-increasing presentation timestamps")
    return pts
