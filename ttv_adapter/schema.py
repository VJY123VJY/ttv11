from pydantic import BaseModel, validator, ValidationError
from typing import Any, Union

class TTVRequest(BaseModel):
    request_id: str
    input_type: str  # 'lesson' | 'script' | 'narrative'
    input_data: Union[str, dict]
    style: str  # 'realistic' | 'anime' | 'artistic'
    speech_rate: float  # 0.5 | 1 | 2

    @validator('input_type')
    def validate_input_type(cls, v):
        if v not in {'lesson', 'script', 'narrative'}:
            raise ValueError('Invalid input_type. Must be: lesson | script | narrative')
        return v

    @validator('style')
    def validate_style(cls, v):
        if v not in {'realistic', 'anime', 'artistic'}:
            raise ValueError('Invalid style. Must be: realistic | anime | artistic')
        return v

    @validator('speech_rate')
    def validate_speech_rate(cls, v):
        if v not in {0.5, 1, 2}:
            raise ValueError('Invalid speech_rate. Must be: 0.5 | 1 | 2')
        return v

    @validator('input_data')
    def validate_input_data(cls, v):
        if not v:
            raise ValueError('input_data cannot be empty')
        return v

class TTVResponse(BaseModel):
    request_id: str
    status: str  # 'success' | 'failed'
    video_path: str = ''
    srt_path: str = ''
    metadata: dict = {}
    trace: dict = {}
