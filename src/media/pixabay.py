"""
Pixabay API client for stock videos and images.
"""

import os
from pathlib import Path
from typing import Any, Dict, List, Optional

import requests


class PixabayClient:
    """Client for Pixabay stock media API."""

    BASE_URL = "https://pixabay.com/api/"

    def __init__(
        self,
        api_key: Optional[str] = None,
        cache_dir: Optional[str] = None,
        **kwargs
    ):
        """
        Initialize Pixabay client.

        Args:
            api_key: Pixabay API key (or set PIXABAY_API_KEY env var)
            cache_dir: Directory to cache downloaded media
        """
        self.api_key = api_key or os.getenv("PIXABAY_API_KEY")
        if not self.api_key:
            raise ValueError(
                "Pixabay API key required. Set PIXABAY_API_KEY or pass api_key."
            )

        self.cache_dir = Path(cache_dir) if cache_dir else Path("./cache/pixabay")
        self.cache_dir.mkdir(parents=True, exist_ok=True)

    def search_videos(
        self,
        query: str,
        per_page: int = 10,
        page: int = 1,
        video_type: str = "all",
        category: Optional[str] = None,
        min_width: int = 0,
        min_height: int = 0,
        safesearch: bool = True,
        order: str = "popular",
    ) -> List[Dict[str, Any]]:
        """
        Search for videos.

        Args:
            query: Search query
            per_page: Number of results per page (max 200)
            page: Page number
            video_type: 'all', 'film', 'animation'
            category: Content category
            min_width: Minimum video width
            min_height: Minimum video height
            safesearch: Filter explicit content
            order: 'popular' or 'latest'

        Returns:
            List of video objects
        """
        url = f"{self.BASE_URL}videos/"

        params = {
            "key": self.api_key,
            "q": query,
            "per_page": min(per_page, 200),
            "page": page,
            "video_type": video_type,
            "safesearch": str(safesearch).lower(),
            "order": order,
        }

        if category:
            params["category"] = category
        if min_width:
            params["min_width"] = min_width
        if min_height:
            params["min_height"] = min_height

        response = requests.get(url, params=params)

        if response.status_code != 200:
            raise Exception(f"Pixabay API error: {response.status_code} - {response.text}")

        data = response.json()
        return data.get("hits", [])

    def search_images(
        self,
        query: str,
        per_page: int = 10,
        page: int = 1,
        image_type: str = "all",
        orientation: str = "all",
        category: Optional[str] = None,
        min_width: int = 0,
        min_height: int = 0,
        colors: Optional[str] = None,
        safesearch: bool = True,
        order: str = "popular",
    ) -> List[Dict[str, Any]]:
        """
        Search for images.

        Args:
            query: Search query
            per_page: Number of results per page (max 200)
            page: Page number
            image_type: 'all', 'photo', 'illustration', 'vector'
            orientation: 'all', 'horizontal', 'vertical'
            category: Content category
            min_width: Minimum image width
            min_height: Minimum image height
            colors: Color filter
            safesearch: Filter explicit content
            order: 'popular' or 'latest'

        Returns:
            List of image objects
        """
        url = self.BASE_URL

        params = {
            "key": self.api_key,
            "q": query,
            "per_page": min(per_page, 200),
            "page": page,
            "image_type": image_type,
            "orientation": orientation,
            "safesearch": str(safesearch).lower(),
            "order": order,
        }

        if category:
            params["category"] = category
        if min_width:
            params["min_width"] = min_width
        if min_height:
            params["min_height"] = min_height
        if colors:
            params["colors"] = colors

        response = requests.get(url, params=params)

        if response.status_code != 200:
            raise Exception(f"Pixabay API error: {response.status_code} - {response.text}")

        data = response.json()
        return data.get("hits", [])

    def download_video(
        self,
        video: Dict[str, Any],
        output_path: Optional[Path] = None,
        quality: str = "large",
    ) -> Path:
        """
        Download a video file.

        Args:
            video: Video object from search results
            output_path: Custom output path (optional)
            quality: 'large', 'medium', 'small', 'tiny'

        Returns:
            Path to downloaded video file
        """
        videos = video.get("videos", {})

        # Get URL for requested quality
        video_data = videos.get(quality) or videos.get("large") or videos.get("medium")

        if not video_data:
            raise Exception("No video URL found")

        video_url = video_data.get("url")

        if not video_url:
            raise Exception("No video URL found")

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
        response = requests.get(video_url, stream=True)

        if response.status_code != 200:
            raise Exception(f"Failed to download video: {response.status_code}")

        with open(output_path, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)

        return output_path

    def download_image(
        self,
        image: Dict[str, Any],
        output_path: Optional[Path] = None,
        size: str = "largeImageURL",
    ) -> Path:
        """
        Download an image file.

        Args:
            image: Image object from search results
            output_path: Custom output path (optional)
            size: 'largeImageURL', 'webformatURL', 'previewURL', 'fullHDURL', 'imageURL'

        Returns:
            Path to downloaded image file
        """
        # Get URL for requested size
        image_url = image.get(size) or image.get('largeImageURL') or image.get('webformatURL')

        if not image_url:
            raise Exception("No image URL found")

        # Determine output path
        if output_path is None:
            image_id = image.get('id', 'unknown')
            ext = image_url.split('?')[0].split('.')[-1] or 'jpg'
            output_path = self.cache_dir / f"image_{image_id}.{ext}"
        else:
            output_path = Path(output_path)

        output_path.parent.mkdir(parents=True, exist_ok=True)

        # Check cache
        if output_path.exists():
            return output_path

        # Download image
        response = requests.get(image_url, stream=True)

        if response.status_code != 200:
            raise Exception(f"Failed to download image: {response.status_code}")

        with open(output_path, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)

        return output_path

    def get_video_details(self, video_id: int) -> Dict[str, Any]:
        """Get details for a specific video."""
        url = f"{self.BASE_URL}videos/"

        params = {
            "key": self.api_key,
            "id": video_id,
        }

        response = requests.get(url, params=params)

        if response.status_code != 200:
            raise Exception(f"Failed to get video: {response.text}")

        data = response.json()
        hits = data.get("hits", [])

        if not hits:
            raise Exception(f"Video not found: {video_id}")

        return hits[0]

    def get_image_details(self, image_id: int) -> Dict[str, Any]:
        """Get details for a specific image."""
        params = {
            "key": self.api_key,
            "id": image_id,
        }

        response = requests.get(self.BASE_URL, params=params)

        if response.status_code != 200:
            raise Exception(f"Failed to get image: {response.text}")

        data = response.json()
        hits = data.get("hits", [])

        if not hits:
            raise Exception(f"Image not found: {image_id}")

        return hits[0]
