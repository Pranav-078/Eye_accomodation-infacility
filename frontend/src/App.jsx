import React, { useEffect, useRef, useState } from "react";
import FileUploader from "./components/FileUploader";
import "./styles.css";

/**
 * Full App.jsx for Drishti AI frontend
 * - Hero with eye that follows mouse
 * - Slideshow
 * - FileUploader (separate component)
 * - Results card (shows prediction + preview)
 */

export default function App() {
    const [lastResult, setLastResult] = useState(null);
    const [lastFileUrl, setLastFileUrl] = useState(null);
    const [busy, setBusy] = useState(false);
    const eyeRef = useRef(null);
    const pupilRef = useRef(null);

    // Eye follows mouse
    useEffect(() => {
        function onMove(e) {
            const eye = eyeRef.current;
            const pupil = pupilRef.current;
            if (!eye || !pupil) return;

            const rect = eye.getBoundingClientRect();
            const cx = rect.left + rect.width / 2;
            const cy = rect.top + rect.height / 2;

            const dx = (e.clientX - cx) / (rect.width / 2);
            const dy = (e.clientY - cy) / (rect.height / 2);

            const mx = Math.max(-1, Math.min(1, dx));
            const my = Math.max(-1, Math.min(1, dy));

            // translate up to 16px horizontally and 10px vertically
            const tx = mx * 16;
            const ty = my * 10;
            pupil.style.transform = `translate(${tx}px, ${ty}px)`;
        }

        window.addEventListener("mousemove", onMove);
        return () => window.removeEventListener("mousemove", onMove);
    }, []);

    // slideshow auto-advance
    const [slide, setSlide] = useState(0);
    useEffect(() => {
        const id = setInterval(() => setSlide((s) => (s + 1) % 3), 4200);
        return () => clearInterval(id);
    }, []);

    function handleStart() {
        setBusy(true);
        setLastResult(null);
    }

    function handleResult({ fileName, result }) {
        setBusy(false);
        if (!result) {
            setLastResult({ label: "Error", probability: 0, features: null });
            setLastFileUrl(null);
            return;
        }
        setLastResult(result);
        setLastFileUrl(result.url || null);

        // quick constrict/dilate animation for demo clarity
        const pupil = pupilRef.current;
        if (pupil) {
            pupil.classList.add("constrict");
            setTimeout(() => pupil.classList.remove("constrict"), 600);
        }
    }

    return (
        <div className="page">
            <div className="bg-orbs">
                <div className="orb orb-1" />
                <div className="orb orb-2" />
                <div className="orb orb-3" />
            </div>

            <header className="topbar">
                <div className="brand">
                    <div className="brand-pill">Drishti</div>
                    <div className="brand-sub">AI</div>
                </div>
                <div className="top-actions">
                    <button className="upload-trigger">
                        <span>Upload</span>
                        <span className="upload-dot" />
                    </button>
                </div>
            </header>

            <main className="container">
                <section className="hero">
                    <div className="hero-left">
                        <h1>Drishti AI</h1>
                        <p className="lead">
                            Quick, explainable pre-screening for Accommodative Infacility — upload a frontal eye image or a short video
                            (2–6s). The system returns a prediction, confidence, and extracted features for explainability.
                        </p>

                        <div className="badges">
                            <span className="badge">🖼️ Image or 2–6s video</span>
                            <span className="badge">👁️ Frontal recommended</span>
                            <span className="badge">💡 Avoid glare</span>
                        </div>
                    </div>

                    <div className="hero-right">
                        <div className="eye-card glass">
                            <div className="eye-viewport" ref={eyeRef}>
                                <div className="eye-oval" />
                                <div className="pupil" ref={pupilRef} />
                            </div>
                        </div>
                    </div>
                </section>

                <section className="slideshow">
                    <div className="slideshow-card glass">
                        <div className="slide" data-active={slide === 0}>
                            <div className="slide-icon">⚡</div>
                            <div className="slide-content">
                                <strong>Fast screening</strong>
                                <div>Upload a short eye clip or image — get a prediction + explainable features.</div>
                            </div>
                        </div>

                        <div className="slide" data-active={slide === 1}>
                            <div className="slide-icon">🔬</div>
                            <div className="slide-content">
                                <strong>Explainable</strong>
                                <div>We extract pupil size, variability and response timing for interpretability.</div>
                            </div>
                        </div>

                        <div className="slide" data-active={slide === 2}>
                            <div className="slide-icon">🔒</div>
                            <div className="slide-content">
                                <strong>Privacy first</strong>
                                <div>Files stay local on server; patient data control is available.</div>
                            </div>
                        </div>

                        <div className="dots">
                            <button className={slide === 0 ? "dot active" : "dot"} onClick={() => setSlide(0)}>●</button>
                            <button className={slide === 1 ? "dot active" : "dot"} onClick={() => setSlide(1)}>●</button>
                            <button className={slide === 2 ? "dot active" : "dot"} onClick={() => setSlide(2)}>●</button>
                        </div>
                    </div>
                </section>

                <section className="uploader-section">
                    <h2>Upload Image or Video</h2>
                    <FileUploader onStart={handleStart} onResult={handleResult} />
                </section>

                <section className="result-section">
                    <div className="result-card glass">
                        {busy && <div className="small-note">Processing…</div>}
                        {!busy && !lastResult && <div className="small-note">Upload a sample to see detection here.</div>}

                        {lastResult && (
                            <div className="result-grid">
                                <div className="result-left">
                                    <h3>Prediction</h3>
                                    <div className={`label ${String(lastResult.label || "").toLowerCase().includes("yes") ? "yes" : "no"}`}>
                                        {lastResult.label || "—"}
                                    </div>
                                    <div className="prob">Confidence: {Math.round((lastResult.probability || 0) * 100)}%</div>

                                    {lastResult.features && (
                                        <details className="features">
                                            <summary>Show extracted features</summary>
                                            <pre>{JSON.stringify(lastResult.features, null, 2)}</pre>
                                        </details>
                                    )}
                                </div>

                                <div className="result-right">
                                    {lastFileUrl && (
                                        <div className="preview-ct">
                                            <img alt="uploaded preview" src={lastFileUrl} />
                                        </div>
                                    )}
                                </div>
                            </div>
                        )}
                    </div>
                </section>
            </main>

            <footer className="footer">© Drishti AI — Prototype. Keep patient data private.</footer>
        </div>
    );
}
