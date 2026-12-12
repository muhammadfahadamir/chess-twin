import sys, numpy as np, torch
import onnxruntime as ort
from model import MoveNet

user = sys.argv[1]
model = MoveNet()
model.load_state_dict(torch.load(f"data/{user}_model.pt", map_location="cpu"))
model.eval()

dummy = torch.zeros(1, 16, 8, 8)
torch.onnx.export(model, dummy, "web/model.onnx",
                  input_names=["board"], output_names=["logits"],
                  dynamic_axes={"board": {0: "batch"}},
                  opset_version=17, dynamo=False)

# check: ONNX output must match PyTorch output
x = np.random.RandomState(0).randint(0, 2, (1, 16, 8, 8)).astype(np.float32)
out = ort.InferenceSession("web/model.onnx").run(None, {"board": x})[0]
with torch.no_grad():
    ref = model(torch.from_numpy(x)).numpy()
print("max difference:", float(np.abs(out - ref).max()))