""" File retrieval and saving functionality for Mureka generation results """

from __future__ import annotations

import json
import os
from typing import Dict, List

from .shared import GenerationResult, GenerationContent, DownloadClient


class RetrievalClient:
    """ Client for downloading and saving Mureka generation results """

    def save_generation_result(self, result: GenerationResult, base_path: str, prefix: str, file_format: str) -> List[GenerationContent]:
        """ Save generation result files and metadata to disk """
        # Create output directory with instance numbering
        output_dir = self._get_unique_output_dir(base_path, prefix, result.id)
        os.makedirs(output_dir, exist_ok=True)

        # Calculate subfolder relative to base_path
        subfolder = os.path.relpath(output_dir, base_path)

        # Track all saved files for UI output
        results: List[GenerationContent] = []

        # Extract URLs based on format
        urls_to_download = self._extract_urls_from_result(result, file_format)

        # Download files
        for filename, url in urls_to_download.items():
            output_path = os.path.join(output_dir, filename)
            self._download_file_with_retry(url, output_path)

            # Add to results for UI
            results.append(GenerationContent(
                filename=filename,
                subfolder=subfolder,
                type="output"
            ))

        # Save JSON metadata
        json_filename = f"{result.id}.json"
        json_path = os.path.join(output_dir, json_filename)

        # Save JSON metadata
        with open(json_path, 'w', encoding='utf-8') as f:
            json.dump(result.model_dump(), f, indent=2, ensure_ascii=False)

        # Add JSON file to results
        results.append(GenerationContent(
            filename=json_filename,
            subfolder=subfolder,
            type="output"
        ))

        return results

    def _get_unique_output_dir(self, base_path: str, prefix: str, result_id: str) -> str:
        """ Get unique output directory with instance numbering """
        base_folder_name = f"{prefix}_{result_id}"

        # Find all existing folders matching the pattern <prefix>_<id>_XXXXX
        # Handle nested directories in prefix (e.g., "audio/ComfyUI")
        search_dir = os.path.join(base_path, os.path.dirname(prefix)) if os.path.dirname(prefix) else base_path
        base_name = os.path.basename(prefix)
        folder_pattern = f"{base_name}_{result_id}_"

        highest_counter = 0
        if os.path.exists(search_dir):
            for entry in os.listdir(search_dir):
                full_path = os.path.join(search_dir, entry)
                if os.path.isdir(full_path) and entry.startswith(folder_pattern):
                    # Extract the counter suffix
                    suffix = entry[len(folder_pattern):]
                    if suffix.isdigit() and len(suffix) == 5:
                        counter = int(suffix)
                        highest_counter = max(highest_counter, counter)

        # Use the next counter
        next_counter = highest_counter + 1
        dir_name = f"{base_folder_name}_{next_counter:05d}"
        output_dir = os.path.join(base_path, dir_name)

        return output_dir

    def _extract_urls_from_result(self, result: GenerationResult, file_format: str) -> Dict[str, str]:
        """ Extract URLs to download based on format selection """
        urls = {}
        choice_data = result.choices[0].model_dump()

        fields_to_download = []
        if file_format == "mp3":
            fields_to_download = ['url']
        elif file_format == "flac":
            fields_to_download = ['flac_url']
        elif file_format == "all":
            # Spin through all fields, add ones that start with https://
            fields_to_download = [field for field, value in choice_data.items()
                                  if isinstance(value, str) and value.startswith("https://")]

        # Download the specified fields
        for field in fields_to_download:
            url = choice_data[field]
            # Extract filename from URL and replace everything before last dot with ID
            original_filename = self._extract_filename_from_url(url)
            if '.' in original_filename:
                filename = f"{result.id}.{original_filename.split('.')[-1]}"
            else:
                filename = result.id
            urls[filename] = url

        return urls

    def _extract_filename_from_url(self, url: str) -> str:
        """ Extract filename from URL """
        # Extract filename from the end of the URL
        clean_url = url.split('?')[0].split('#')[0]
        return clean_url.split('/')[-1]

    def _download_file_with_retry(self, url: str, output_path: str) -> None:
        """ Download file with exponential backoff retry logic """
        download_client = DownloadClient()
        content = download_client.download_file_with_retry(url)

        with open(output_path, 'wb') as f:
            f.write(content)


__all__ = [
    "RetrievalClient",
]
