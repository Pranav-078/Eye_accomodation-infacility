import React, { useRef, useState, useEffect } from "react";

/**
 * FileUploader.jsx
 *
 * - Uses Vite env: import.meta.env.VITE_API_URL (if set) otherwise posts to "/upload"
 * - Drag & drop + click to open file picker
 * - Image/video preview (thumbnail), upload progress, simple error handling
 * - Props:
 *    onStart(): called when upload begins
 *    onResult({ fileName, result }): called with backend response JSON or null on error
 */

const BASE = import.meta.env?.VITE_API_URL ? import.meta.env.VITE_API_URL : "";
const UPLOAD_URL = (BASE ? BASE.replace(/\/$/, "") : "") + "/upload";

export default function FileUploader({ onStart = () => { }, onResult = () => { } }) {
    const inputRef = useRef(null);
    const [file, setFile] = useState(null);
    const [previewUrl, setPreviewUrl] = useState(null);
    const [uploading, setUploading] = useState(false);
    const [progress, setProgress] = useState(0);
    const [status, setStatus] = useState("");
    const [error, setError] = useState(null);

    useEffect(() => {
        return () => {
            if (previewUrl) URL.revokeObjectURL(previewUrl);
        };
    }, [previewUrl]);

    function openPicker() {
        inputRef.current?.click();
    }

    function handleInputChange(e) {
        const f = e.target.files && e.target.files[0];
        if (f) selectFile(f);
    }

    function handleDrop(e) {
        e.preventDefault();
        e.stopPropagation();
        const f = e.dataTransfer.files && e.dataTransfer.files[0];
        if (f) selectFile(f);
    }

    function handleDragOver(e) {
        e.preventDefault();
        e.stopPropagation();
    }

    function selectFile(f) {
        setError(null);
        setFile(f);
        try {
            const url = URL.createObjectURL(f);
            setPreviewUrl(url);
        } catch {
            setPreviewUrl(null);
        }
        setStatus("Ready to upload");
        setProgress(0);
    }

    function clearAll(e) {
        if (e) e.stopPropagation();
        setFile(null);
        setStatus("");
        setProgress(0);
        setError(null);
        setUploading(false);
        if (previewUrl) {
            URL.revokeObjectURL(previewUrl);
            setPreviewUrl(null);
        }
        onResult({ fileName: null, result: null });
    }

    function uploadFileXHR(e) {
        if (e) e.stopPropagation();
        if (!file) {
            setError("Please choose a file first.");
            return;
        }
        setError(null);
        setUploading(true);
        setProgress(0);
        setStatus("Uploading...");
        onStart();

        const fd = new FormData();
        fd.append("file", file);

        const xhr = new XMLHttpRequest();
        xhr.open("POST", UPLOAD_URL, true);

        xhr.upload.onprogress = function (ev) {
            if (ev.lengthComputable) {
                const p = Math.round((ev.loaded / ev.total) * 100);
                setProgress(p);
                setStatus(`Uploading — ${p}%`);
            }
        };

        xhr.onload = function () {
            setUploading(false);
            if (xhr.status >= 200 && xhr.status < 300) {
                try {
                    const json = JSON.parse(xhr.responseText);
                    setStatus("Analysis complete");
                    setProgress(100);
                    // return server JSON (label, probability, url, features)
                    onResult({ fileName: file.name, result: json });
                } catch (err) {
                    setError("Invalid JSON from server");
                    onResult({ fileName: file.name, result: null });
                }
            } else {
                setError(`Server error ${xhr.status}`);
                onResult({ fileName: file.name, result: null });
            }
        };

        xhr.onerror = function () {
            setUploading(false);
            setError("Network error during upload");
            onResult({ fileName: file.name, result: null });
        };

        xhr.send(fd);
    }

    return (
        <div className="uploader-component">
            <input
                ref={inputRef}
                type="file"
                accept="image/*,video/*"
                style={{ display: "none" }}
                onChange={handleInputChange}
            />

            <div
                className={`dropzone ${file ? "has-file" : ""}`}
                onClick={() => openPicker()}
                onDrop={handleDrop}
                onDragOver={handleDragOver}
                role="button"
                tabIndex={0}
                onKeyDown={(e) => e.key === "Enter" && openPicker()}
            >
                {!file && (
                    <div className="drop-instructions">
                        <div className="icon" style={{ fontSize: 36, marginBottom: 8 }}>📁</div>
                        <div style={{ fontWeight: 800, marginBottom: 6 }}>Drag & drop a photo or short video</div>
                        <div style={{ color: "rgba(255,255,255,0.65)" }}>
                            or click to choose — jpg, png, mp4, mov. Short videos (2–6s) recommended.
                        </div>
                        <div style={{ marginTop: 10, color: "rgba(255,255,255,0.45)", fontSize: 13 }}>Click anywhere to choose a file</div>
                    </div>
                )}

                {file && (
                    <div className="file-chosen" onClick={(e) => e.stopPropagation()} style={{ display: "flex", gap: 18, width: "100%" }}>
                        <div className="preview-ct" style={{ flex: "0 0 auto", width: 160, height: 120 }}>
                            {previewUrl && file.type.startsWith("image") && <img src={previewUrl} alt="preview" />}
                            {previewUrl && file.type.startsWith("video") && (
                                <video src={previewUrl} controls={false} muted playsInline style={{ maxWidth: "100%", maxHeight: "100%" }} />
                            )}
                        </div>

                        <div style={{ flex: 1 }}>
                            <div style={{ fontWeight: 800 }}>{file.name}</div>
                            <div style={{ color: "rgba(255,255,255,0.65)", marginTop: 6 }}>{(file.size / 1024 / 1024).toFixed(2)} MB</div>

                            <div style={{ display: "flex", gap: 12, marginTop: 16 }}>
                                <button className="primary-btn" onClick={uploadFileXHR} disabled={uploading}>
                                    {uploading ? `Uploading ${progress}%` : "Detect"}
                                </button>
                                <button className="clear-btn" onClick={clearAll} disabled={uploading}>
                                    Clear
                                </button>
                            </div>

                            {uploading && (
                                <div className="progress-row" style={{ marginTop: 12 }}>
                                    <div style={{ height: 8, background: "rgba(255,255,255,0.04)", borderRadius: 6, overflow: "hidden" }}>
                                        <div style={{ width: `${progress}%`, height: "100%", background: "linear-gradient(90deg,#c084fc,#7c3aed)" }} />
                                    </div>
                                    <div style={{ marginTop: 8, color: "rgba(255,255,255,0.65)" }}>{status}</div>
                                </div>
                            )}

                            {!uploading && status && <div style={{ marginTop: 12, color: "rgba(255,255,255,0.75)" }}>{status}</div>}
                            {error && <div className="error" style={{ marginTop: 10 }}>{error}</div>}
                        </div>
                    </div>
                )}
            </div>

            {!file && (
                <div style={{ marginTop: 14 }}>
                    <button className="primary-btn" onClick={openPicker}>
                        Choose file
                    </button>
                </div>
            )}
        </div>
    );
}
