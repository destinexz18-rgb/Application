"""Конвейер документального фильма: story_agent → script_agent → script_checker."""

from .pipeline import FilmPipeline, PipelineConfig

__all__ = ["FilmPipeline", "PipelineConfig"]
