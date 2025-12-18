// src/components/Eye.jsx
import React, { useRef, useEffect } from "react";
import "./eye.css"; // optional: small local CSS OR rely on src/styles.css

export default function Eye({ width = 420, height = 220 }) {
    const wrapperRef = useRef(null);
    const pupilRef = useRef(null);

    useEffect(() => {
        const wrapper = wrapperRef.current;
        const pupil = pupilRef.current;
        if (!wrapper || !pupil) return;

        // bounding ellipse center and radii (relative to wrapper)
        const rect = wrapper.getBoundingClientRect();
        const cx = rect.width / 2;
        const cy = rect.height / 2;
        // horizontal radius is wide, vertical a bit smaller
        const rx = rect.width * 0.35;
        const ry = rect.height * 0.45;
        const maxPupilOffsetX = rx - 28; // keep pupil inside border
        const maxPupilOffsetY = ry - 28;

        function handleMove(e) {
            const r = wrapper.getBoundingClientRect();
            const mx = e.clientX - r.left;
            const my = e.clientY - r.top;

            // compute relative vector from center
            const dx = (mx - cx) / rx;
            const dy = (my - cy) / ry;

            // if point outside ellipse, normalize
            const mag = Math.hypot(dx, dy);
            let nx = dx, ny = dy;
            if (mag > 1) {
                nx = dx / mag;
                ny = dy / mag;
            }

            const px = nx * maxPupilOffsetX;
            const py = ny * maxPupilOffsetY;

            pupil.style.transform = `translate(${px}px, ${py}px)`;
        }

        // small idle motion to make eye feel alive
        let idle = true;
        let idleTimer = null;
        function startIdle() {
            idle = true;
            let t = 0;
            idleTimer = setInterval(() => {
                if (!idle) return;
                t += 0.06;
                const px = Math.sin(t) * 6;
                const py = Math.cos(t * 0.9) * 4;
                pupil.style.transform = `translate(${px}px, ${py}px)`;
            }, 40);
        }
        startIdle();

        function onEnter() {
            idle = false;
        }
        function onLeave() {
            idle = true;
        }

        wrapper.addEventListener("mousemove", handleMove);
        wrapper.addEventListener("mouseenter", onEnter);
        wrapper.addEventListener("mouseleave", onLeave);

        return () => {
            wrapper.removeEventListener("mousemove", handleMove);
            wrapper.removeEventListener("mouseenter", onEnter);
            wrapper.removeEventListener("mouseleave", onLeave);
            clearInterval(idleTimer);
        };
    }, []);

    return (
        <div
            ref={wrapperRef}
            className="eye-card"
            style={{ width: `${width}px`, height: `${height}px` }}
            aria-hidden="true"
        >
            {/* subtle glass panel */}
            <div className="eye-panel">
                {/* outer oval (very subtle) */}
                <svg className="eye-svg" viewBox="0 0 100 50" preserveAspectRatio="none" aria-hidden>
                    {/* very faint outer stroke (reduced weight + opacity) */}
                    <ellipse cx="50" cy="25" rx="44" ry="20" className="outer-oval" />
                    {/* faint concentric rings for depth */}
                    <ellipse cx="50" cy="25" rx="28" ry="12" className="inner-ring ring1" />
                    <ellipse cx="50" cy="25" rx="18" ry="8" className="inner-ring ring2" />
                </svg>

                {/* pupil container - positioned center via CSS, transform moves it */}
                <div className="pupil-wrap">
                    <div className="pupil-shadow" />
                    <div ref={pupilRef} className="pupil">
                        <div className="pupil-reflection" />
                    </div>
                </div>
            </div>
        </div>
    );
}
