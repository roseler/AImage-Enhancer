# Fixing Dependency Issues

## Issue 1: NumPy 2.x Compatibility

If you encounter the error:
```
A module that was compiled using NumPy 1.x cannot be run in NumPy 2.x
RuntimeError: Numpy is not available
```

**Solution:** Downgrade NumPy to version 1.x:
```bash
pip install "numpy<2.0.0"
```

## Issue 2: Torchvision Compatibility

If you encounter the error:
```
ModuleNotFoundError: No module named 'torchvision.transforms.functional_tensor'
```

This is a version compatibility issue. Follow these steps:

## Solution

### Step 1: Uninstall conflicting packages
```bash
pip uninstall torch torchvision basicsr realesrgan -y
```

### Step 2: Reinstall with compatible versions
```bash
# First, install NumPy 1.x (required for torch/basicsr/realesrgan)
pip install "numpy<2.0.0"

# Then install torch and torchvision
pip install torch==2.1.0+cpu torchvision==0.16.0+cpu --extra-index-url https://download.pytorch.org/whl/cpu

# Install basicsr and realesrgan
pip install basicsr==1.4.2
pip install realesrgan==0.3.0
```

Or simply reinstall from requirements.txt (which now includes numpy<2.0.0):
```bash
pip install -r requirements.txt
```

### Step 3: Verify installation
```bash
python -c "import torch; import torchvision; import basicsr; import realesrgan; print('All packages imported successfully!')"
```

## Alternative: Use GPU versions (if you have NVIDIA GPU)

If you have a GPU, use CUDA versions for better performance:

```bash
pip uninstall torch torchvision basicsr realesrgan -y
pip install torch==2.1.0+cu121 torchvision==0.16.0+cu121 --extra-index-url https://download.pytorch.org/whl/cu121
pip install basicsr==1.4.2
pip install realesrgan==0.3.0
```

## Why this happens

- `basicsr` and `realesrgan` were built for older versions of torch/torchvision
- Newer torchvision versions (0.24+) removed/renamed the `functional_tensor` module
- Using torch 2.1.0 and torchvision 0.16.0 ensures compatibility

## If issues persist

1. Make sure you're using Python 3.11 (check with `python --version`)
2. Create a fresh virtual environment:
   ```bash
   python -m venv .venv
   # Activate it
   pip install --upgrade pip
   pip install -r requirements.txt
   ```
3. Check for conflicting packages: `pip list | grep torch`

