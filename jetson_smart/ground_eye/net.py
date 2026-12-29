"""The network: MobileNetV3-Large + LR-ASPP head (torchvision, about 3.2 million weights), four classes."""
import torch, torchvision
CLASSES = ["soft soil or sand", "grass", "stones or hard ground", "unknown"]
MEAN, STD = (0.485, 0.456, 0.406), (0.229, 0.224, 0.225)
def build(pretrained=True):
    w = torchvision.models.MobileNet_V3_Large_Weights.IMAGENET1K_V2 if pretrained else None
    return torchvision.models.segmentation.lraspp_mobilenet_v3_large(weights=None, weights_backbone=w, num_classes=4)
class Export(torch.nn.Module):
    def __init__(s, m): super().__init__(); s.m = m
    def forward(s, x): return s.m(x)["out"]
