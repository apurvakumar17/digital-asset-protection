"""
Steganography Module

This module handles the core logic for hiding data (text or image) 
within another (host) image using the Least Significant Bit (LSB) technique.
"""

import cv2
import numpy as np
import os
from .utils import str_to_bin, bin_to_str

# Delimiter to know where the text ends
TEXT_DELIMITER = "#####"

def encode_text(host_image_path: str, secret_text: str, output_path: str) -> bool:
    """
    Encode a secret string (text) into a host image using 1-bit LSB.
    We append a delimiter to the secret text so the decoder knows when to stop extracting.
    """
    if not os.path.exists(host_image_path):
        raise FileNotFoundError(f"Host image not found: {host_image_path}")

    # Read image using OpenCV
    image = cv2.imread(host_image_path)
    if image is None:
        raise ValueError(f"Could not read the image: {host_image_path}")
    
    # Check max capacity
    # Each pixel has 3 channels (BGR). We can hide 1 bit per channel.
    max_bytes = image.shape[0] * image.shape[1] * 3 // 8
    
    # Append delimiter to the message
    secret_data = secret_text + TEXT_DELIMITER
    
    if len(secret_data) > max_bytes:
        raise ValueError(f"Insufficient image size! You need an image with at least {len(secret_data)} bytes of capacity.")

    # Convert secret text to binary
    binary_secret = str_to_bin(secret_data)
    data_len = len(binary_secret)
    
    # Flatten the image to 1D continuous array
    flat_image = image.reshape(-1)
    
    # Modify LSB of pixels
    # We use numpy bitwise operations for efficiency
    for i in range(data_len):
        bit = int(binary_secret[i])
        # Clear the least significant bit, then set it to the string's bit
        flat_image[i] = (flat_image[i] & 254) | bit
        
    # Reshape back to original dimensions
    encoded_image = flat_image.reshape(image.shape)
    
    # Note: ALWAYS save as PNG or another lossless format
    # Saving as JPG will destroy the LSBs due to lossy compression
    cv2.imwrite(output_path, encoded_image)
    return True

def decode_text(encoded_image_path: str) -> str:
    """
    Extract the hidden string (text) from an image.
    Stops extracting when it hits the TEXT_DELIMITER.
    """
    if not os.path.exists(encoded_image_path):
        raise FileNotFoundError(f"Encoded image not found: {encoded_image_path}")
        
    image = cv2.imread(encoded_image_path)
    if image is None:
        raise ValueError(f"Could not read the image: {encoded_image_path}")

    # Flatten image
    flat_image = image.reshape(-1)
    
    # Extract LSBs
    extracted_bits = flat_image & 1
    
    # Convert bits array to characters iteratively until delimiter is found
    # To save memory, we can yield characters or collect them
    binary_data = ""
    decoded_text = ""
    
    # Read bit by bit, 8 bits at a time
    for i in range(0, len(extracted_bits) - len(extracted_bits) % 8, 8):
        byte_bits = extracted_bits[i:i+8]
        char_bin = ''.join(map(str, byte_bits))
        char = chr(int(char_bin, 2))
        decoded_text += char
        
        # Check if latest extracted characters form the delimiter
        if decoded_text.endswith(TEXT_DELIMITER):
            # Return text without delimiter
            return decoded_text[:-len(TEXT_DELIMITER)]
            
    # If the delimiter was never found
    raise ValueError("No hidden data found or data is corrupted!")

def encode_image(host_image_path: str, secret_image_path: str, output_path: str) -> bool:
    """
    Encode a secret image into a host image.
    We use the 4 MSBs of the secret image to replace the 4 LSBs of the host image.
    """
    if not os.path.exists(host_image_path):
        raise FileNotFoundError("Host image not found.")
    if not os.path.exists(secret_image_path):
        raise FileNotFoundError("Secret image not found.")
        
    host_img = cv2.imread(host_image_path)
    secret_img = cv2.imread(secret_image_path)
    
    # Check if host image logic can fit secret image
    if host_img.shape[0] < secret_img.shape[0] or host_img.shape[1] < secret_img.shape[1]:
        # Resize secret image to fit the host (padding would be better, but resizing is simpler for proof of concept)
        # Warning: This alters the secret image.
        secret_img = cv2.resize(secret_img, (host_img.shape[1], host_img.shape[0]))
    
    # We must operate on the exact same size, so let's pad the secret image if it's smaller
    # Create a blank array of the same size as host
    padded_secret = np.zeros_like(host_img)
    padded_secret[:secret_img.shape[0], :secret_img.shape[1]] = secret_img
    
    # Host image gets its 4 LSBs zeroed
    # Hex 0xF0 = 11110000 in binary
    host_msb = host_img & 0xF0
    
    # Secret image gets its 4 MSBs shifted right by 4 spaces
    secret_msb = (padded_secret & 0xF0) >> 4
    
    # Combine the two
    stego_image = host_msb | secret_msb
    
    cv2.imwrite(output_path, stego_image)
    return True

def decode_image(encoded_image_path: str, output_secret_path: str) -> bool:
    """
    Extract the hidden image from an encoded host image.
    """
    if not os.path.exists(encoded_image_path):
        raise FileNotFoundError("Encoded image not found.")
        
    encoded_img = cv2.imread(encoded_image_path)
    
    # The secret image was hidden in the 4 LSBs of the encoded image.
    # Hex 0x0F = 00001111 in binary
    extracted_msb = encoded_img & 0x0F
    
    # Shift them left by 4 to restore the original highest bits
    secret_img_reconstructed = extracted_msb << 4
    
    cv2.imwrite(output_secret_path, secret_img_reconstructed)
    return True
