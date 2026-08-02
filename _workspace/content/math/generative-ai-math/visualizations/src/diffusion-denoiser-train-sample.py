#!/usr/bin/env python3
"""Regenerate the v3.1 diffusion train/sample architecture asset."""
from _v31 import generate

if __name__ == "__main__":
    generate("diffusion-denoiser-train-sample")
