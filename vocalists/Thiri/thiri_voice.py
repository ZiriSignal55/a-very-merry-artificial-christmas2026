"""
Assignment 001: Thiri Finds Her Voice
Original Mathematical Singing Synthesizer (Source-Filter Formant Model)
Target Spec: 48,000 Hz, 24-bit PCM, Mono WAV
Dependencies: numpy, scipy
"""

import wave
import numpy as np
from scipy.signal import lfilter

SAMPLE_RATE = 48000

# Contralto Vowel Formant Table: (F1, F2, F3, F4, F5) in Hz & Bandwidths (B1..B5) in Hz
VOWELS = {
    "OH": {  # "O"
        "f": [430.0, 780.0, 2450.0, 3300.0, 3850.0],
        "b": [70.0,  90.0,  130.0,  180.0,  220.0],
        "amp": [1.0, 0.45,  0.18,   0.08,   0.03],
    },
    "AH": {  # "come" (darkened choral 'ah/uh')
        "f": [620.0, 1080.0, 2500.0, 3350.0, 3900.0],
        "b": [85.0,  100.0,  140.0,  190.0,  230.0],
        "amp": [1.0, 0.55,   0.22,   0.09,   0.04],
    },
    "EE": {  # "ye"
        "f": [310.0, 2150.0, 2750.0, 3450.0, 4000.0],
        "b": [60.0,  110.0,  150.0,  190.0,  240.0],
        "amp": [1.0, 0.35,   0.25,   0.12,   0.05],
    },
    "OO": {  # "to"
        "f": [340.0, 720.0, 2350.0, 3250.0, 3800.0],
        "b": [65.0,  85.0,  130.0,  180.0,  220.0],
        "amp": [1.0, 0.30,  0.15,   0.06,   0.02],
    },
    "AW": {  # "prod"
        "f": [540.0, 880.0, 2450.0, 3300.0, 3850.0],
        "b": [80.0,  95.0,  135.0,  185.0,  225.0],
        "amp": [1.0, 0.50,  0.20,   0.08,   0.03],
    },
    "AI": {  # "night"
        "f": [660.0, 1250.0, 2550.0, 3400.0, 3950.0],
        "b": [85.0,  105.0,  145.0,  190.0,  235.0],
        "amp": [1.0, 0.58,   0.24,   0.10,   0.04],
    },
}


def midi_to_hz(midi_note: float) -> float:
    return 440.0 * (2.0 ** ((midi_note - 69.0) / 12.0))


def generate_pink_noise(num_samples: int, seed: int = 2026) -> np.ndarray:
    """Paul Kellet's refined pink noise filter for soft breath aspiration."""
    rng = np.random.default_rng(seed)
    white = rng.standard_normal(num_samples)
    b0 = b1 = b2 = b3 = b4 = b5 = b6 = 0.0
    pink = np.zeros(num_samples)
    for i, w in enumerate(white):
        b0 = 0.99886 * b0 + w * 0.0555179
        b1 = 0.99332 * b1 + w * 0.0750759
        b2 = 0.96900 * b2 + w * 0.1538520
        b3 = 0.86650 * b3 + w * 0.3104856
        b4 = 0.55000 * b4 + w * 0.5329522
        b5 = -0.7616 * b5 - w * 0.0168980
        pink[i] = b0 + b1 + b2 + b3 + b4 + b5 + b6 + w * 0.5362
        b6 = w * 0.115926
    return pink / (np.max(np.abs(pink)) + 1e-9)


def glottal_source(f0_contour: np.ndarray, breathiness: float = 0.035) -> np.ndarray:
    """
    Generates a warm contralto glottal flow derivative using a Rosenberg-style
    polynomial pulse with soft spectral roll-off and subtle aspiration noise.
    """
    num_samples = len(f0_contour)
    phase = np.cumsum(f0_contour / SAMPLE_RATE) % 1.0

    # Open quotient (Oq = 0.62) and asymmetry (Sq = 0.45) for warm chest/mixed voice
    oq = 0.62
    tp = oq * 0.65

    g = np.zeros(num_samples)
    rising = phase < tp
    falling = (phase >= tp) & (phase < oq)

    # Smooth polynomial glottal flow derivative
    t_rise = phase[rising] / tp
    g[rising] = 3.0 * (t_rise ** 2) - 2.0 * (t_rise ** 3)

    t_fall = (phase[falling] - tp) / (oq - tp)
    g[falling] = 1.0 - (t_fall ** 2)

    # Differentiate to obtain acoustic glottal flow derivative + gentle lowpass tilt
    dg = np.diff(g, prepend=0.0)
    # One-pole spectral tilt filter (-6 dB/octave warmth)
    tilt_coeff = 0.88
    warm_source = lfilter([1.0 - tilt_coeff], [1.0, -tilt_coeff], dg)

    # Add subtle breath noise modulated by glottal opening
    breath = generate_pink_noise(num_samples) * breathiness * (0.3 + 0.7 * g)
    source = warm_source + breath
    return source / (np.max(np.abs(source)) + 1e-9)


