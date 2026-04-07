# Risk endpoint uses a tiny sklearn model for the assignment demo — not validated on real patient data.
from pathlib import Path
from typing import Any

import joblib
import numpy as np
from sklearn.linear_model import LogisticRegression

_MODEL_PATH = Path(__file__).resolve().parent.parent / "ml_artifacts" / "risk_model.joblib"


class MLService:
    def __init__(self) -> None:
        self._model: Any | None = None

    def _load_or_train(self) -> Any:
        if self._model is not None:
            return self._model
        _MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
        if _MODEL_PATH.exists():
            self._model = joblib.load(_MODEL_PATH)
            return self._model
        x = np.array([[0], [1], [2], [3], [4]], dtype=float)
        y = np.array([0, 0, 1, 1, 1], dtype=int)
        model = LogisticRegression(max_iter=200)
        model.fit(x, y.ravel())
        joblib.dump(model, _MODEL_PATH)
        self._model = model
        return self._model

    def predict_readmission_risk(self, feature_vector: list[float]) -> dict[str, Any]:
        model = self._load_or_train()
        arr = np.array([feature_vector], dtype=float)
        proba = model.predict_proba(arr)[0].tolist()
        label = int(model.predict(arr)[0])
        return {"label": label, "probabilities": proba, "model": "logistic_regression"}
