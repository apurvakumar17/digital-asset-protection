# Invisible Watermarking & Steganography Engine (IP Protection)

A complete Python-based tool to safely hide and extract digital watermarks (text or image) within host images, featuring AES-256 encryption, hashing for ownership verification, and multiple user interfaces.

## Features

- **Text Steganography**: Embed strings silently into the LSBs of images.
- **Image Steganography**: Hide a secret picture inside another.
- **Cryptography integration (AES-256)**: Optionally require a password to extract and read hidden metadata.
- **Full Metadata support**: Pack your author details, timestamps, and messages in an invisible bundle.
- **Dual Interface**:
  - Robust **Command-Line Interface (CLI)** for scripting and rapid use.
  - User-friendly **Graphical User Interface (GUI)** via Tkinter.

## Requirements

Ensure you have Python 3.8+ installed. Install the dependencies via pip:

```bash
pip install -r requirements.txt
```

## Usage: CLI

### 1. Encode Text

```bash
# Basic embed
python main.py cli encode-text -i sample.png -o out.png -m "My Secret IP"

# Embed with password and metadata
python main.py cli encode-text -i sample.png -o out.png -m "Confidential" -p "mysecurepass" -a "John Doe" -t "2023-10-01"
```

### 2. Decode Text

```bash
# Extract normally
python main.py cli decode-text -i out.png

# Extract with a password
python main.py cli decode-text -i out.png -p "mysecurepass"
```

### 3. Encode Image

```bash
python main.py cli encode-image -i host.png -s secret_small.png -o output_stego.png
```

### 4. Decode Image

```bash
python main.py cli decode-image -i output_stego.png -o recovered_secret.png
```

## Usage: GUI

Just run:
```bash
python main.py
```
Or explicitly:
```bash
python main.py gui
```
A Tkinter window will pop up allowing you to browse images, type messages, and handle everything visually!

## Testing

Run unit tests via `pytest`:
```bash
python -m pytest tests/test_stego.py -v
```

## How It Works

This engine primarily utilizes LSB (Least Significant Bit) manipulation.
- **Text Embedding**: Replaces the last bit of pixel channels so that changes remain completely unnoticeable to the naked eye. We also format hidden messages into JSON and append a delimiter `#####` to detect the end of data on retrieval. 
- **Image Embedding**: Replaces the 4 LSBs of the host image with the 4 MSBs (Most Significant Bits) of the secret image. Providing an optimal balance between visual quality loss and storage capacity.
- **Cryptography**: Using PBKDF2 for deriving strong keys, `cryptography` library secures the LSB payload with AES before it ever enters the image.
