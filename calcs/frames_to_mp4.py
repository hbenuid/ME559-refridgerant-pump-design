# /// script
# requires-python = ">=3.12"
# dependencies = ["imageio-ffmpeg>=0.5", "pillow>=10"]
# ///
"""Makes a folder of PNG frames (frame_0000.png, ...) into an H.264 MP4 that plays in QuickTime, PowerPoint and
browsers. For the frames from calcs/cfd_videos.py and calcs/cfd_pump_video.py. There is no ffmpeg on the Mac, so it
uses the one imageio-ffmpeg brings; uv installs it for this script alone, outside the project's environment.

    uv run calcs/frames_to_mp4.py tmp/cfd_videos/pockets pockets.mp4 [--fps 25]
"""
import argparse
from pathlib import Path

import imageio_ffmpeg
from PIL import Image


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("frames", type=Path, help="folder of frame_NNNN.png")
    ap.add_argument("out", type=Path, help="the .mp4 to write")
    ap.add_argument("--fps", type=float, default=25)
    a = ap.parse_args()
    files = sorted(a.frames.glob("frame_*.png"))
    if not files:
        raise SystemExit(f"No frames in {a.frames}")
    w, h = Image.open(files[0]).size
    a.out.parent.mkdir(parents=True, exist_ok=True)
    writer = imageio_ffmpeg.write_frames(str(a.out), (w, h), fps=a.fps, codec="libx264", pix_fmt_out="yuv420p",
                                         quality=None, bitrate=None, macro_block_size=8,
                                         output_params=["-crf", "18", "-preset", "slow", "-movflags", "+faststart"])
    writer.send(None)
    for f in files:
        writer.send(Image.open(f).convert("RGB").tobytes())
    writer.close()
    print(f"Wrote {a.out}: {len(files)} frames, {len(files) / a.fps:.1f} s, {a.out.stat().st_size / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
