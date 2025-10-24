""" Audio decoding functionality for Mureka generation results """

from __future__ import annotations

import io
from typing import Dict

import torch

try:
    import av
except ImportError:
    av = None

from .shared import GenerationResult, DownloadClient


def f32_pcm(wav: torch.Tensor) -> torch.Tensor:
    """ Convert audio to float 32 bits PCM format """
    if wav.dtype.is_floating_point:
        return wav
    if wav.dtype == torch.int16:
        return wav.float() / (2 ** 15)
    if wav.dtype == torch.int32:
        return wav.float() / (2 ** 31)
    raise ValueError(f"Unsupported wav dtype: {wav.dtype}")


def load_audio_from_bytes(audio_content: bytes) -> tuple[torch.Tensor, int]:
    """ Load audio from bytes using PyAV with BytesIO """
    if av is None:
        raise ImportError("PyAV is required for audio decoding. Please install it with: pip install av")

    audio_buffer = io.BytesIO(audio_content)

    with av.open(audio_buffer, format='mp3') as af:
        if not af.streams.audio:
            raise ValueError("No audio stream found in the file.")

        stream = af.streams.audio[0]
        sr = stream.codec_context.sample_rate
        n_channels = stream.channels

        frames = []
        for frame in af.decode(streams=stream.index):
            buf = torch.from_numpy(frame.to_ndarray())
            if buf.shape[0] != n_channels:
                buf = buf.view(-1, n_channels).t()

            frames.append(buf)

        if not frames:
            raise ValueError("No audio frames decoded.")

        wav = torch.cat(frames, dim=1)
        wav = f32_pcm(wav)
        return wav, sr


class DecodeClient:
    """ Client for decoding Mureka generation results into ComfyUI AUDIO format """

    def decode_audio(self, result: GenerationResult) -> Dict[str, torch.Tensor]:
        """ Decode generation result into ComfyUI AUDIO format """
        # Extract URL from first choice
        url = result.choices[0].url

        # Download audio to memory
        download_client = DownloadClient()
        audio_content = download_client.download_file_with_retry(url)

        # Load audio using PyAV with BytesIO (no temp files!)
        waveform, sample_rate = load_audio_from_bytes(audio_content)

        # Add batch dimension to match ComfyUI LoadAudio pattern
        waveform = waveform.unsqueeze(0)

        return {
            "waveform": waveform,
            "sample_rate": sample_rate,
        }


__all__ = [
    "DecodeClient",
]