def apply_time_varying_formants(
    signal: np.ndarray,
    f_tracks: np.ndarray,
    b_tracks: np.ndarray,
    amp_tracks: np.ndarray,
    block_size: int = 128,
) -> np.ndarray:
    """
    Parallel 5-formant resonator bank updated every `block_size` samples (2.67 ms)
    for artifact-free vocal tract morphing.
    """
    num_samples = len(signal)
    output = np.zeros(num_samples)
    num_formants = f_tracks.shape[0]
    zi = np.zeros((num_formants, 2))

    for start in range(0, num_samples, block_size):
        end = min(start + block_size, num_samples)
        chunk = signal[start:end]
        mid = (start + end) // 2

        chunk_out = np.zeros_like(chunk)
        for k in range(num_formants):
            fc = f_tracks[k, mid]
            bw = b_tracks[k, mid]
            gain = amp_tracks[k, mid]

            r = np.exp(-np.pi * bw / SAMPLE_RATE)
            theta = 2.0 * np.pi * fc / SAMPLE_RATE
            b = np.array([(1.0 - r) * np.sin(theta), 0.0, -(1.0 - r) * np.sin(theta)]) * gain
            a = np.array([1.0, -2.0 * r * np.cos(theta), r ** 2])

            filtered, zi[k] = lfilter(b, a, chunk, zi=zi[k])
            chunk_out += filtered

        output[start:end] = chunk_out

    return output


