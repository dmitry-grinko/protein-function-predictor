from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from src.api.predict import predict_sequence


app = FastAPI(title="Protein Function Predictor API")


class PredictRequest(BaseModel):
    sequence: str


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/predict")
def predict(req: PredictRequest) -> dict:
    try:
        return predict_sequence(req.sequence)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
