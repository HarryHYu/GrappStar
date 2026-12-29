"""python export.py ground.pt ground_eye.onnx"""
import sys, torch
from net import build, Export
W, H = 448, 256
m = build(pretrained=False); m.load_state_dict(torch.load(sys.argv[1])); m.eval()
torch.onnx.export(Export(m), torch.zeros(1, 3, H, W), sys.argv[2], opset_version=13, input_names=["picture"], output_names=["logits"], dynamo=False)
