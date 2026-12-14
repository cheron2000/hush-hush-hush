from enum import StrEnum


class JobState(StrEnum):
    QUEUED = "QUEUED"
    SCRIPTING = "SCRIPTING"
    PLANNING = "PLANNING"
    ASSET_PREPARATION = "ASSET_PREPARATION"
    AUDIO_GENERATION = "AUDIO_GENERATION"
    SCENE_BUILDING = "SCENE_BUILDING"
    RENDERING = "RENDERING"
    COMPOSITING = "COMPOSITING"
    QUALITY_CHECK = "QUALITY_CHECK"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"


_ALLOWED: dict[JobState, set[JobState]] = {
    JobState.QUEUED: {JobState.SCRIPTING, JobState.FAILED},
    JobState.SCRIPTING: {JobState.PLANNING, JobState.FAILED},
    JobState.PLANNING: {JobState.ASSET_PREPARATION, JobState.FAILED},
    JobState.ASSET_PREPARATION: {JobState.AUDIO_GENERATION, JobState.FAILED},
    JobState.AUDIO_GENERATION: {JobState.SCENE_BUILDING, JobState.FAILED},
    JobState.SCENE_BUILDING: {JobState.RENDERING, JobState.FAILED},
    JobState.RENDERING: {JobState.COMPOSITING, JobState.FAILED},
    JobState.COMPOSITING: {JobState.QUALITY_CHECK, JobState.FAILED},
    JobState.QUALITY_CHECK: {JobState.COMPLETED, JobState.FAILED},
    JobState.COMPLETED: set(),
    JobState.FAILED: {JobState.QUEUED},
}


def transition(current: JobState, target: JobState) -> JobState:
    if target not in _ALLOWED[current]:
        raise ValueError(f"Invalid job transition: {current.value} -> {target.value}")
    return target
