"""DINOv2 Visual Feature Extraction Engine with Lazy Loading."""

from pathlib import Path
from threading import Lock
from typing import Optional, Union
import numpy as np
import torch

from app.core.config import settings


class DINOv2Engine:
    """Lazy-loaded singleton wrapper for frozen DINOv2 ViT-S/14 representation."""

    _load_lock = Lock()
    _instance = None
    _encoder = None
    _preprocessor = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(DINOv2Engine, cls).__new__(cls)
            cls._instance.dimension = settings.DINOV2_EMBEDDING_DIM
        return cls._instance

    def _ensure_loaded(self):
        with self._load_lock:
            if self._encoder is not None:
                return
            from src.representation.dinov2_encoder import DINOv2Encoder
            from src.representation.preprocessing import ScientificImagePreprocessor
            preprocessor = ScientificImagePreprocessor(
                image_size=(settings.IMAGE_TARGET_SIZE, settings.IMAGE_TARGET_SIZE)
            )
            encoder = DINOv2Encoder(model_name=settings.DINOV2_MODEL_NAME)
            self._preprocessor = preprocessor
            self._encoder = encoder

    def embed_image(self, image_path: Union[str, Path]) -> np.ndarray:
        """Extract L2-normalized 384-dimensional DINOv2 embedding from image file."""
        self._ensure_loaded()
        from src.ingestion.reader import ScientificImageReader
        arr, _ = ScientificImageReader.load_array(image_path)
        tensor, _ = self._preprocessor.preprocess_array(arr)
        batch = tensor.unsqueeze(0).to(self._encoder.device)
        features = self._encoder.extract_features(batch, normalize=True)
        vector = features[0]
        if vector.shape != (self.dimension,) or not np.isfinite(vector).all() or not np.any(vector):
            raise ValueError("Invalid DINOv2 embedding. Check model output before indexing.")
        return vector
