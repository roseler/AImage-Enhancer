from __future__ import annotations
import torch
from PIL import Image
from pathlib import Path
from realesrgan import RealESRGANer, load_file_from_url
from realesrgan.archs.srvgg_arch import SRVGGNetCompact
from basicsr.archs.rrdbnet_arch import RRDBNet

_model_cache: dict[int, RealESRGANer] = {}
_device: torch.device | None = None
# Use absolute path for weights directory (relative to this file's location)
_weights_dir = Path(__file__).parent.parent.parent / "weights"
_weights_dir.mkdir(parents=True, exist_ok=True)

# Model URLs for downloading weights
MODEL_URLS = {
    4: "https://github.com/xinntao/Real-ESRGAN/releases/download/v0.1.0/RealESRGAN_x4plus.pth",
    2: "https://github.com/xinntao/Real-ESRGAN/releases/download/v0.2.1/RealESRGAN_x2plus.pth",
}


def _device_auto() -> torch.device:
    global _device
    if _device is None:
        _device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    return _device


def load_model(scale: int = 4) -> RealESRGANer:
    device = _device_auto()
    
    # RealESRGANer uses model names to download weights automatically
    # Model names: RealESRGAN_x4plus, RealESRGAN_x2plus, etc.
    if scale == 4:
        model_name = "RealESRGAN_x4plus"
        model_path = _weights_dir / f"{model_name}.pth"
    elif scale == 2:
        model_name = "RealESRGAN_x2plus"
        model_path = _weights_dir / f"{model_name}.pth"
    else:
        raise ValueError("Unsupported scale; choose 2 or 4")
    
    # Download weights if they don't exist
    if not model_path.exists():
        print(f"Downloading {model_name} weights (this may take a few minutes)...")
        model_url = MODEL_URLS[scale]
        downloaded_path = load_file_from_url(
            url=model_url,
            model_dir=str(_weights_dir),
            progress=True,
            file_name=model_path.name
        )
        print(f"Weights downloaded to: {downloaded_path}")
        # Update model_path to the actual downloaded path
        model_path = Path(downloaded_path)
    
    # Ensure model_path exists and is absolute
    if not model_path.exists():
        raise FileNotFoundError(f"Model weights not found at {model_path}")
    model_path = model_path.resolve()  # Make it absolute
    
    # Create the model architecture
    # RealESRGAN x4plus uses RRDBNet, x2plus uses SRVGGNetCompact
    if scale == 4:
        # RRDBNet for x4plus
        model_arch = RRDBNet(
            num_in_ch=3,
            num_out_ch=3,
            num_feat=64,
            num_block=23,
            num_grow_ch=32,
            scale=4
        )
    else:
        # SRVGGNetCompact for x2plus
        model_arch = SRVGGNetCompact(
            num_in_ch=3,
            num_out_ch=3,
            num_feat=64,
            num_conv=20,  # 20 for x2plus
            upscale=2,
            act_type='prelu'
        )
    
    # Verify model architecture was created
    if model_arch is None:
        raise ValueError(f"Failed to create model architecture for scale {scale}")
    
    # RealESRGANer needs the model architecture object
    # Note: model parameter must be the PyTorch model instance, not None
    # Use absolute path as string
    try:
        upsampler = RealESRGANer(
            scale=scale,
            model_path=str(model_path),
            model=model_arch,  # Pass the model architecture object
            tile=0,  # 0 for no tiling (process whole image at once)
            tile_pad=10,
            pre_pad=10,
            half=False,  # Use FP32 for CPU compatibility
            device=device
        )
    except Exception as e:
        raise RuntimeError(f"Failed to initialize RealESRGANer: {e}. Model arch type: {type(model_arch)}, Model path: {model_path}")
    
    _model_cache[scale] = upsampler
    return upsampler
    


def get_model(scale: int = 4) -> RealESRGANer:
    if scale in _model_cache:
        return _model_cache[scale]
    return load_model(scale)


def enhance(image: Image.Image, scale: int = 4) -> Image.Image:
    model = get_model(scale)
    # RealESRGANer expects numpy array, returns numpy array
    import numpy as np
    img_array = np.array(image)
    output, _ = model.enhance(img_array, outscale=scale)
    # Convert back to PIL Image
    return Image.fromarray(output)