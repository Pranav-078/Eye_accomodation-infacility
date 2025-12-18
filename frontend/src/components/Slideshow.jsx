import React, { useEffect, useRef, useState } from "react";
import { motion, AnimatePresence } from "framer-motion";

export default function Slideshow({ slides = [], autoPlay = true, interval = 5000 }) {
    const [index, setIndex] = useState(0);
    const timerRef = useRef(null);

    useEffect(() => {
        if (!autoPlay || slides.length < 2) return;
        timerRef.current = setInterval(() => setIndex((i) => (i + 1) % slides.length), interval);
        return () => clearInterval(timerRef.current);
    }, [autoPlay, slides.length, interval]);

    function go(i) {
        clearInterval(timerRef.current);
        setIndex(i);
        if (autoPlay) {
            timerRef.current = setInterval(() => setIndex((x) => (x + 1) % slides.length), interval);
        }
    }

    if (!slides || slides.length === 0) return null;

    return (
        <div className="slideshow glass-plate" aria-roledescription="carousel">
            <div className="slideshow-inner">
                <button className="slide-nav left" onClick={() => go((index - 1 + slides.length) % slides.length)} aria-label="Previous">‹</button>

                <div className="slide-stage">
                    <AnimatePresence initial={false}>
                        {slides.map((s, i) =>
                            i === index ? (
                                <motion.div
                                    key={i}
                                    className="slide"
                                    initial={{ opacity: 0, x: 30 }}
                                    animate={{ opacity: 1, x: 0 }}
                                    exit={{ opacity: 0, x: -30 }}
                                    transition={{ duration: 0.45 }}
                                >
                                    <div className="slide-icon">{s.icon}</div>
                                    <h3 className="slide-title">{s.title}</h3>
                                    <p className="slide-text">{s.text}</p>
                                </motion.div>
                            ) : null
                        )}
                    </AnimatePresence>
                </div>

                <button className="slide-nav right" onClick={() => go((index + 1) % slides.length)} aria-label="Next">›</button>
            </div>

            <div className="dots">
                {slides.map((_, i) => (
                    <button key={i} className={`dot ${i === index ? "active" : ""}`} onClick={() => go(i)} aria-label={`Go to slide ${i + 1}`} />
                ))}
            </div>
        </div>
    );
}
