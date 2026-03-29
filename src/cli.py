import argparse
import sys
from .stego import encode_text, decode_text, encode_image, decode_image
from .crypto import encrypt_data, decrypt_data
from .utils import create_payload, parse_payload

def main():
    parser = argparse.ArgumentParser(description="Invisible Watermarking & Steganography Engine")
    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # Encode Text parser
    encode_text_parser = subparsers.add_parser("encode-text", help="Hide text inside an image")
    encode_text_parser.add_argument("-i", "--input", required=True, help="Path to host image (PNG recommended)")
    encode_text_parser.add_argument("-m", "--message", required=True, help="Secret message to hide")
    encode_text_parser.add_argument("-o", "--output", required=True, help="Path to save output output image")
    encode_text_parser.add_argument("-p", "--password", help="Password for AES encryption (optional)")
    encode_text_parser.add_argument("-a", "--author", default="", help="Author metadata")
    encode_text_parser.add_argument("-t", "--timestamp", default="", help="Timestamp metadata")

    # Decode Text parser
    decode_text_parser = subparsers.add_parser("decode-text", help="Extract text from an image")
    decode_text_parser.add_argument("-i", "--input", required=True, help="Path to encoded image")
    decode_text_parser.add_argument("-p", "--password", help="Password used during encryption (optional)")

    # Encode Image parser
    encode_img_parser = subparsers.add_parser("encode-image", help="Hide an image inside another image")
    encode_img_parser.add_argument("-i", "--input", required=True, help="Path to host image")
    encode_img_parser.add_argument("-s", "--secret", required=True, help="Path to secret image")
    encode_img_parser.add_argument("-o", "--output", required=True, help="Path to save output image")

    # Decode Image parser
    decode_img_parser = subparsers.add_parser("decode-image", help="Extract an image from a host image")
    decode_img_parser.add_argument("-i", "--input", required=True, help="Path to encoded image")
    decode_img_parser.add_argument("-o", "--output", required=True, help="Path to save extracted secret image")

    args = parser.parse_args()

    if args.command == "encode-text":
        print(f"[*] Encoding text into {args.input}...")
        payload = create_payload(args.message, args.author, args.timestamp)
        if args.password:
            payload = encrypt_data(payload, args.password)
        
        try:
            encode_text(args.input, payload, args.output)
            print(f"[+] Successfully encoded data into {args.output}")
        except Exception as e:
            print(f"[-] Error: {e}")

    elif args.command == "decode-text":
        print(f"[*] Decoding text from {args.input}...")
        try:
            raw_payload = decode_text(args.input)
            if args.password:
                raw_payload = decrypt_data(raw_payload, args.password)
            
            data = parse_payload(raw_payload)
            print("[+] Decoding complete!")
            print(f"Message: {data.get('message', raw_payload)}")
            if data.get('author'): print(f"Author: {data['author']}")
            if data.get('timestamp'): print(f"Timestamp: {data['timestamp']}")
        except Exception as e:
            print(f"[-] Error: {e}")

    elif args.command == "encode-image":
        print(f"[*] Encoding image {args.secret} into {args.input}...")
        try:
            encode_image(args.input, args.secret, args.output)
            print(f"[+] Successfully encoded image into {args.output}")
        except Exception as e:
            print(f"[-] Error: {e}")

    elif args.command == "decode-image":
        print(f"[*] Decoding image from {args.input}...")
        try:
            decode_image(args.input, args.output)
            print(f"[+] Successfully decoded image into {args.output}")
        except Exception as e:
            print(f"[-] Error: {e}")
            
    else:
        parser.print_help()

if __name__ == "__main__":
    main()
