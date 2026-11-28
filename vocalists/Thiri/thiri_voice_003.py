"""
Assignment 001 (Iteration 003): Velvet, Not Gravel
Phrase: "Merry Christmas" ("MEH - ree  KRIS - mus")
Target Spec: 48,000 Hz, 24-bit PCM, Mono WAV
Dependencies: numpy, scipy
"""

import wave
import numpy as np
from scipy.signal import butter, lfilter

SAMPLE_RATE = 48000

# Contralto Phoneme Table (Tuned for rich chest harmonics & gentle consonants)
PHONEMES = {
    "M": {   # Velvety bilabial nasal murmur (/m/)
        "f": [260.0, 980.0, 2250.0, 3200.0, 3800.0],
        "b": [55.0,  150.0, 150.0,  190.0,  240.0],
        "amp": [0.95, 0.14, 0.05,   0.02,   0.01],
        "voiced": 0.82,
        "noise": 0.0,
        "noise_band": None,
    },
    "EH": {  # Warm open-mid front vowel ("Me-")
        "f": [510.0, 1760.0, 2520.0, 3320.0, 3880.0],
        "b": [68.0,  92.0,   130.0,  175.0,  220.0],
        "amp": [1.0, 0.56,   0.24,   0.09,   0.03],
        "voiced": 1.0,
        "noise": 0.0,
        "noise_band": None,
    },
    "R": {   # Smooth retroflex approximant (/r/ - low F3 dip)
        "f": [410.0, 1300.0, 1640.0, 3220.0, 3820.0],
        "b": [65.0,  88.0,   105.0,  170.0,  215.0],
        "amp": [0.95, 0.48,  0.34,   0.08,   0.03],
        "voiced": 0.94,
        "noise": 0.0,
        "noise_band": None,
    },
    "EE": {  # Darkened choral close front vowel ("-ry")
        "f": [315.0, 2100.0, 2700.0, 3400.0, 3950.0],
        "b": [58.0,  100.0,  140.0,  180.0,  230.0],
        "amp": [1.0, 0.42,   0.26,   0.11,   0.04],
        "voiced": 1.0,
        "noise": 0.0,
        "noise_band": None,
    },
    "SIL": { # Brief articulatory stop occlusion before /k/
        "f": [400.0, 1200.0, 2500.0, 3300.0, 3900.0],
        "b": [80.0,  100.0,  140.0,  180.0,  220.0],
        "amp": [0.0, 0.0,    0.0,    0.0,    0.0],
        "voiced": 0.0,
        "noise": 0.0,
        "noise_band": None,
    },
    "K": {   # Soft velar plosive release (/k/ - de-harshified)
        "f": [450.0, 1620.0, 2420.0, 3280.0, 3880.0],
        "b": [85.0,  130.0,  150.0,  190.0,  230.0],
        "amp": [0.15, 0.25,  0.12,   0.05,   0.02],
        "voiced": 0.0,
        "noise": 0.065,
        "noise_band": (1200.0, 2150.0),
    },
    "IH": {  # Clear near-close front vowel ("Chris-")
        "f": [385.0, 1900.0, 2600.0, 3380.0, 3920.0],
        "b": [64.0,  96.0,   135.0,  175.0,  220.0],
        "amp": [1.0, 0.48,   0.24,   0.10,   0.04],
        "voiced": 1.0,
        "noise": 0.0,
        "noise_band": None,
    },
    "S": {   # Silky alveolar sibilant (/s/ - tucked smoothly under vowels)
        "f": [400.0, 1500.0, 2600.0, 3400.0, 4000.0],
        "b": [80.0,  120.0,  150.0,  190.0,  230.0],
        "amp": [0.0, 0.0,    0.0,    0.0,    0.0],
        "voiced": 0.0,
        "noise": 0.048,
        "noise_band": (5200.0, 7800.0),
    },
    "UH": {  # Rich central schwa vowel ("-mas")
        "f": [495.0, 1400.0, 2460.0, 3300.0, 3860.0],
        "b": [72.0,  94.0,   132.0,  175.0,  220.0],
        "amp": [1.0, 0.52,   0.21,   0.08,   0.03],
        "voiced": 1.0,
        "noise": 0.0,
        "noise_band": None,
    },
}


def midi_to_hz(midi_note: float) -> float:
    return 440.0 * (2.0 ** ((midi_note - 69.0) / 12.0))


def generate_pink_noise(num_samples: int, seed: int = 2026) -> np.ndarray:
    """Paul Kellet's refined pink noise filter (kept ultra-subtle in Voice 003)."""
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


