import requests
import os
import hashlib
from urllib.parse import urlparse

def get_file_hash(content):
    """
    Generate a SHA256 hash of the file content.
    - This helps us detect duplicate images, even if the filenames are different.
    """
    return hashlib.sha256(content).hexdigest()

def main():
    print("Welcome to the Ubuntu Image Fetcher")
    print("A tool for mindfully collecting images from the web\n")

    # Ask the user to enter multiple URLs separated by spaces
    # Example: https://example.com/image1.jpg https://example.com/image2.png
    urls = input("Enter image URLs (separated by spaces): ").split()

    # Create a folder to store downloaded images if it doesn’t exist
    os.makedirs("Fetched_Images", exist_ok=True)

    # Keep a set of hashes of already downloaded images
    # This helps prevent saving duplicate images
    downloaded_hashes = set()

    # Loop through each URL entered by the user
    for url in urls:
        try:
            print(f"\nFetching: {url}")

            # Send GET request to download the file
            # Timeout prevents the program from hanging forever
            response = requests.get(url, timeout=10)
            response.raise_for_status()  # Raises an error for bad responses (e.g., 404, 500)

            # --- Safety Checks with HTTP Headers ---

            # 1. Check that the file is an image
            content_type = response.headers.get("Content-Type", "")
            if not content_type.startswith("image/"):
                print("✗ Skipped: Not an image file")
                continue

            # 2. Check file size limit (optional safety)
            # Here we block files larger than 10 MB
            content_length = response.headers.get("Content-Length")
            if content_length and int(content_length) > 10 * 1024 * 1024:
                print("✗ Skipped: File too large (>10MB)")
                continue

            # --- Prevent Duplicates ---

            # Create a hash of the file content
            file_hash = get_file_hash(response.content)

            # If the hash already exists, it's a duplicate → skip
            if file_hash in downloaded_hashes:
                print("✗ Skipped: Duplicate image detected")
                continue

            # Otherwise, add this hash to our set of downloaded files
            downloaded_hashes.add(file_hash)

            # --- Save the Image File ---

            # Extract the filename from the URL
            parsed_url = urlparse(url)
            filename = os.path.basename(parsed_url.path) or "downloaded_image.jpg"

            # Build the full file path
            filepath = os.path.join("Fetched_Images", filename)

            # If a file with the same name already exists,
            # add a number (e.g., image_1.jpg) to avoid overwriting
            base, ext = os.path.splitext(filename)
            counter = 1
            while os.path.exists(filepath):
                filename = f"{base}_{counter}{ext}"
                filepath = os.path.join("Fetched_Images", filename)
                counter += 1

            # Save the image content into the file
            with open(filepath, 'wb') as f:
                f.write(response.content)

            print(f"✓ Successfully saved: {filename}")

        # Handle network-related errors (no internet, invalid URL, etc.)
        except requests.exceptions.RequestException as e:
            print(f"✗ Connection error: {e}")

        # Handle any other type of error
        except Exception as e:
            print(f"✗ An error occurred: {e}")

if __name__ == "__main__":
    main()
