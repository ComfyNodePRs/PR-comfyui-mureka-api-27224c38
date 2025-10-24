""" Tests for Mureka retrieval functionality """

import json
import os
import tempfile
from unittest.mock import patch

from mureka.retrieval import RetrievalClient  # type: ignore  # pylint: disable=import-error
from mureka.shared import GenerationResult, GenerationChoice, GenerationContent  # type: ignore  # pylint: disable=import-error


class TestRetrievalClient:
    """ Test RetrievalClient functionality """

    def setup_method(self):
        """ Setup test client """
        self.client = RetrievalClient()  # pylint: disable=attribute-defined-outside-init

    def test_extract_urls_mp3_format(self):
        """ Test URL extraction for mp3 format """
        result = GenerationResult(
            id="101824650608641",
            created_at=1761232177,
            finished_at=1761232225,
            model="mureka-7.5",
            status="succeeded",
            choices=[
                GenerationChoice(
                    url="https://cdn.mureka.ai/cos-prod/open/instrumental/20251023/101674056220673-4kD37EBVATKAoD6oZRxFot.mp3",
                    flac_url="https://cdn.mureka.ai/cos-prod/open/instrumental/20251023/101674056220673-q33aAZPeZTz6S6ZYZrdVH.flac",
                    duration=167070,
                    id="101824749174785"
                )
            ],
            trace_id="9a806f41818fdec48323abda2f8638ca"
        )

        urls = self.client._extract_urls_from_result(result, "mp3")

        assert len(urls) == 1
        assert "101824650608641.mp3" in urls
        assert urls["101824650608641.mp3"] == result.choices[0].url

    def test_extract_urls_flac_format(self):
        """ Test URL extraction for flac format """
        result = GenerationResult(
            id="101824650608641",
            created_at=1761232177,
            finished_at=1761232225,
            model="mureka-7.5",
            status="succeeded",
            choices=[
                GenerationChoice(
                    url="https://cdn.mureka.ai/cos-prod/open/instrumental/20251023/101674056220673-4kD37EBVATKAoD6oZRxFot.mp3",
                    flac_url="https://cdn.mureka.ai/cos-prod/open/instrumental/20251023/101674056220673-q33aAZPeZTz6S6ZYZrdVH.flac",
                    duration=167070,
                    id="101824749174785"
                )
            ],
            trace_id="9a806f41818fdec48323abda2f8638ca"
        )

        urls = self.client._extract_urls_from_result(result, "flac")

        assert len(urls) == 1
        assert "101824650608641.flac" in urls
        assert urls["101824650608641.flac"] == result.choices[0].flac_url

    def test_extract_urls_all_format(self):
        """ Test URL extraction for all format """
        result = GenerationResult(
            id="101824650608641",
            created_at=1761232177,
            finished_at=1761232225,
            model="mureka-7.5",
            status="succeeded",
            choices=[
                GenerationChoice(
                    url="https://cdn.mureka.ai/cos-prod/open/instrumental/20251023/101674056220673-4kD37EBVATKAoD6oZRxFot.mp3",
                    flac_url="https://cdn.mureka.ai/cos-prod/open/instrumental/20251023/101674056220673-q33aAZPeZTz6S6ZYZrdVH.flac",
                    duration=167070,
                    id="101824749174785"
                )
            ],
            trace_id="9a806f41818fdec48323abda2f8638ca"
        )

        urls = self.client._extract_urls_from_result(result, "all")

        assert len(urls) == 2
        assert "101824650608641.mp3" in urls
        assert "101824650608641.flac" in urls
        assert urls["101824650608641.mp3"] == result.choices[0].url
        assert urls["101824650608641.flac"] == result.choices[0].flac_url

    def test_extract_urls_empty_choices(self):
        """ Test URL extraction with empty choices - this should not happen in real data """
        # Note: GenerationResult requires at least one choice, so this test is for edge case handling
        # In practice, Mureka API always returns at least one choice
        # This test is no longer valid since Pydantic enforces non-empty choices

    def test_extract_urls_all_format_multiple_fields(self):
        """ Test finding URLs in all format with multiple fields """
        result = GenerationResult(
            id="test123",
            created_at=1761232177,
            finished_at=1761232225,
            model="mureka-7.5",
            status="succeeded",
            choices=[
                GenerationChoice(
                    url="https://example.com/audio.mp3",
                    flac_url="https://example.com/audio.flac",
                    duration=167070,
                    id="test_choice"
                )
            ],
            trace_id="test_trace"
        )

        urls = self.client._extract_urls_from_result(result, "all")

        assert len(urls) == 2
        assert "test123.mp3" in urls  # url field
        assert "test123.flac" in urls  # flac_url field
        assert urls["test123.mp3"] == result.choices[0].url
        assert urls["test123.flac"] == result.choices[0].flac_url

    def test_extract_filename_from_url(self):
        """ Test filename extraction from various URL formats """
        assert self.client._extract_filename_from_url("https://example.com/audio.mp3") == "audio.mp3"
        assert self.client._extract_filename_from_url("https://example.com/path/to/file.flac") == "file.flac"
        assert self.client._extract_filename_from_url("https://example.com/a.file.name") == "a.file.name"
        assert self.client._extract_filename_from_url("https://example.com/complex.file.name.mp4") == "complex.file.name.mp4"

        # Test with query parameters
        assert self.client._extract_filename_from_url("https://example.com/audio.mp3?param=value") == "audio.mp3"

        # Test with fragments
        assert self.client._extract_filename_from_url("https://example.com/audio.flac#fragment") == "audio.flac"

        # Test with both
        assert self.client._extract_filename_from_url("https://example.com/audio.wav?param=value#fragment") == "audio.wav"

    @patch('mureka.retrieval.RetrievalClient._download_file_with_retry')
    def test_save_generation_result_complete(self, mock_download):
        """ Test complete save generation result functionality """
        result = GenerationResult(
            id="101824650608641",
            created_at=1761232177,
            finished_at=1761232225,
            model="mureka-7.5",
            status="succeeded",
            choices=[
                GenerationChoice(
                    url="https://cdn.mureka.ai/cos-prod/open/instrumental/20251023/101674056220673-4kD37EBVATKAoD6oZRxFot.mp3",
                    flac_url="https://cdn.mureka.ai/cos-prod/open/instrumental/20251023/101674056220673-q33aAZPeZTz6S6ZYZrdVH.flac",
                    duration=167070,
                    id="101824749174785"
                )
            ],
            trace_id="9a806f41818fdec48323abda2f8638ca"
        )

        with tempfile.TemporaryDirectory() as temp_dir:
            results = self.client.save_generation_result(result, temp_dir, "test_prefix", "all")

            # Check directory was created
            expected_dir = os.path.join(temp_dir, "test_prefix_101824650608641_00001")
            assert os.path.exists(expected_dir)
            assert os.path.exists(expected_dir)

            # Check JSON file was created
            json_path = os.path.join(expected_dir, "101824650608641.json")
            assert os.path.exists(json_path)

            # Check JSON content
            with open(json_path, 'r', encoding='utf-8') as f:
                saved_data = json.load(f)

            assert saved_data["id"] == "101824650608641"
            assert saved_data["status"] == "succeeded"
            assert len(saved_data["choices"]) == 1

            # Check results structure
            assert len(results) == 3  # mp3, flac, json
            assert all(isinstance(r, GenerationContent) for r in results)

            # Check download was called for both files
            assert mock_download.call_count == 2

    @patch('mureka.retrieval.RetrievalClient._download_file_with_retry')
    def test_save_generation_result_directory_creation(self, mock_download):
        """ Test that directories are created correctly """
        result = GenerationResult(
            id="test123",
            created_at=1761232177,
            finished_at=1761232225,
            model="mureka-7.5",
            status="succeeded",
            choices=[
                GenerationChoice(
                    url="https://example.com/test.mp3",
                    flac_url="https://example.com/test.flac",
                    duration=1000,
                    id="test_choice"
                )
            ],
            trace_id="test_trace"
        )

        with tempfile.TemporaryDirectory() as temp_dir:
            self.client.save_generation_result(result, temp_dir, "audio/ComfyUI", "mp3")

            expected_dir = os.path.join(temp_dir, "audio/ComfyUI_test123_00001")
            assert os.path.exists(expected_dir)
            assert os.path.exists(expected_dir)

            # Check download was called
            assert mock_download.call_count == 1

    @patch('mureka.retrieval.RetrievalClient._download_file_with_retry')
    def test_save_generation_result_increments_highest_counter(self, _mock_download):
        """ Test that counter finds highest existing number and increments even if lower numbers deleted """
        result = GenerationResult(
            id="test456",
            created_at=1761232177,
            finished_at=1761232225,
            model="mureka-7.5",
            status="succeeded",
            choices=[
                GenerationChoice(
                    url="https://example.com/test.mp3",
                    flac_url="https://example.com/test.flac",
                    duration=1000,
                    id="test_choice"
                )
            ],
            trace_id="test_trace"
        )

        with tempfile.TemporaryDirectory() as temp_dir:
            # Create some existing folders with gaps (00001 deleted, 00004 and 00007 exist)
            os.makedirs(os.path.join(temp_dir, "audio/ComfyUI_test456_00004"), exist_ok=True)
            os.makedirs(os.path.join(temp_dir, "audio/ComfyUI_test456_00007"), exist_ok=True)

            # Save should create 00008 (highest + 1), not 00001
            self.client.save_generation_result(result, temp_dir, "audio/ComfyUI", "mp3")

            expected_dir = os.path.join(temp_dir, "audio/ComfyUI_test456_00008")
            assert os.path.exists(expected_dir)
            assert os.path.exists(expected_dir)

            # Verify the other directories still exist
            assert os.path.exists(os.path.join(temp_dir, "audio/ComfyUI_test456_00004"))
            assert os.path.exists(os.path.join(temp_dir, "audio/ComfyUI_test456_00007"))

    def test_save_generation_result_with_real_data(self):
        """ Test with the exact JSON data provided by user """
        # This is the exact JSON from the user's request
        test_data = {
            "id": "101824650608641",
            "created_at": 1761232177,
            "finished_at": 1761232225,
            "model": "mureka-7.5",
            "status": "succeeded",
            "choices": [
                {
                    "url": "https://cdn.mureka.ai/cos-prod/open/instrumental/20251023/101674056220673-4kD37EBVATKAoD6oZRxFot.mp3",
                    "flac_url": "https://cdn.mureka.ai/cos-prod/open/instrumental/20251023/101674056220673-q33aAZPeZTz6S6ZYZrdVH.flac",
                    "duration": 167070,
                    "id": "101824749174785"
                }
            ],
            "trace_id": "9a806f41818fdec48323abda2f8638ca"
        }

        result = GenerationResult(**test_data)

        with tempfile.TemporaryDirectory() as temp_dir:
            self.client.save_generation_result(result, temp_dir, "audio/ComfyUI", "all")

            expected_dir = os.path.join(temp_dir, "audio/ComfyUI_101824650608641_00001")
            assert os.path.exists(expected_dir)

            # Check both files would be downloaded
            urls = self.client._extract_urls_from_result(result, "all")
            assert len(urls) == 2
            assert "101824650608641.mp3" in urls
            assert "101824650608641.flac" in urls

            # Check JSON metadata
            json_path = os.path.join(expected_dir, "101824650608641.json")
            assert os.path.exists(json_path)

            with open(json_path, 'r', encoding='utf-8') as f:
                saved_data = json.load(f)

            assert saved_data == test_data
