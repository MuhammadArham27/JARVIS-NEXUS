"""On-device camera processing; never enables a camera on its own.
Face matching is convenience-only, NOT authentication or identity proof.
"""
from __future__ import annotations

import base64

from backend.nexus_services import PHOTO_DIR


def _image(data_url: str):
    try:
        import cv2
        import numpy as np
    except ImportError as exc:
        raise RuntimeError('Install optional camera dependencies: opencv-contrib-python and numpy.') from exc
    if ',' in data_url:
        header, data_url = data_url.split(',', 1)
        if not header.startswith('data:image/'): raise ValueError('Expected a camera image.')
    payload = base64.b64decode(data_url, validate=True)
    if len(payload) > 3_000_000:
        raise ValueError('Camera image is too large.')
    img = cv2.imdecode(np.frombuffer(payload, dtype=np.uint8), cv2.IMREAD_COLOR)
    if img is None or img.shape[0] > 2400 or img.shape[1] > 2400:
        raise ValueError('Camera image could not be decoded.')
    return cv2, img


def _face(cv2, frame):
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
    boxes = cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5, minSize=(75,75))
    if len(boxes) != 1:
        raise ValueError('Show exactly one clearly visible front-facing face.')
    x,y,w,h = map(int,boxes[0])
    return cv2.resize(gray[y:y+h, x:x+w], (130,130))


def enroll(image: str) -> dict:
    cv2, frame = _image(image)
    face = _face(cv2,frame)
    PHOTO_DIR.mkdir(parents=True, exist_ok=True)
    files = sorted(PHOTO_DIR.glob('sample_*.png'))
    if len(files) >= 16:
        for f in files[:len(files)-15]: f.unlink()
    # Private grayscale crops only; no original camera frames retained.
    target = PHOTO_DIR / f'sample_{__import__("secrets").token_hex(8)}.png'
    if not cv2.imwrite(str(target), face): raise RuntimeError('Unable to save private face sample.')
    return {'ok':True, 'samples': len(list(PHOTO_DIR.glob('sample_*.png'))),
            'notice':'Convenience matching only; never use as a secure login.'}


def match(image: str) -> dict:
    cv2, frame = _image(image)
    target = _face(cv2,frame)
    images=[]
    for path in PHOTO_DIR.glob('sample_*.png'):
        gray = cv2.imread(str(path), cv2.IMREAD_GRAYSCALE)
        if gray is not None: images.append(gray)
    if len(images)<3:
        raise ValueError('Enroll at least three samples to use face matching.')
    try:
        classifier = cv2.face.LBPHFaceRecognizer_create()
    except AttributeError as exc:
        raise RuntimeError('Install opencv-contrib-python (not opencv-python) for LBPH.') from exc
    import numpy as np
    classifier.train(images,np.zeros(len(images), dtype=np.int32))
    label, distance = classifier.predict(target)
    # Heuristic score; false positives/negatives are possible.
    return {'ok':True, 'recognized': bool(label==0 and distance<63),
            'score':round(float(distance),1), 'secure_authentication':False}


def clear_faces() -> dict:
    count = 0
    for path in PHOTO_DIR.glob('sample_*.png'):
        path.unlink()
        count+=1
    return {'ok':True,'deleted':count}


def gesture(image: str) -> dict:
    cv2, frame = _image(image)
    try:
        import mediapipe as mp
    except ImportError as exc:
        raise RuntimeError('Gesture recognition needs the optional mediapipe package.') from exc
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

    if hasattr(mp, 'solutions'):
        with mp.solutions.hands.Hands(
            static_image_mode=True,
            max_num_hands=1,
            min_detection_confidence=.65,
        ) as hands:
            result = hands.process(rgb)

        if not result.multi_hand_landmarks:
            return {
                'ok': True,
                'gesture': 'none',
                'message': 'No hand detected.',
            }

        marks = result.multi_hand_landmarks[0].landmark
    else:
        from pathlib import Path

        model_path = (
            Path(__file__).resolve().parent.parent
            / 'models'
            / 'hand_landmarker.task'
        )

        if not model_path.is_file():
            raise RuntimeError('Hand Landmarker model is missing.')

        options = mp.tasks.vision.HandLandmarkerOptions(
            base_options=mp.tasks.BaseOptions(
                model_asset_path=str(model_path)
            ),
            running_mode=mp.tasks.vision.RunningMode.IMAGE,
            num_hands=1,
            min_hand_detection_confidence=.65,
            min_hand_presence_confidence=.65,
        )

        mp_image = mp.Image(
            image_format=mp.ImageFormat.SRGB,
            data=rgb,
        )

        with mp.tasks.vision.HandLandmarker.create_from_options(
            options
        ) as detector:
            result = detector.detect(mp_image)

        if not result.hand_landmarks:
            return {
                'ok': True,
                'gesture': 'none',
                'message': 'No hand detected.',
            }

        marks = result.hand_landmarks[0]
    # Finger tips and their middle joints (thumb intentionally excluded).
    fingers = sum(1 for tip,pip in ((8,6),(12,10),(16,14),(20,18)) if marks[tip].y<marks[pip].y)
    gesture_name = 'open_palm' if fingers>=4 else 'point' if fingers==1 else 'fist' if fingers==0 else 'other'
    return {'ok':True,'gesture':gesture_name,'finger_count':fingers,
            'message':'Gesture returned for optional UI control; no OS action executed.'}
