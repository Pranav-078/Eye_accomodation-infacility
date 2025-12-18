# pupil_extractor.py
"""
Simple pupil extractor for frontal eye videos/images.
Outputs JSON with:
  { "filename": "...", "fps": ..., "frames": N, "times": [...], "pupil_radii": [...], "centers": [[x,y], ...] }
Works on .mp4, .mov, .avi or single images (jpg/png).
"""

import cv2
import numpy as np
import json
import os
import sys
from tqdm import tqdm

OUT_SERIES_DIR = "outputs/series"
OUT_VIS_DIR = "outputs/visuals"

os.makedirs(OUT_SERIES_DIR, exist_ok=True)
os.makedirs(OUT_VIS_DIR, exist_ok=True)

def detect_pupil_in_frame(gray):
    # preprocess
    g = cv2.equalizeHist(gray)
    g = cv2.GaussianBlur(g, (7,7), 0)
    # adaptive thresholding - dark pupil on lighter iris
    th = cv2.adaptiveThreshold(g, 255, cv2.ADAPTIVE_THRESH_MEAN_C, cv2.THRESH_BINARY_INV, 31, 10)
    # clean up
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5,5))
    th = cv2.morphologyEx(th, cv2.MORPH_OPEN, kernel, iterations=1)
    # find contours
    contours, _ = cv2.findContours(th, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not contours:
        return None, None, th
    # prefer largest roughly circular dark region
    best = None
    best_score = -1
    for c in contours:
        area = cv2.contourArea(c)
        if area < 15: continue
        (x,y), radius = cv2.minEnclosingCircle(c)
        if radius <= 1: continue
        # circularity score
        perimeter = cv2.arcLength(c, True)
        circularity = 4 * np.pi * area / (perimeter*perimeter + 1e-6)
        score = circularity * (area)
        if score > best_score:
            best_score = score
            best = (int(x), int(y), int(radius), area, circularity)
    if best is None:
        return None, None, th
    x,y,radius,area,circ = best
    return (x,y), float(radius), th

def process_video(path):
    name = os.path.basename(path)
    cap = cv2.VideoCapture(path)
    if not cap.isOpened():
        raise RuntimeError("Cannot open " + path)
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
    times = []
    radii = []
    centers = []
    vis_frames = []
    pbar = tqdm(total=frames, desc=name, unit="f")
    idx = 0
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        center, radius, mask = detect_pupil_in_frame(gray)
        if center is None:
            centers.append([None, None])
            radii.append(None)
        else:
            centers.append([float(center[0]), float(center[1])])
            radii.append(float(radius))
        times.append(idx / fps if fps>0 else idx)
        # optional visual save for first couple frames (for debugging)
        if idx < 6:
            vis = frame.copy()
            if center is not None:
                cv2.circle(vis, (int(center[0]), int(center[1])), int(radius), (0,255,0), 2)
            vis_frames.append(vis)
        idx += 1
        pbar.update(1)
    pbar.close()
    cap.release()
    out = {
        "filename": name,
        "fps": fps,
        "frames": len(times),
        "times": times,
        "pupil_radii": radii,
        "centers": centers
    }
    out_path = os.path.join(OUT_SERIES_DIR, name + ".json")
    with open(out_path, "w") as f:
        json.dump(out, f)
    # save a small montage of first frames if present
    if vis_frames:
        # stack horizontally
        h = cv2.hconcat([cv2.resize(v, (240, int(240 * v.shape[0] / v.shape[1]))) for v in vis_frames])
        cv2.imwrite(os.path.join(OUT_VIS_DIR, name + ".jpg"), h)
    print("Saved series to", out_path)
    return out_path

def process_image(path):
    name = os.path.basename(path)
    img = cv2.imread(path)
    if img is None:
        raise RuntimeError("Cannot read image " + path)
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    center, radius, mask = detect_pupil_in_frame(gray)
    out = {
        "filename": name,
        "fps": 0,
        "frames": 1,
        "times": [0],
        "pupil_radii": [radius],
        "centers": [list(center) if center else [None, None]]
    }
    out_path = os.path.join(OUT_SERIES_DIR, name + ".json")
    with open(out_path, "w") as f:
        json.dump(out, f)
    # save visual
    vis = img.copy()
    if center is not None:
        cv2.circle(vis, (int(center[0]), int(center[1])), int(radius), (0,255,0), 2)
    cv2.imwrite(os.path.join(OUT_VIS_DIR, name + ".jpg"), vis)
    print("Saved image series to", out_path)
    return out_path

def main():
    if len(sys.argv) < 2:
        print("Usage: python pupil_extractor.py <file_or_folder> [file_or_folder ...]")
        print("Example: python pupil_extractor.py videos/")
        sys.exit(1)
    inputs = sys.argv[1:]
    for inp in inputs:
        if os.path.isdir(inp):
            for f in os.listdir(inp):
                p = os.path.join(inp, f)
                if os.path.splitext(p)[1].lower() in [".mp4", ".mov", ".avi", ".mkv"]:
                    try:
                        process_video(p)
                    except Exception as e:
                        print("Failed:", p, e)
                elif os.path.splitext(p)[1].lower() in [".jpg", ".jpeg", ".png"]:
                    try:
                        process_image(p)
                    except Exception as e:
                        print("Failed image:", p, e)
        else:
            ext = os.path.splitext(inp)[1].lower()
            if ext in [".mp4", ".mov", ".avi", ".mkv"]:
                process_video(inp)
            elif ext in [".jpg", ".jpeg", ".png"]:
                process_image(inp)
            else:
                print("Skipping unknown file", inp)

if __name__ == "__main__":
    main()
