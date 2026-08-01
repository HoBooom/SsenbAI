#!/usr/bin/env python3
"""Regenerate the registered v3.1 HTML asset; legacy renderer is in .v2-frames.py.bak."""
from _v31 import generate

if __name__ == "__main__":
    generate("diffusion-reverse-denoise-states")
