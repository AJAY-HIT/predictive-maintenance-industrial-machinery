"""Educational sensor simulator with a held-out group of fictional machines."""
from functools import lru_cache
from pathlib import Path

import numpy as np
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import confusion_matrix, roc_auc_score

app = FastAPI(title="Bearing Lab")


class Reading(BaseModel):
    vibration: float = Field(ge=0, le=12)
    temperature: float = Field(ge=20, le=120)
    load: float = Field(ge=0, le=100)
    hours: float = Field(ge=0, le=3000)
    threshold: float = Field(default=0.4, ge=0.05, le=0.95)


def generate(seed=42):
    rng = np.random.default_rng(seed)
    # 100 assets, 48 independent inspections per asset. Each asset has a small bias.
    asset = np.repeat(np.arange(100), 48)
    offset = rng.normal(0, 0.45, 100)[asset]
    hours = rng.uniform(0, 3000, len(asset))
    load = rng.uniform(5, 100, len(asset))
    vib = np.clip(0.7 + hours/750 + load/55 + offset + rng.normal(0, 1, len(asset)), 0, 12)
    temp = np.clip(35 + 0.42*load + 3*vib + rng.normal(0, 6, len(asset)), 20, 120)
    logit = -3.1 + 0.85*(vib-4) + 0.09*(temp-70) + 0.0007*(hours-1500) + offset
    fault = rng.binomial(1, 1/(1+np.exp(-logit)))
    return np.column_stack([vib, temp, load, hours]), fault, asset


@lru_cache(maxsize=1)
def trained():
    x, y, assets = generate()
    train = assets < 80
    model = RandomForestClassifier(n_estimators=100, min_samples_leaf=14, random_state=42)
    model.fit(x[train], y[train])
    scores = model.predict_proba(x[~train])[:, 1]
    return model, y[~train], scores


@app.post("/api/predict")
def predict(item: Reading):
    model, actual, scores = trained()
    features = [[item.vibration, item.temperature, item.load, item.hours]]
    score = float(model.predict_proba(features)[0, 1])
    tn, fp, fn, tp = map(int, confusion_matrix(actual, scores >= item.threshold, labels=[0, 1]).ravel())
    names = ["Vibration", "Temperature", "Load", "Hours since service"]
    return dict(score=score, alert=score >= item.threshold, threshold=item.threshold,
                evaluation=dict(tn=tn, tp=tp, fp=fp, fn=fn, auc=float(roc_auc_score(actual, scores)),
                                precision=tp/(tp+fp) if tp+fp else None, recall=tp/(tp+fn)),
                importance=dict(zip(names, model.feature_importances_.tolist())))


app.mount("/", StaticFiles(directory=Path(__file__).parent/"web", html=True), name="web")
