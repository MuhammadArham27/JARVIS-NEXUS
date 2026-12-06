"""Completion integrations: opt-in audio analysis, local speaker tools, capability checks.

These endpoints NEVER authorize desktop actions based on a speaker comparison.
They only accept files inside JARVIS_WORKSPACE and never keep biometric templates.
"""
from __future__ import annotations

import importlib.util
import math
import os
import wave
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
MAX_AUDIO_BYTES = 35 * 1024 * 1024
MAX_AUDIO_SECONDS = 600


def allowed_audio(path: str) -> Path:
    workspace = os.getenv('JARVIS_WORKSPACE', '').strip()
    if not workspace:
        raise ValueError('Set JARVIS_WORKSPACE to your approved folder first.')
    base = Path(workspace).expanduser().resolve(strict=True)
    p = Path(path).expanduser().resolve(strict=True)
    if base != p and base not in p.parents:
        raise PermissionError('Audio file must be inside JARVIS_WORKSPACE.')
    if p.suffix.lower() != '.wav' or not p.is_file():
        raise ValueError('Select an existing WAV audio file.')
    if p.stat().st_size > MAX_AUDIO_BYTES:
        raise ValueError('Audio file exceeds 35 MiB limit.')
    try:
        with wave.open(str(p), 'rb') as reader:
            if reader.getnchannels() not in (1, 2) or reader.getsampwidth() != 2:
                raise ValueError('Only 16-bit PCM mono/stereo WAV files are supported.')
            length = reader.getnframes() / reader.getframerate()
            if length > MAX_AUDIO_SECONDS:
                raise ValueError('Audio exceeds the 10-minute limit.')
    except (wave.Error, EOFError, ZeroDivisionError) as exc:
        raise ValueError('Malformed WAV audio file.') from exc
    return p


def audio_summary(path: str, consent: bool = False) -> dict[str, Any]:
    if not consent:
        raise PermissionError('Explicit audio-file analysis consent required.')
    p = allowed_audio(path)
    with wave.open(str(p), 'rb') as wav:
        return {'ok': True, 'name': p.name, 'duration_seconds': round(wav.getnframes()/wav.getframerate(),2),
                'channels': wav.getnchannels(), 'sample_rate_hz': wav.getframerate(),
                'bits_per_sample': wav.getsampwidth() * 8, 'bytes': p.stat().st_size,
                'privacy': 'Read-only local inspection. No recording is started.'}


def speaker_diarization(path: str, consent: bool = False) -> dict[str, Any]:
    """Optional offline pyannote Pipeline; user's locally provisioned model only.
    Diarization distinguishes anonymous speakers, NOT their identities.
    """
    if not consent:
        raise PermissionError('Explicit speaker separation consent required.')
    p = allowed_audio(path)
    model_path = os.getenv('JARVIS_DIARIZATION_MODEL_DIR', '').strip()
    if not model_path or not Path(model_path).expanduser().is_dir():
        raise RuntimeError('Set JARVIS_DIARIZATION_MODEL_DIR to a locally installed pyannote pipeline directory.')
    try:
        from pyannote.audio import Pipeline
    except ImportError as exc:
        raise RuntimeError('Optional pyannote.audio package is not installed.') from exc
    pipeline = Pipeline.from_pretrained(str(Path(model_path).expanduser().resolve()))
    diarization = pipeline(str(p))
    # Support pyannote 3.x Annotation and 4.x Annotation output fields.
    annotation = getattr(diarization, 'speaker_diarization', diarization)
    segments = []
    for turn, _, speaker in annotation.itertracks(yield_label=True):
        segments.append({'start': round(float(turn.start), 2), 'end': round(float(turn.end), 2),
                         'speaker': str(speaker)[:32]})
        if len(segments) >= 1500:
            break
    return {'ok': True, 'segments': segments, 'speaker_count': len({r['speaker'] for r in segments}),
            'note': 'Anonymous speaker diarization is not proof of identity; verify labels manually.'}


def voice_similarity(reference: str, sample: str, consent: bool = False) -> dict[str, Any]:
    """Optional similarity only; no identity authentication or access-control decisions."""
    if not consent:
        raise PermissionError('Speaker-consented sample comparison required.')
    left, right = allowed_audio(reference), allowed_audio(sample)
    try:
        import numpy as np
        from resemblyzer import VoiceEncoder, preprocess_wav
    except ImportError as exc:
        raise RuntimeError('Install optional packages resemblyzer, numpy and scipy first.') from exc
    encoder = VoiceEncoder()
    one = encoder.embed_utterance(preprocess_wav(left))
    two = encoder.embed_utterance(preprocess_wav(right))
    cosine = float(np.dot(one, two)/(np.linalg.norm(one)*np.linalg.norm(two) + 1e-12))
    if not math.isfinite(cosine):
        raise ValueError('Could not compute speaker similarity.')
    return {'ok': True, 'similarity': round(cosine,4), 'classification': 'unverified similarity score',
            'authentication': False,
            'warning': 'Speaker similarity can be spoofed, misidentify speakers or vary with noise. It must never unlock tools or authorize commands. No embeddings were stored.'}


def status() -> dict[str, Any]:
    ws=os.getenv('JARVIS_WORKSPACE','').strip()
    model=os.getenv('JARVIS_DIARIZATION_MODEL_DIR','').strip()
    return {'ok': True, 'version': '15.2',
            'audio_inspection': 'ready' if ws and Path(ws).is_dir() else 'requires_workspace',
            'speaker_diarization': 'configured_unverified' if bool(model and Path(model).is_dir() and importlib.util.find_spec('pyannote')) else 'requires_local_pyannote_model',
            'speaker_similarity': 'library_available_unverified' if importlib.util.find_spec('resemblyzer') else 'requires_optional_library',
            'biometric_authorization': 'disabled_by_design',
            'sync': 'encrypted opt-in relay via paired phone bridge (no automatic settings restore)',
            'raspberry_pi_satellite': 'opt-in recognized-text requests only; no raw audio or remote execution',
            'disclaimer': 'Installed components are not the same as end-to-end hardware verification.'}
