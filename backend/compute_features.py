# compute_features.py
import cv2
import numpy as np
import os
import json

# ------------------------------
# Video feature extractor
# ------------------------------

def extract_features_from_video(video_path):
    cap = cv2.VideoCapture(video_path)
    radii = []

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        gray = cv2.GaussianBlur(gray, (7, 7), 0)
        _, th = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)

        cnts, _ = cv2.findContours(th, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        best = None
        best_score = -1
        for c in cnts:
            area = cv2.contourArea(c)
            if area < 50:
                continue
            (x, y), r = cv2.minEnclosingCircle(c)
            per = cv2.arcLength(c, True) + 1e-6
            circ = 4 * np.pi * area / (per * per)
            score = circ * area
            if score > best_score:
                best_score = score
                best = r

        if best is not None:
            radii.append(best)

    cap.release()

    if len(radii) == 0:
        return None  # no pupil detected

    radii = np.array(radii)

    features = {
        "mean_pupil": float(np.mean(radii)),
        "median_pupil": float(np.median(radii)),
        "std_pupil": float(np.std(radii)),
        "min_pupil": float(np.min(radii)),
        "max_pupil": float(np.max(radii)),
        "range_pupil": float(np.max(radii) - np.min(radii)),
        "constriction_speed": float((radii[0] - radii[-1]) / max(1, len(radii))),
        "latency_frames": int(np.argmax(radii < (np.mean(radii) - 2))),
    }
    return features

# ------------------------------
# Image feature extractor (simple)
# ------------------------------

def extract_features_from_image(image_path):
    img = cv2.imread(image_path)
    if img is None:
        return None

    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    gray = cv2.GaussianBlur(gray, (7, 7), 0)
    _, th = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)

    cnts, _ = cv2.findContours(th, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    best = None
    best_score = -1
    for c in cnts:
        area = cv2.contourArea(c)
        if area < 20:
            continue
        (x, y), r = cv2.minEnclosingCircle(c)
        per = cv2.arcLength(c, True) + 1e-6
        circ = 4 * np.pi * area / (per * per)
        score = circ * area
        if score > best_score:
            best_score = score
            best = r

    if best is None:
        return None

    features = {
        "mean_pupil": float(best),
        "median_pupil": float(best),
        "std_pupil": 0.0,
        "min_pupil": float(best),
        "max_pupil": float(best),
        "range_pupil": 0.0,
        "constriction_speed": 0.0,
        "latency_frames": 0,
    }
    return features

# --------------------------------------------
# Unified function used by app.py
# --------------------------------------------

def extract_features_from_image_or_video(path):
    ext = path.lower().split(".")[-1]

    if ext in ["mp4", "mov", "avi", "mkv"]:
        return extract_features_from_video(path)
    else:
        return extract_features_from_image(path)
