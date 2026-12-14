"""Strict, versioned scene-plan contracts shared by the director and compiler."""
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid", allow_inf_nan=False)


class CharacterAction(StrictModel):
    action: Literal["walk", "point", "turn"]
    start_seconds: float = Field(ge=0, le=180)
    end_seconds: float = Field(gt=0, le=180)

    @model_validator(mode="after")
    def validate_interval(self):
        if self.end_seconds <= self.start_seconds:
            raise ValueError("Action end_seconds must be greater than start_seconds")
        return self


class CharacterPlan(StrictModel):
    character_id: str = Field(pattern=r"^[a-z][a-z0-9_-]{0,31}$")
    role: Literal["king", "guard"]
    position: tuple[float, float, float]
    actions: list[CharacterAction] = Field(default_factory=list, max_length=20)

    @model_validator(mode="after")
    def validate_position(self):
        if any(abs(coordinate) > 8 for coordinate in self.position):
            raise ValueError("Character coordinates must be within -8 and 8")
        return self


class ScenePlan(StrictModel):
    """Declarative scene instructions; this model never contains executable code."""

    schema_version: Literal["1.0"] = "1.0"
    title: str = Field(min_length=1, max_length=120)
    duration_seconds: int = Field(ge=5, le=180)
    fps: Literal[30] = 30
    resolution: tuple[int, int] = (720, 1280)
    environment: Literal["throne_room"] = "throne_room"
    camera_preset: Literal["wide", "medium", "close"] = "wide"
    lighting_preset: Literal["warm_torch"] = "warm_torch"
    characters: list[CharacterPlan] = Field(min_length=1, max_length=8)

    @model_validator(mode="after")
    def validate_scene(self):
        width, height = self.resolution
        if not (320 <= width <= 2160 and 320 <= height <= 3840):
            raise ValueError("Resolution must be between 320x320 and 2160x3840")
        ids = [character.character_id for character in self.characters]
        if len(ids) != len(set(ids)):
            raise ValueError("character_id values must be unique")
        for character in self.characters:
            for action in character.actions:
                if action.end_seconds > self.duration_seconds:
                    raise ValueError("Character action cannot exceed scene duration")
        return self
