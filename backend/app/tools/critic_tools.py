"""
Critic tools: Fetches verified TMDb reviews and metadata for movies.
"""

from app.services.movie_service import get_movie_details_and_reviews


async def fetch_movie_reviews(movie_id: str) -> dict:
    """
    Fetch genuine audience/critic reviews and metadata for a movie from TMDb.

    Args:
        movie_id: The unique TMDb movie identifier.

    Returns:
        A dict containing:
          - title: Movie title
          - year: Release year
          - genres: List of genre names
          - vote_average: Average rating out of 10
          - vote_count: Total votes
          - runtime: Runtime in minutes
          - overview: Plot summary
          - reviews: List of reviews with author and content
    """
    return await get_movie_details_and_reviews(movie_id)