def velvet_glottal_source(f0_contour: np.ndarray, breathiness: float = 0.0025) -> np.ndarray:
    """
    Generates a clean, rich, non-wheezy contralto harmonic source:
    - Smooth Rosenberg glottal pulse with strong fundamental & 2nd/3rd harmonics
    - Two-pole warm spectral tilt (-12 dB/oct) to eliminate raspiness
    - Sub-octave/fundamental chest reinforcement for velvet warmth
    """
    num_samples = len(f0_contour)
    phase = np.cumsum(f0_contour / SAMPLE_RATE) % 1.0

    # Open quotient Oq = 0.56 gives crisp harmonic definition without breathiness
    oq = 0.56
    tp = oq * 0.68

    g = np.zeros(num_samples)
    rising = phase < tp
    falling = (phase >= tp) & (phase < oq)

    t_rise = phase[rising] / tp
    g[rising] = 3.0 * (t_rise ** 2) - 2.0 * (t_rise ** 3)

    t_fall = (phase[falling] - tp) / (oq - tp)
    g[falling] = np.cos(0.5 * np.pi * t_fall) ** 1.5

    # Glottal flow derivative + 2-stage lowpass warmth filter (no harsh high-end fizz)
    dg = np.diff(g, prepend=0.0)
    b_lp, a_lp = butter(2, 1150.0 / (0.5 * SAMPLE_RATE), btype="low")
    warm_harmonics = lfilter(b_lp, a_lp, dg)
    warm_harmonics /= (np.max(np.abs(warm_harmonics)) + 1e-9)

    # Pure fundamental sine blend (22%) anchors the contralto chest register cleanly
    chest_fundamental = 0.22 * np.sin(2.0 * np.pi * phase)

    # Whisper-light aspiration (90% quieter than Voice 002)
    breath = generate_pink_noise(num_samples, seed=2026) * breathiness * g

    source = warm_harmonics + chest_fundamental + breath
    return source / (np.max(np.abs(source)) + 1e-9)


def apply_time_varying_formants(
    signal: np.ndarray,
    f_tracks: np.ndarray,
    b_tracks: np.ndarray,
    amp_tracks: np.ndarray,
    block_size: int = 96,
) -> np.ndarray:
    """Parallel 5-formant resonator bank with smooth block interpolation."""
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


