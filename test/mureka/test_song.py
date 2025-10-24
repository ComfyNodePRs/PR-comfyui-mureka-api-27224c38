""" Tests for Mureka song client """

import time
from unittest.mock import Mock, patch

import pytest

from src.mureka.song import (  # type: ignore  # pylint: disable=import-error
    SongClient,
    MurekaSongGenerationFailedError,
    MurekaSongGenerationTimeoutError,
    MurekaSongGenerationCancelledError,
)
from src.mureka.shared import GenerationResult  # type: ignore  # pylint: disable=import-error


class TestSongClient:
    """ Test SongClient specific functionality """

    def test_invalid_api_key_real_call(self):
        """ Test that invalid API key raises appropriate error on generate request """
        client = SongClient(api_key="invalid_dummy_key")

        with pytest.raises(RuntimeError, match="Invalid Authentication"):
            client.generate_song(prompt="test prompt", lyrics="test lyrics", model="auto")

    @patch.object(SongClient, 'make_request')
    def test_generate_song_success(self, mock_make_request: Mock):
        """ Test successful song generation """
        mock_make_request.return_value = {"id": "test_task_123"}

        client = SongClient(api_key="test_key")
        task_id = client.generate_song(prompt="test prompt", lyrics="test lyrics", model="auto")

        assert task_id == "test_task_123"
        mock_make_request.assert_called_once_with(
            client.GENERATE_PATH, "POST", {"prompt": "test prompt", "lyrics": "test lyrics", "model": "auto", "n": 1}
        )

    @patch.object(SongClient, 'make_request')
    def test_generate_request_missing_task_id(self, mock_make_request: Mock):
        """ Test that missing id in response raises error """
        mock_make_request.return_value = {}  # Missing id

        client = SongClient(api_key="test_key")

        with pytest.raises(RuntimeError, match="Mureka generate response missing id"):
            client.generate_song(prompt="test prompt", lyrics="test lyrics", model="auto")

    @patch.object(SongClient, 'make_request')
    def test_check_task_status_completed(self, mock_make_request: Mock):
        """ Test successful task completion """
        mock_response = {
            "id": "101821817421825",
            "created_at": 1761230826,
            "finished_at": 1761230870,
            "model": "mureka-7.5",
            "status": "succeeded",
            "choices": [
                {
                    "url": "https://cdn.mureka.ai/cos-prod/open/song/20251023/101674056220673-G21cXTnmhcUtRyxKvWGEh3.mp3",
                    "flac_url": "https://cdn.mureka.ai/cos-prod/open/song/20251023/101674056220673-6taushKZQQzPxpUAXwc5T4.flac",
                    "duration": 170870,
                    "id": "101821907533825"
                }
            ],
            "trace_id": "bcba79c3ace3bcf1b8cf10f058b51731"
        }
        mock_make_request.return_value = mock_response

        client = SongClient(api_key="test_key")
        result = client.check_task_status("test_task_123")

        assert result is not None
        assert isinstance(result, GenerationResult)
        assert result.id == "101821817421825"
        assert result.status == "succeeded"
        assert len(result.choices) == 1
        assert result.choices[0].url == mock_response["choices"][0]["url"]

    @patch.object(SongClient, 'make_request')
    def test_check_task_status_failed(self, mock_make_request: Mock):
        """ Test that 'failed' status raises MurekaSongGenerationFailedError """
        mock_make_request.return_value = {"status": "failed"}

        client = SongClient(api_key="test_key")

        with pytest.raises(MurekaSongGenerationFailedError):
            client.check_task_status("test_task_123")

    @patch.object(SongClient, 'make_request')
    def test_check_task_status_cancelled(self, mock_make_request: Mock):
        """ Test that 'cancelled' status raises MurekaSongGenerationCancelledError """
        mock_make_request.return_value = {"status": "cancelled"}

        client = SongClient(api_key="test_key")

        with pytest.raises(MurekaSongGenerationCancelledError):
            client.check_task_status("test_task_123")

    @patch.object(SongClient, 'make_request')
    def test_check_task_status_timeouted(self, mock_make_request: Mock):
        """ Test that 'timeouted' status raises MurekaSongGenerationTimeoutError """
        mock_make_request.return_value = {"status": "timeouted"}

        client = SongClient(api_key="test_key")

        with pytest.raises(MurekaSongGenerationTimeoutError):
            client.check_task_status("test_task_123")

    @patch.object(SongClient, 'make_request')
    def test_check_task_status_processing(self, mock_make_request: Mock):
        """ Test that processing status returns None """
        mock_make_request.return_value = {"status": "processing"}

        client = SongClient(api_key="test_key")
        result = client.check_task_status("test_task_123")

        assert result is None

    @patch.object(SongClient, 'make_request')
    def test_check_task_status_missing_required_fields(self, mock_make_request: Mock):
        """ Test that missing required fields raises validation error """
        mock_make_request.return_value = {
            "status": "succeeded",
            "id": "test_id"
            # Missing required fields like choices, created_at, etc.
        }

        client = SongClient(api_key="test_key")

        with pytest.raises(Exception):  # Pydantic validation error
            client.check_task_status("test_task_123")

    @patch.object(SongClient, 'make_request')
    def test_check_task_status_invalid_response_data(self, mock_make_request: Mock):
        """ Test that invalid response data raises validation error """
        mock_make_request.return_value = {
            "id": "test_id",
            "created_at": 1761230826,
            "finished_at": 1761230870,
            "model": "mureka-7.5",
            "status": "succeeded",
            "choices": [
                {
                    "url": "invalid-url",  # Invalid URL format
                    "flac_url": "https://cdn.mureka.ai/audio.flac",
                    "duration": 170870,
                    "id": "101821907533825"
                }
            ],
            "trace_id": "bcba79c3ace3bcf1b8cf10f058b51731"
        }

        client = SongClient(api_key="test_key")

        with pytest.raises(Exception):  # Pydantic validation error for invalid URL
            client.check_task_status("test_task_123")

    @patch.object(SongClient, 'make_request')
    def test_generate_song_with_different_models(self, mock_make_request: Mock):
        """ Test song generation with different model options """
        mock_make_request.return_value = {"id": "test_task_123"}

        client = SongClient(api_key="test_key")

        # Test each model option
        models = ["auto", "mureka-6", "mureka-7.5", "mureka-o1"]
        for model in models:
            task_id = client.generate_song(prompt="test prompt", lyrics="test lyrics", model=model)
            assert task_id == "test_task_123"

            # Verify the correct payload was sent
            expected_payload = {"prompt": "test prompt", "lyrics": "test lyrics", "model": model, "n": 1}
            mock_make_request.assert_called_with(client.GENERATE_PATH, "POST", expected_payload)

    @patch.object(SongClient, 'make_request')
    def test_generate_song_with_empty_lyrics(self, mock_make_request: Mock):
        """ Test song generation with empty lyrics """
        mock_make_request.return_value = {"id": "test_task_123"}

        client = SongClient(api_key="test_key")
        task_id = client.generate_song(prompt="test prompt", lyrics="", model="auto")

        assert task_id == "test_task_123"
        mock_make_request.assert_called_once_with(
            client.GENERATE_PATH, "POST", {"prompt": "test prompt", "lyrics": "", "model": "auto", "n": 1}
        )

    @patch.object(SongClient, 'make_request')
    def test_generate_song_with_long_lyrics(self, mock_make_request: Mock):
        """ Test song generation with long lyrics """
        mock_make_request.return_value = {"id": "test_task_123"}

        long_lyrics = "This is a very long set of lyrics that goes on and on and on. " * 10

        client = SongClient(api_key="test_key")
        task_id = client.generate_song(prompt="test prompt", lyrics=long_lyrics, model="auto")

        assert task_id == "test_task_123"
        mock_make_request.assert_called_once_with(
            client.GENERATE_PATH, "POST", {"prompt": "test prompt", "lyrics": long_lyrics, "model": "auto", "n": 1}
        )


    @pytest.mark.skip(reason="Real call test, costs money - skip in regular test runs")
    def test_generate_and_poll_debug_integration(self, authentication):
        """ Debug integration test that makes real API calls to generate and poll song """
        client = SongClient(api_key=authentication["mureka"])

        task_id = client.generate_song(prompt="calm piano music", lyrics="This is a test song with lyrics", model="auto")

        poll_count = 0

        while True:
            poll_count += 1

            try:
                result = client.check_task_status(task_id)
                if result is not None:
                    break
                time.sleep(3)
            except Exception:  # pylint: disable=broad-except, try-except-raise
                raise
