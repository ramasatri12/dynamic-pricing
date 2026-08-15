import lightgbm as lgb
import onnxmltools
from onnxmltools.convert.common.data_types import FloatTensorType

bst = lgb.Booster(model_file="backend/artifacts/lgbm_final_18fitur_split7030_weatherfix_v2.txt")
initial_type = [('float_input', FloatTensorType([None, 18]))]
onnx_model = onnxmltools.convert_lightgbm(bst, initial_types=initial_type)

with open("backend/artifacts/model_final.onnx", "wb") as f:
    f.write(onnx_model.SerializeToString())

print("✅ Konversi Sukses!")