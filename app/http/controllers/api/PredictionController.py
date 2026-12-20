import json
from functools import lru_cache
from os import fspath
from typing import Dict, List

from fastapi import APIRouter, Depends

from app.http.schemas import ImageItem, PredictionResult
from config.application import storage_path

router = APIRouter(tags=["prediction"])

net_h, net_w = 416, 416
obj_thresh, nms_thresh = 0.5, 0.45

model_compiled = {
    "model_1": fspath(storage_path.joinpath("model/yolo3_full_fault_1.h5")),
    "model_2": fspath(storage_path.joinpath("model/yolo3_full_fault_4.h5")),
    "model_3": fspath(storage_path.joinpath("model/yolo3_full_panel.h5")),
}

model_config = {
    "model_1": fspath(
        storage_path.joinpath("model/config/config_full_yolo_fault_1_infer.json")
    ),
    "model_2": fspath(
        storage_path.joinpath("model/config/config_full_yolo_fault_4_infer.json")
    ),
    "model_3": fspath(
        storage_path.joinpath("model/config/config_full_yolo_panel_infer.json")
    ),
}


@lru_cache(maxsize=1)
def get_models() -> Dict[str, object]:
    """
    Load the compiled models once per process.
    (Flask-RESTful created a new Resource, and reloaded every model, per request.)
    TensorFlow is imported here so the API and its tests can start without it.
    """
    from tensorflow.keras.models import load_model

    return {name: load_model(path) for name, path in model_compiled.items()}


def run_inference(collection: List[dict], models: Dict[str, object]) -> List[dict]:
    """
    Run the three models on every image and add the detected objects
    to each item of the collection.
    """
    from skimage import io
    from utils.utils import disconnected, get_yolo_boxes

    images = [io.imread(item["url"]) for item in collection]

    with open(model_config["model_1"]) as config_buffer:
        config_1 = json.load(config_buffer)
    with open(model_config["model_2"]) as config_buffer:
        config_2 = json.load(config_buffer)
    with open(model_config["model_3"]) as config_buffer:
        config_3 = json.load(config_buffer)

    labels_1 = config_1["model"]["labels"]
    labels_2 = config_2["model"]["labels"]
    labels_3 = config_3["model"]["labels"]

    boxes_p_1 = get_yolo_boxes(
        models["model_1"],
        images,
        net_h,
        net_w,
        config_1["model"]["anchors"],
        obj_thresh,
        nms_thresh,
    )

    boxes_p_2 = get_yolo_boxes(
        models["model_2"],
        images,
        net_h,
        net_w,
        config_2["model"]["anchors"],
        obj_thresh,
        nms_thresh,
    )

    boxes_p_3 = get_yolo_boxes(
        models["model_3"],
        images,
        net_h,
        net_w,
        config_3["model"]["anchors"],
        obj_thresh,
        nms_thresh,
    )

    boxes_p_1 = [
        [box for box in boxes_image if box.get_score() > obj_thresh]
        for boxes_image in boxes_p_1
    ]
    boxes_p_2 = [
        [box for box in boxes_image if box.get_score() > obj_thresh]
        for boxes_image in boxes_p_2
    ]
    boxes_p_3 = [
        [box for box in boxes_image if box.get_score() > obj_thresh]
        for boxes_image in boxes_p_3
    ]

    boxes_p_3 = [
        disconnected(image, boxes_image)
        for image, boxes_image in zip(images, boxes_p_3)
    ]

    for index, item in enumerate(collection):
        item["objects"] = list()

        for boxes in boxes_p_1[index]:
            item["objects"].append(
                {
                    "class": labels_1[boxes.label],
                    "label": "Soiling Fault",
                    "score": str(boxes.get_score()),
                    "xmax": boxes.xmax,
                    "xmin": boxes.xmin,
                    "ymax": boxes.ymax,
                    "ymin": boxes.ymin,
                }
            )

        for boxes in boxes_p_2[index]:
            item["objects"].append(
                {
                    "class": labels_2[boxes.label],
                    "score": str(boxes.get_score()),
                    "label": "Diode Fault",
                    "xmax": boxes.xmax,
                    "xmin": boxes.xmin,
                    "ymax": boxes.ymax,
                    "ymin": boxes.ymin,
                }
            )

        for boxes in boxes_p_3[index]:
            item["objects"].append(
                {
                    "class": labels_3[boxes.label],
                    "score": str(boxes.classes[0]),
                    "label": "Panel Disconnect",
                    "xmax": boxes.xmax,
                    "xmin": boxes.xmin,
                    "ymax": boxes.ymax,
                    "ymin": boxes.ymin,
                }
            )

    return collection


@router.post(
    "/prediction",
    response_model=List[PredictionResult],
    summary="Detect faults in photovoltaic panel images",
)
def prediction(
    items: List[ImageItem], models: Dict[str, object] = Depends(get_models)
) -> List[dict]:
    """
    Receives a list of images and returns each one with the detected
    soiling faults, diode faults and disconnected panels.

    Declared with `def` (not `async def`) because image download and model
    inference are blocking: FastAPI runs it in a worker thread so the event
    loop stays free for other requests.
    """
    collection = [item.model_dump() for item in items]

    return run_inference(collection, models)