def synthesize_phrase(score: list[tuple[str, float, float]], bpm: float = 104.0) -> np.ndarray:
    """
    Renders a sequence of (vowel_key, midi_pitch, duration_beats) into a mono audio array.
    """
    beat_sec = 60.0 / bpm
    total_samples = int(sum(dur * beat_sec for _, _, dur in score) * SAMPLE_RATE)

    f0_target = np.zeros(total_samples)
    env = np.zeros(total_samples)
    vibrato_depth = np.zeros(total_samples)

    f_tracks = np.zeros((5, total_samples))
    b_tracks = np.zeros((5, total_samples))
    amp_tracks = np.zeros((5, total_samples))

    cursor = 0
    for idx, (vowel_key, midi_note, dur_beats) in enumerate(score):
        n_samp = int(dur_beats * beat_sec * SAMPLE_RATE)
        end = min(cursor + n_samp, total_samples)
        seg_len = end - cursor
        if seg_len <= 0:
            break

        hz = midi_to_hz(midi_note)
        f0_target[cursor:end] = hz

        # Smooth legato envelope with soft consonant-like syllable dips
        att = min(int(0.055 * SAMPLE_RATE), seg_len // 3)
        rel = min(int(0.080 * SAMPLE_RATE), seg_len // 3)
        seg_env = np.ones(seg_len)
        seg_env[:att] = 0.5 * (1.0 - np.cos(np.pi * np.linspace(0, 1, att)))
        seg_env[-rel:] = 0.5 * (1.0 + np.cos(np.pi * np.linspace(0, 1, rel)))
        env[cursor:end] = seg_env

        # Delayed-onset contralto vibrato (activates after 220 ms on held notes)
        t_local = np.arange(seg_len) / SAMPLE_RATE
        vib_ramp = np.clip((t_local - 0.22) / 0.25, 0.0, 1.0)
        vibrato_depth[cursor:end] = 0.011 * vib_ramp  # ~19 cents subtle warmth

        v = VOWELS[vowel_key]
        for k in range(5):
            f_tracks[k, cursor:end] = v["f"][k]
            b_tracks[k, cursor:end] = v["b"][k]
            amp_tracks[k, cursor:end] = v["amp"][k]

        cursor = end

    # Smooth portamento & formant transitions (35 ms one-pole smoother)
    smooth_alpha = 1.0 - np.exp(-1.0 / (0.035 * SAMPLE_RATE))
    f0_smooth = lfilter([smooth_alpha], [1.0, -(1.0 - smooth_alpha)], f0_target)
    f0_smooth[0] = f0_target[0]

    for k in range(5):
        f_tracks[k] = lfilter([smooth_alpha], [1.0, -(1.0 - smooth_alpha)], f_tracks[k])
        b_tracks[k] = lfilter([smooth_alpha], [1.0, -(1.0 - smooth_alpha)], b_tracks[k])
        amp_tracks[k] = lfilter([smooth_alpha], [1.0, -(1.0 - smooth_alpha)], amp_tracks[k])

    # Apply 5.2 Hz vibrato + subtle organic micro-drift
    t_global = np.arange(total_samples) / SAMPLE_RATE
    vibrato = 1.0 + vibrato_depth * np.sin(2.0 * np.pi * 5.2 * t_global)
    f0_final = f0_smooth * vibrato

    source = glottal_source(f0_final, breathiness=0.03)
    vocal = apply_time_varying_formants(source, f_tracks, b_tracks, amp_tracks) * env

    # Gentle warm body boost around 240 Hz & soft room tail (subtle Schroeder-style early reflections)
    reverb = np.zeros_like(vocal)
    for delay_ms, gain in [(23.0, 0.14), (37.0, 0.10), (53.0, 0.07)]:
        d_samp = int((delay_ms / 1000.0) * SAMPLE_RATE)
        if d_samp < len(vocal):
            reverb[d_samp:] += vocal[:-d_samp] * gain

    mix = vocal + reverb
    # Normalize gently to -12.0 dBFS peak (ear-safe audition level)
    target_peak = 10.0 ** (-12.0 / 20.0)
    mix = mix / (np.max(np.abs(mix)) + 1e-9) * target_peak
    return mix


def write_wav_24bit_mono(filename: str, audio: np.ndarray, sample_rate: int = SAMPLE_RATE) -> dict:
    """Writes strictly compliant 48 kHz, 24-bit signed little-endian PCM mono WAV."""
    clipped = np.clip(audio, -1.0, 1.0)
    # Scale to 24-bit signed integer range [-8388608, 8388607]
    int_samples = np.round(clipped * 8388607.0).astype("<i4")
    # Extract lowest 3 bytes of each 32-bit little-endian integer
    raw_bytes = int_samples.view(np.uint8).reshape(-1, 4)[:, :3].tobytes()

    with wave.open(filename, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(3)  # 3 bytes = 24-bit PCM
        wf.setframerate(sample_rate)
        wf.writeframes(raw_bytes)

    peak_db = 20.0 * np.log10(np.max(np.abs(clipped)) + 1e-12)
    rms_db = 20.0 * np.log10(np.sqrt(np.mean(clipped ** 2)) + 1e-12)
    return {
        "file": filename,
        "sample_rate_hz": sample_rate,
        "bit_depth": 24,
        "channels": 1,
        "duration_sec": round(len(clipped) / sample_rate, 3),
        "peak_dbfs": round(float(peak_db), 2),
        "rms_dbfs": round(float(rms_db), 2),
        "dc_offset": round(float(np.mean(clipped)), 6),
    }


if __name__ == "__main__":
    # Audition Score: "O come ye to prod to-night" in D Dorian (104 BPM)
    # Format: (Vowel, MIDI Note, Beats)
    audition_score = [
        ("OH", 62, 1.5),  # D4 (293.66 Hz) - "O"
        ("AH", 65, 1.0),  # F4 (349.23 Hz) - "come"
        ("EE", 64, 1.0),  # E4 (329.63 Hz) - "ye"
        ("OO", 62, 0.5),  # D4 (293.66 Hz) - "to"
        ("AW", 57, 1.5),  # A3 (220.00 Hz) - "prod"
        ("OO", 60, 0.5),  # C4 (261.63 Hz) - "to-"
        ("AI", 62, 2.5),  # D4 (293.66 Hz) - "-night" (held with gentle vibrato)
    ]

    audio_data = synthesize_phrase(audition_score, bpm=104.0)
    stats = write_wav_24bit_mono("thiri_audition_001.wav", audio_data)
    print("Render complete:", stats)
