
import io
from pathlib import Path

import cv2
import imagehash
import numpy as np

from PIL import Image, ImageOps


def load_image(source):
    """
    Accept a file path or image bytes.
    Return a normalized RGB image.
    """
    if isinstance(source, bytes):
        image = Image.open(io.BytesIO(source))
    else:
        image = Image.open(source)

    image = ImageOps.exif_transpose(image)
    image = image.convert("RGBA")

    # Place transparent logo pixels on a white background.
    background = Image.new("RGBA", image.size, "white")
    background.alpha_composite(image)

    return background.convert("RGB")


def calculate_phash(image):
    return imagehash.phash(image, hash_size=8)


def calculate_orb_score(image_a, image_b):
    """
    Compare local visual features using ORB.
    Returns a score from 0 to 1.
    """
    gray_a = cv2.cvtColor(
        np.array(image_a),
        cv2.COLOR_RGB2GRAY
    )

    gray_b = cv2.cvtColor(
        np.array(image_b),
        cv2.COLOR_RGB2GRAY
    )

    orb = cv2.ORB_create(nfeatures=800)

    keypoints_a, descriptors_a = orb.detectAndCompute(gray_a, None)
    keypoints_b, descriptors_b = orb.detectAndCompute(gray_b, None)

    if descriptors_a is None or descriptors_b is None:
        return 0.0

    if len(descriptors_a) < 2 or len(descriptors_b) < 2:
        return 0.0

    matcher = cv2.BFMatcher(cv2.NORM_HAMMING)

    matches = matcher.knnMatch(
        descriptors_a,
        descriptors_b,
        k=2
    )

    good_matches = []

    for pair in matches:
        if len(pair) == 2:
            first, second = pair

            if first.distance < 0.75 * second.distance:
                good_matches.append(first)

    denominator = max(
        min(len(keypoints_a), len(keypoints_b)),
        1
    )

    return min(len(good_matches) / denominator, 1.0)


def compare_images(uploaded_image, reference_image):
    """
    Combined visual similarity score.
    This is a heuristic, not a probability of counterfeiting.
    """
    uploaded = load_image(uploaded_image)
    reference = load_image(reference_image)

    uploaded_hash = calculate_phash(uploaded)
    reference_hash = calculate_phash(reference)

    hash_distance = uploaded_hash - reference_hash

    phash_score = 1.0 - (hash_distance / 64.0)

    orb_score = calculate_orb_score(
        uploaded,
        reference
    )

    combined_score = (
        0.65 * phash_score +
        0.35 * orb_score
    )

    return {
        "similarity_score": round(
            combined_score * 100, 2
        ),
        "perceptual_hash_score": round(
            phash_score * 100, 2
        ),
        "feature_match_score": round(
            orb_score * 100, 2
        )
    }
