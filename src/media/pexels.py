"""
Pexels API client for stock videos and images.
"""

import os
from pathlib import Path
from typing import Any, Dict, List, Optional
from urllib.parse import urljoin

import requests


class PexelsClient:
    """Client for Pexels stock media API."""

    BASE_URL = "https://api.pexels.com/"

    def __init__(
        self,
        api_key: Optional[str] = None,
        cache_dir: Optional[str] = None,
        **kwargs
    ):
        """
        Initialize Pexels client.

        Args:
            api_key: Pexels API key (or set PEXELS_API_KEY env var)
            cache_dir: Directory to cache downloaded media
        """
        self.api_key = api_key or os.getenv("PEXELS_API_KEY")
        if not self.api_key:
            raise ValueError(
                "Pexels API key required. Set PEXELS_API_KEY or pass api_key."
            )

        self.cache_dir = Path(cache_dir) if cache_dir else Path("./cache/pexels")
        self.cache_dir.mkdir(parents=True, exist_ok=True)

        self.headers = {
            "Authorization": self.api_key,
        }

    def search_videos(
        self,
        query: str,
        per_page: int = 10,
        page: int = 1,
        orientation: Optional[str] = None,
        size: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        """
        Search for videos.

        Args:
            query: Search query
            per_page: Number of results per page (max 80)
            page: Page number
            orientation: 'landscape', 'portrait', or 'square'
            size: 'large', 'medium', or 'small'

        Returns:
            List of video objects
        """
        url = urljoin(self.BASE_URL, "videos/search")

        params = {
            "query": query,
            "per_page": min(per_page, 80),
            "page": page,
        }

        if orientation:
            params["orientation"] = orientation
        if size:
            params["size"] = size

        response = requests.get(url, headers=self.headers, params=params)

        if response.status_code != 200:
            raise Exception(f"Pexels API error: {response.status_code} - {response.text}")

        data = response.json()
        return data.get("videos", [])

    def search_photos(
        self,
        query: str,
        per_page: int = 10,
        page: int = 1,
        orientation: Optional[str] = None,
        size: Optional[str] = None,
        color: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        """
        Search for photos.

        Args:
            query: Search query
            per_page: Number of results per page (max 80)
            page: Page number
            orientation: 'landscape', 'portrait', or 'square'
            size: 'large', 'medium', or 'small'
            color: Color filter

        Returns:
            List of photo objects
        """
        url = urljoin(self.BASE_URL, "v1/search")

        params = {
            "query": query,
            "per_page": min(per_page, 80),
            "page": page,
        }

        if orientation:
            params["orientation"] = orientation
        if size:
            params["size"] = size
        if color:
            params["color"] = color

        response = requests.get(url, headers=self.headers, params=params)

        if response.status_code != 200:
            raise Exception(f"Pexels API error: {response.status_code} - {response.text}")

        data = response.json()
        return data.get("photos", [])

    def get_video(self, video_id: int) -> Dict[str, Any]:
        """Get a specific video by ID."""
        url = urljoin(self.BASE_URL, f"videos/videos/{video_id}")

        response = requests.get(url, headers=self.headers)

        if response.status_code != 200:
            raise Exception(f"Failed to get video: {response.text}")

        return response.json()

    def get_photo(self, photo_id: int) -> Dict[str, Any]:
        """Get a specific photo by ID."""
        url = urljoin(self.BASE_URL, f"v1/photos/{photo_id}")

        response = requests.get(url, headers=self.headers)

        if response.status_code != 200:
            raise Exception(f"Failed to get photo: {response.text}")

        return response.json()

    def download_video(
        self,
        video: Dict[str, Any],
        output_path: Optional[Path] = None,
        quality: str = "hd",
    ) -> Path:
        """
        Download a video file.

        Args:
            video: Video object from search results
            output_path: Custom output path (optional)
            quality: 'hd', 'sd', or 'hls'

        Returns:
            Path to downloaded video file
        """
        # Find the appropriate video file
        video_files = video.get("video_files", [])

        # Sort by quality preference
        quality_order = {'hd': 0, 'sd': 1, 'hls': 2}
        video_files.sort(key=lambda x: quality_order.get(x.get('quality', 'sd'), 1))

        # Find matching quality
        video_file = None
        for vf in video_files:
            if vf.get('quality') == quality:
                video_file = vf
                break

        # Fallback to first available
        if not video_file and video_files:
            video_file = video_files[0]

        if not video_file:
            raise Exception("No video file found")

        # Determine output path
        if output_path is None:
            video_id = video.get('id', 'unknown')
            output_path = self.cache_dir / f"video_{video_id}.mp4"
        else:
            output_path = Path(output_path)

        output_path.parent.mkdir(parents=True, exist_ok=True)

        # Check cache
        if output_path.exists():
            return output_path

        # Download video
        video_url = video_file.get('link')
        response = requests.get(video_url, stream=True)

        if response.status_code != 200:
            raise Exception(f"Failed to download video: {response.status_code}")

        with open(output_path, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)

        return output_path

    def download_photo(
        self,
        photo: Dict[str, Any],
        output_path: Optional[Path] = None,
        size: str = "large",
    ) -> Path:
        """
        Download a photo file.

        Args:
            photo: Photo object from search results
            output_path: Custom output path (optional)
            size: 'original', 'large2x', 'large', 'medium', 'small', 'portrait', 'landscape', 'tiny'

        Returns:
            Path to downloaded photo file
        """
        src = photo.get('src', {})

        # Get URL for requested size
        photo_url = src.get(size) or src.get('large') or src.get('original')

        if not photo_url:
            raise Exception("No photo URL found")

        # Determine output path
        if output_path is None:
            photo_id = photo.get('id', 'unknown')
            ext = photo_url.split('?')[0].split('.')[-1] or 'jpg'
            output_path = self.cache_dir / f"photo_{photo_id}.{ext}"
        else:
            output_path = Path(output_path)

        output_path.parent.mkdir(parents=True, exist_ok=True)

        # Check cache
        if output_path.exists():
            return output_path

        # Download photo
        response = requests.get(photo_url, stream=True)

        if response.status_code != 200:
            raise Exception(f"Failed to download photo: {response.status_code}")

        with open(output_path, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)

        return output_path

    def get_popular_videos(self, per_page: int = 10, page: int = 1) -> List[Dict[str, Any]]:
        """Get popular videos."""
        url = urljoin(self.BASE_URL, "videos/popular")

        params = {
            "per_page": min(per_page, 80),
            "page": page,
        }

        response = requests.get(url, headers=self.headers, params=params)

        if response.status_code != 200:
            raise Exception(f"Pexels API error: {response.text}")

        data = response.json()
        return data.get("videos", [])
