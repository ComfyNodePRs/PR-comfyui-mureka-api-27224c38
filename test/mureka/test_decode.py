""" Tests for Mureka decode functionality """

from unittest.mock import patch

import pytest
import torch

from mureka.decode import DecodeClient
from mureka.shared import GenerationChoice, GenerationResult


@pytest.fixture
def sample_generation_result():
    """ Sample generation result for testing """
    return GenerationResult(
        id="101841662705665",
        created_at=1761240289,
        finished_at=1761240330,
        model="mureka-7.5",
        status="succeeded",
        choices=[
            GenerationChoice(
                url="https://cdn.mureka.ai/cos-prod/open/instrumental/20251023/101674056220673-4pndpn1zHPNtZYsQbXmeXn.mp3",
                flac_url="https://cdn.mureka.ai/cos-prod/open/instrumental/20251023/101674056220673-S6fpUAUCFkzxKhuNLBbs4e.flac",
                duration=128110,
                id="101841744560131"
            )
        ],
        trace_id="b9e69e0efcdb197ba703b79d20e4540a"
    )


@pytest.fixture
def mock_audio_content():
    """ Mock audio content as bytes """
    # Create a simple audio file content (this would be actual MP3 bytes in real usage)
    return b"fake_audio_content"


class TestDecodeClient:
    """ Test cases for DecodeClient """

    def test_decode_audio_success(self, sample_generation_result, mock_audio_content):  # pylint: disable=redefined-outer-name
        """ Test successful audio decoding """
        client = DecodeClient()

        # Mock the download function to return fake audio content
        with patch('mureka.decode.DownloadClient.download_file_with_retry', return_value=mock_audio_content) as mock_download:
            # Mock load_audio_from_bytes to return fake waveform and sample rate
            mock_waveform = torch.randn(2, 44100)  # 2 channels, 1 second at 44.1kHz
            mock_sample_rate = 44100

            with patch('mureka.decode.load_audio_from_bytes', return_value=(mock_waveform, mock_sample_rate)) as mock_load:
                result = client.decode_audio(sample_generation_result)

                # Verify download was called with correct URL
                mock_download.assert_called_once_with(sample_generation_result.choices[0].url)

                # Verify load_audio_from_bytes was called with the downloaded content
                mock_load.assert_called_once_with(mock_audio_content)

                # Verify result structure
                assert "waveform" in result
                assert "sample_rate" in result

                # Verify waveform has batch dimension added
                expected_shape = (1, 2, 44100)  # batch=1, channels=2, samples=44100
                assert result["waveform"].shape == expected_shape
                assert result["sample_rate"] == mock_sample_rate

    def test_decode_audio_download_failure(self, sample_generation_result):  # pylint: disable=redefined-outer-name
        """ Test handling of download failure """
        client = DecodeClient()

        # Mock download function to raise exception
        with patch('mureka.decode.DownloadClient.download_file_with_retry', side_effect=Exception("Download failed")):
            with pytest.raises(Exception, match="Download failed"):
                client.decode_audio(sample_generation_result)

    def test_decode_audio_torchaudio_failure(self, sample_generation_result, mock_audio_content):  # pylint: disable=redefined-outer-name
        """ Test handling of torchaudio loading failure """
        client = DecodeClient()

        # Mock download to succeed but torchaudio to fail
        with patch('mureka.decode.DownloadClient.download_file_with_retry', return_value=mock_audio_content):
            with patch('mureka.decode.load_audio_from_bytes', side_effect=Exception("Audio loading failed")):
                with pytest.raises(Exception, match="Audio loading failed"):
                    client.decode_audio(sample_generation_result)

    def test_decode_audio_real_download(self, sample_generation_result):  # pylint: disable=redefined-outer-name
        """ Test with real audio download using provided test data """
        client = DecodeClient()

        # This test downloads the actual audio file from the provided URL
        result = client.decode_audio(sample_generation_result)

        assert "waveform" in result
        assert "sample_rate" in result
        assert isinstance(result["waveform"], torch.Tensor)
        assert isinstance(result["sample_rate"], int)
        assert result["waveform"].dim() == 3  # batch, channels, samples

        # Verify the audio has reasonable properties
        waveform = result["waveform"]
        sample_rate = result["sample_rate"]

        # Should have batch dimension
        assert waveform.shape[0] == 1  # batch size = 1

        # Should have reasonable sample rate
        assert sample_rate > 0
        assert sample_rate in [22050, 44100, 48000]  # Common sample rates

        # Should have reasonable duration (based on the 128110ms duration in test data)
        expected_duration_samples = int(128.11 * sample_rate)  # Convert ms to samples
        actual_samples = waveform.shape[-1]

        # Allow some tolerance for different sample rates
        assert abs(actual_samples - expected_duration_samples) < sample_rate  # Within 1 second tolerance
