import lightgbm as lgb
import onnxruntime as ort
import numpy as np
import json

MODEL_PATH = "backend/artifacts/lgbm_final_18fitur_split7030_weatherfix_v2.txt"
ONNX_PATH = "backend/artifacts/model_final.onnx"
FEATURES_PATH = "backend/artifacts/features_final_18fitur.json"

with open(FEATURES_PATH, 'r') as f:
    features = json.load(f)

model = lgb.Booster(model_file=MODEL_PATH)
session = ort.InferenceSession(ONNX_PATH)
input_name = session.get_inputs()[0].name

np.random.seed(42)
X_test = np.random.rand(20, len(features)).astype(np.float32) * 10

pred_booster = model.predict(X_test)
pred_onnx = session.run(None, {input_name: X_test})[0].flatten()

selisih = np.abs(pred_booster - pred_onnx)
print(f"Selisih maksimum: {selisih.max():.8f}")
print(f"Selisih rata-rata: {selisih.mean():.8f}")
print(f"Identik (toleransi 1e-4)? {np.allclose(pred_booster, pred_onnx, atol=1e-4)}")