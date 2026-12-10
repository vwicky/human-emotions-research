"""Pulse from the face: the classical rPPG methods on mean skin colour traces.

Input: the mean R, G, B of a skin region per frame, resampled to a uniform rate (frame times of a
webcam are uneven). Methods (decision B2, notes/06):
- GREEN: the green channel alone (Verkruysse et al. 2008);
- ICA: blind source separation of the three channels, the most periodic component (Poh et al. 2010);
- CHROM: chrominance signals 3R-2G and 1.5R+G-1.5B (de Haan and Jeanne 2013);
- POS: projection on the plane orthogonal to the skin tone, overlap-added 1.6 s windows (Wang et al. 2017);
- LGI: the colour component orthogonal to the main (illumination) direction (Pilz et al. 2018);
- OMIT: the same projection with a QR decomposition (Casado and Lopez 2023).

Heart rate per window: band-pass 0.7 to 3.0 Hz (42 to 180 bpm), the highest peak of the
periodogram. Quality indices: SNR as in de Haan and Jeanne (power near the peak and its first
harmonic against the rest of the band, dB) and the ratio of the two highest peaks.
"""

from __future__ import annotations

import warnings

import numpy as np
from scipy import signal
from sklearn.decomposition import FastICA
from sklearn.exceptions import ConvergenceWarning

LOW, HIGH = 0.7, 3.0        # Hz
METHODS = ("green", "ica", "chrom", "pos", "lgi", "omit")


def resample(times: np.ndarray, values: np.ndarray, fs: float = 30.0):
    """Linear resampling of [n, k] values at uneven times to a uniform grid."""
    grid = np.arange(times[0], times[-1], 1.0 / fs)
    return grid, np.stack([np.interp(grid, times, values[:, k]) for k in range(values.shape[1])], axis=1)


def _bandpass(x: np.ndarray, fs: float) -> np.ndarray:
    b, a = signal.butter(3, [LOW / (fs / 2), HIGH / (fs / 2)], btype="band")
    return signal.filtfilt(b, a, x, axis=0)


def _norm(rgb: np.ndarray) -> np.ndarray:
    return rgb / np.maximum(rgb.mean(axis=0, keepdims=True), 1e-6)


def green(rgb, fs):
    return _bandpass(signal.detrend(_norm(rgb)[:, 1]), fs)


def chrom(rgb, fs):
    c = _norm(rgb)
    x = _bandpass(3 * c[:, 0] - 2 * c[:, 1], fs)
    y = _bandpass(1.5 * c[:, 0] + c[:, 1] - 1.5 * c[:, 2], fs)
    return x - (x.std() / max(y.std(), 1e-9)) * y


def pos(rgb, fs):
    n = len(rgb)
    win = int(round(1.6 * fs))
    h = np.zeros(n)
    for start in range(0, n - win + 1):
        c = rgb[start:start + win]
        c = c / np.maximum(c.mean(axis=0, keepdims=True), 1e-6)
        s1 = c[:, 1] - c[:, 2]
        s2 = c[:, 1] + c[:, 2] - 2 * c[:, 0]
        p = s1 + (s1.std() / max(s2.std(), 1e-9)) * s2
        h[start:start + win] += p - p.mean()
    return _bandpass(h, fs)


def ica(rgb, fs):
    warnings.filterwarnings("ignore", category=ConvergenceWarning)   # short windows; the result is still scored
    x = signal.detrend(_norm(rgb), axis=0)
    x = (x - x.mean(axis=0)) / np.maximum(x.std(axis=0), 1e-9)
    sources = FastICA(n_components=3, random_state=0, max_iter=500, whiten="unit-variance").fit_transform(x)
    best, best_power = None, -1.0
    for k in range(3):
        s = _bandpass(sources[:, k], fs)
        f, p = signal.periodogram(s, fs, nfft=max(4096, len(s)))
        band = (f >= LOW) & (f <= HIGH)
        if p[band].max() / max(p.sum(), 1e-12) > best_power:
            best, best_power = s, p[band].max() / max(p.sum(), 1e-12)
    return best


def _projection(rgb, fs, use_qr):
    x = _norm(rgb).T                                  # [3, n]
    if use_qr:
        q, _ = np.linalg.qr(x)
        u = q[:, :1]
    else:
        u, _, _ = np.linalg.svd(x @ x.T)
        u = u[:, :1]
    y = (np.eye(3) - u @ u.T) @ x
    return _bandpass(y[1], fs)


def lgi(rgb, fs):
    return _projection(rgb, fs, use_qr=False)


def omit(rgb, fs):
    return _projection(rgb, fs, use_qr=True)


FUNCTIONS = {"green": green, "ica": ica, "chrom": chrom, "pos": pos, "lgi": lgi, "omit": omit}


def heart_rate(bvp: np.ndarray, fs: float) -> tuple[float, float, float]:
    """Heart rate (bpm), SNR (dB) and the ratio of the two highest peaks in the band."""
    f, p = signal.periodogram(bvp - bvp.mean(), fs, nfft=max(8192, len(bvp)))
    band = (f >= LOW) & (f <= HIGH)
    fb, pb = f[band], p[band]
    k = int(pb.argmax())
    f0 = fb[k]
    near = (np.abs(fb - f0) <= 0.1) | (np.abs(fb - 2 * f0) <= 0.2)
    snr = 10 * np.log10(pb[near].sum() / max(pb[~near].sum(), 1e-12))
    peaks, _ = signal.find_peaks(pb)
    heights = np.sort(pb[peaks])[::-1] if len(peaks) else np.array([pb[k]])
    ratio = float(heights[0] / heights[1]) if len(heights) > 1 and heights[1] > 0 else float("inf")
    return float(60 * f0), float(snr), ratio


def windows(times: np.ndarray, rgb: np.ndarray, length: float = 10.0, step: float = 1.0, fs: float = 30.0,
            methods=METHODS) -> list[dict]:
    """Heart rate of every method in sliding windows; rgb [n, 3] at the given (uneven) times."""
    good = np.isfinite(rgb).all(axis=1)
    if good.sum() < length * fs / 2:
        return []
    grid, uniform = resample(times[good], rgb[good], fs)
    n = int(round(length * fs))
    rows = []
    for start in range(0, len(grid) - n + 1, int(round(step * fs))):
        t0, t1 = grid[start], grid[start + n - 1]
        # a window with a long gap (no face) is not used
        inside = times[good][(times[good] >= t0) & (times[good] <= t1)]
        if len(inside) < 0.8 * length * 15 or np.diff(inside).max(initial=0) > 1.0:
            continue
        row = {"t_start": float(t0), "t_end": float(t1)}
        segment = uniform[start:start + n]
        for m in methods:
            hr, snr, ratio = heart_rate(FUNCTIONS[m](segment, fs), fs)
            row[f"{m}_hr"], row[f"{m}_snr"], row[f"{m}_peak_ratio"] = hr, snr, ratio
        rows.append(row)
    return rows
