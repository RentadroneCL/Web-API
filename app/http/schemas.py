from typing import List

from pydantic import BaseModel, ConfigDict, Field


class ImageItem(BaseModel):
    """
    An image to analyse.
    Any extra keys sent by the client (e.g. "id") are kept and echoed back.
    """

    model_config = ConfigDict(extra="allow")

    url: str = Field(
        ...,
        description="URL or local path of the image to analyse.",
        examples=["https://example.com/solar-panel.jpg"],
    )


class DetectedObject(BaseModel):
    """A fault or panel detected in an image."""

    model_config = ConfigDict(populate_by_name=True)

    class_: str = Field(..., alias="class", description="Class name from the config.")
    label: str = Field(..., examples=["Soiling Fault"])
    score: str = Field(..., description="Detection confidence, as a string.")
    xmin: int
    xmax: int
    ymin: int
    ymax: int


class PredictionResult(ImageItem):
    """The submitted image item, with the detected objects added."""

    objects: List[DetectedObject] = []