def synthesize_velvet_phrase(
    timeline: list[tuple[str, float, float, bool]],
) -> np.ndarray:
    """
    Renders a smooth legato vocal phrase with balanced, non-wheezy consonants
    and warm RMS body.
    """
    total_samples = int(sum(dur for _, _, dur, _ in timeline) * SAMPLE_RATE)

    f0_target = np.zeros(total_samples)
    voiced_env = np.zeros(total_samples)
    vibrato_depth = np.zeros(total_samples)
    consonant_layer = np.zeros(total_samples)

    f_tracks = np.zeros((5, total_samples))
    b_tracks = np.zeros((5, total_samples))
    amp_tracks = np.zeros((5, total_samples))

    rng = np.random.default_rng(1225)
    white_noise = rng.standard_normal(total_samples)

    cursor = 0
    for idx, (phon_key, midi_note, dur_sec, allow_vib) in enumerate(timeline):
        n_samp = int(round(dur_sec * SAMPLE_RATE))
        end = min(cursor + n_samp, total_samples)
        seg_len = end - cursor
        if seg_len <= 0:
            break

        p = PHONEMES[phon_key]
        f0_target[cursor:end] = midi_to_hz(midi_note)

        # Smooth legato voiced envelope: only taper at phrase boundaries or true SIL gaps
        prev_voiced = (idx > 0) and (PHONEMES[timeline[idx - 1][0]]["voiced"] > 0.0)
        next_voiced = (idx < len(timeline) - 1) and (PHONEMES[timeline[idx + 1][0]]["voiced"] > 0.0)

        if p["voiced"] > 0.0:
            seg_env = np.ones(seg_len) * p["voiced"]
            att_sec = 0.012 if prev_voiced else 0.032
            rel_sec = 0.012 if next_voiced else 0.045
            att = min(int(att_sec * SAMPLE_RATE), seg_len // 2)
            rel = min(int(rel_sec * SAMPLE_RATE), seg_len // 2)

            if att > 0 and not prev_voiced:
                seg_env[:att] *= 0.5 * (1.0 - np.cos(np.pi * np.linspace(0, 1, att)))
            if rel > 0 and not next_voiced:
                seg_env[-rel:] *= 0.5 * (1.0 + np.cos(np.pi * np.linspace(0, 1, rel)))

            voiced_env[cursor:end] = seg_env

        # Smooth, gentle consonant articulation
        if p["noise"] > 0.0 and p["noise_band"] is not None:
            low_hz, high_hz = p["noise_band"]
            sos_b, sos_a = butter(
                4, [low_hz / (0.5 * SAMPLE_RATE), high_hz / (0.5 * SAMPLE_RATE)], btype="band"
            )
            band_noise = lfilter(sos_b, sos_a, white_noise[cursor:end])
            band_noise /= (np.max(np.abs(band_noise)) + 1e-9)

            t_norm = np.linspace(0, 1, seg_len)
            if phon_key == "K":
                # Soft velar tap rather than a harsh burst
                c_env = np.sin(np.pi * t_norm) ** 1.6 * np.exp(-2.5 * t_norm)
            else:
                # Smooth bell curve for /s/
                c_env = np.sin(np.pi * t_norm) ** 1.8

            consonant_layer[cursor:end] += band_noise * c_env * p["noise"]

        if allow_vib:
            t_local = np.arange(seg_len) / SAMPLE_RATE
            vib_ramp = np.clip((t_local - 0.16) / 0.22, 0.0, 1.0)
            vibrato_depth[cursor:end] = 0.010 * vib_ramp

        for k in range(5):
            f_tracks[k, cursor:end] = p["f"][k]
            b_tracks[k, cursor:end] = p["b"][k]
            amp_tracks[k, cursor:end] = p["amp"][k]

        cursor = end

    # Smooth 24 ms formant & envelope glide for seamless legato transitions
    smooth_alpha = 1.0 - np.exp(-1.0 / (0.024 * SAMPLE_RATE))
    f0_smooth = lfilter([smooth_alpha], [1.0, -(1.0 - smooth_alpha)], f0_target)
    f0_smooth[0] = f0_target[0]
    voiced_env_smooth = lfilter([smooth_alpha], [1.0, -(1.0 - smooth_alpha)], voiced_env)

    for k in range(5):
        f_tracks[k] = lfilter([smooth_alpha], [1.0, -(1.0 - smooth_alpha)], f_tracks[k])
        b_tracks[k] = lfilter([smooth_alpha], [1.0, -(1.0 - smooth_alpha)], b_tracks[k])
        amp_tracks[k] = lfilter([smooth_alpha], [1.0, -(1.0 - smooth_alpha)], amp_tracks[k])

    t_global = np.arange(total_samples) / SAMPLE_RATE
    vibrato = 1.0 + vibrato_depth * np.sin(2.0 * np.pi * 5.2 * t_global)
    f0_final = f0_smooth * vibrato

    source = velvet_glottal_source(f0_final, breathiness=0.0025)
    vocal = apply_time_varying_formants(source, f_tracks, b_tracks, amp_tracks)

    # Normalize vocal core before adding scaled consonants so consonant balance is exact
    vocal /= (np.max(np.abs(vocal)) + 1e-9)
    vocal *= voiced_env_smooth

    dry_mix = vocal + consonant_layer

    # Warm chamber reflections
    reverb = np.zeros_like(dry_mix)
    for delay_ms, gain in [(23.0, 0.11), (37.0, 0.08), (53.0, 0.05)]:
        d_samp = int((delay_ms / 1000.0) * SAMPLE_RATE)
        if d_samp < len(dry_mix):
            reverb[d_samp:] += dry_mix[:-d_samp] * gain

    mix = dry_mix + reverb

    # Gentle warm saturation (tanh soft-knee) to boost average RMS body without harsh peaks
    mix = mix / (np.max(np.abs(mix)) + 1e-9)
    mix = np.tanh(1.45 * mix) / np.tanh(1.45)

    # Final ear-safe normalization to -10.5 dBFS peak (~ -16.5 dBFS RMS)
    target_peak = 10.0 ** (-10.5 / 20.0)
    mix = mix / (np.max(np.abs(mix)) + 1e-9) * target_peak
    return mix


def write_wav_24bit_mono(filename: str, audio: np.ndarray, sample_rate: int = SAMPLE_RATE) -> dict:
    """Writes strictly compliant 48 kHz, 24-bit signed little-endian PCM mono WAV."""
    clipped = np.clip(audio, -1.0, 1.0)
    int_samples = np.round(clipped * 8388607.0).astype("<i4")
    raw_bytes = int_samples.view(np.uint8).reshape(-1, 4)[:, :3].tobytes()

    with wave.open(filename, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(3)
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
    }


if __name__ == "__main__":
    # "Merry Christmas" ("MEH - ree  KRIS - mus") on D4 -> F4 -> E4 -> D4
    merry_christmas_score = [
        # "Mer-" (D4 = 62)
        ("M",   62, 0.13, False),
        ("EH",  62, 0.44, False),
        # "-ry" (F4 = 65)
        ("R",   65, 0.10, False),
        ("EE",  65, 0.50, True),
        # Short natural word boundary
        ("SIL", 64, 0.08, False),
        # "Chris-" (E4 = 64)
        ("K",   64, 0.038, False),
        ("R",   64, 0.080, False),
        ("IH",  64, 0.38, False),
        ("S",   64, 0.11, False),
        # "-mas" (D4 = 62)
        ("M",   62, 0.11, False),
        ("UH",  62, 0.68, True),
        ("S",   62, 0.13, False),
        # Gentle room tail
        ("SIL", 62, 0.25, False),
    ]

    audio_data = synthesize_velvet_phrase(merry_christmas_score)
    stats = write_wav_24bit_mono("thiri_audition_003_velvet.wav", audio_data)
    print("Voice 003 render complete:", stats)
