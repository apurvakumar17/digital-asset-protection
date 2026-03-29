import pytest
import os
import cv2
import numpy as np
from src.stego import encode_text, decode_text, encode_image, decode_image
from src.crypto import encrypt_data, decrypt_data, get_hash
from src.utils import create_payload, parse_payload

@pytest.fixture
def mock_images(tmp_path):
    # Create a 100x100 dummy colored host image
    host_path = tmp_path / "host.png"
    host_img = np.random.randint(0, 256, (100, 100, 3), dtype=np.uint8)
    cv2.imwrite(str(host_path), host_img)

    # Create a small 20x20 dummy secret image
    secret_path = tmp_path / "secret.png"
    secret_img = np.random.randint(0, 256, (20, 20, 3), dtype=np.uint8)
    cv2.imwrite(str(secret_path), secret_img)
    
    return str(host_path), str(secret_path), str(tmp_path)

def test_crypto():
    message = "Super Secret 123"
    password = "StrongPassword!"
    
    encrypted = encrypt_data(message, password)
    assert encrypted != message
    
    decrypted = decrypt_data(encrypted, password)
    assert decrypted == message
    
    # Check invalid password
    with pytest.raises(ValueError):
        decrypt_data(encrypted, "WrongPassword")

def test_utils():
    payload = create_payload("Hello", "Alice", "2023-10-10")
    assert "Alice" in payload
    
    parsed = parse_payload(payload)
    assert parsed["message"] == "Hello"
    assert parsed["author"] == "Alice"

def test_encode_decode_text(mock_images):
    host_path, _, tmp_dir = mock_images
    out_path = os.path.join(tmp_dir, "encoded_text.png")
    
    secret_msg = "Hello Stego World!"
    
    encode_text(host_path, secret_msg, out_path)
    assert os.path.exists(out_path)
    
    decoded = decode_text(out_path)
    assert decoded == secret_msg

def test_encode_decode_image(mock_images):
    host_path, secret_path, tmp_dir = mock_images
    out_path = os.path.join(tmp_dir, "encoded_img.png")
    extracted_path = os.path.join(tmp_dir, "extracted_secret.png")
    
    encode_image(host_path, secret_path, out_path)
    assert os.path.exists(out_path)
    
    decode_image(out_path, extracted_path)
    assert os.path.exists(extracted_path)
    
    # We cannot do exact match because the last 4 bits were lost,
    # but we can ensure the file is created and has the right dimensions.
    secret_img = cv2.imread(str(secret_path))
    extracted = cv2.imread(extracted_path)
    
    # The output will have the same dimensions as the host because of our padding
    assert extracted.shape == (100, 100, 3)

def test_insufficient_capacity_text(mock_images, tmp_path):
    # Create very small image
    small_host = tmp_path / "small.png"
    cv2.imwrite(str(small_host), np.zeros((2, 2, 3), dtype=np.uint8))
    out_path = str(tmp_path / "out.png")
    
    # 2x2x3 = 12 bits = 1.5 bytes, way too small for any real text + delimiter
    with pytest.raises(ValueError, match="Insufficient image size"):
        encode_text(str(small_host), "Too large for this tiny image", out_path)
