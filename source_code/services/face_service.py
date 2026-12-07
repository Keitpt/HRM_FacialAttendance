"""
Computer Vision Facial Recognition Service
-------------------------------------------
Author: Phung Tuan Kiet (Phùng Tuấn Kiệt)
Student ID: 20232355
Course: Programming with Python (IIT3241) | Exam Code: CSPY01
Topic: Topic 29 - Development of Human Resource Management Software with Facial Recognition Attendance Tracking

Implements face detection using Haar Cascade Classifiers and face recognition
using the Local Binary Patterns Histograms (LBPH) recognizer from OpenCV.
"""

import os
import json
import logging
from typing import List, Tuple, Optional, Dict, Any
import cv2
import numpy as np

import config
from database.repositories import EmployeeRepository

logger = logging.getLogger(__name__)


class FaceService:
    """Core computer vision service for detection, enrollment, training, and recognition."""

    def __init__(self, emp_repo: Optional[EmployeeRepository] = None):
        self.emp_repo = emp_repo or EmployeeRepository()

        # 1. Initialize Haar Cascade — Frontal Face
        cascade_path = str(config.HAAR_CASCADE_PATH)
        if not os.path.exists(cascade_path):
            # Fallback to OpenCV built-in directory
            cascade_path = os.path.join(cv2.data.haarcascades, "haarcascade_frontalface_default.xml")

        self.face_cascade = cv2.CascadeClassifier(cascade_path)
        if self.face_cascade.empty():
            logger.error("Failed to load Haar Cascade from %s", cascade_path)

        # 1b. Initialize Haar Cascade — Profile Face (side-view detection)
        profile_cascade_path = str(config.HAAR_PROFILE_CASCADE_PATH)
        if not os.path.exists(profile_cascade_path):
            # Fallback to OpenCV built-in directory
            profile_cascade_path = os.path.join(
                cv2.data.haarcascades, "haarcascade_profileface.xml"
            )
        self.profile_cascade = cv2.CascadeClassifier(profile_cascade_path)
        if self.profile_cascade.empty():
            logger.warning(
                "Profile face cascade not available at %s; "
                "side-view detection will rely on relaxed frontal parameters.",
                profile_cascade_path,
            )

        # 2. Initialize LBPH Face Recognizer
        # Parameters:
        # radius=1: 8 sampling points around center pixel
        # neighbors=8: standard circular neighborhood
        # grid_x=8, grid_y=8: 64 spatial cells for local spatial histogram features
        self.recognizer = cv2.face.LBPHFaceRecognizer_create(
            radius=1,
            neighbors=8,
            grid_x=8,
            grid_y=8,
            threshold=float("inf"),  # Do not reject inside C++, evaluate in Python
        )

        # 3. Label Mappings
        self.label_to_code: Dict[int, str] = {}
        self.code_to_label: Dict[str, int] = {}
        self.is_trained: bool = False

        self.load_model()

    def load_model(self) -> bool:
        """Load trained LBPH model and label mapping from disk if available."""
        model_path = str(config.MODEL_PATH)
        if not os.path.exists(model_path) and os.path.exists(str(config.LEGACY_MODEL_PATH)):
            model_path = str(config.LEGACY_MODEL_PATH)

        label_path = str(config.LABEL_MAP_PATH)

        if os.path.exists(model_path) and os.path.exists(label_path):
            try:
                self.recognizer.read(model_path)
                with open(label_path, "r", encoding="utf-8") as f:
                    raw_map = json.load(f)
                    # Convert string keys from JSON back to integer labels
                    self.label_to_code = {int(k): v for k, v in raw_map.items()}
                    self.code_to_label = {v: int(k) for k, v in raw_map.items()}
                self.is_trained = True
                return True
            except Exception as e:
                logger.error("Error reading saved model: %s", e)
                self.is_trained = False
                return False
        self.is_trained = False
        return False

    def detect_faces(
        self,
        frame: np.ndarray,
        allow_profile: bool = False,
    ) -> List[Tuple[int, int, int, int]]:
        """
        Detect faces in a BGR or grayscale image frame using Haar Cascade.
        Returns list of bounding boxes as (x, y, w, h).
        Uses a robust multi-pass detection strategy for live webcams and digital portraits.

        When *allow_profile* is True the method falls back to the profile-face
        cascade and a relaxed frontal pass so that slightly-turned heads (left /
        right enrolment poses) can still be captured.
        """
        if frame is None or frame.size == 0:
            return []

        if len(frame.shape) == 3:
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        else:
            gray = frame

        # Pass 1: Standard scaleFactor (fast and strict)
        faces = self.face_cascade.detectMultiScale(
            gray,
            scaleFactor=1.1,
            minNeighbors=4,
            minSize=config.FACE_MIN_SIZE,
            flags=cv2.CASCADE_SCALE_IMAGE,
        )
        if len(faces) == 0:
            # Pass 2: Fine-step search (for synthetic/subtle contrast portraits)
            faces = self.face_cascade.detectMultiScale(
                gray,
                scaleFactor=1.05,
                minNeighbors=3,
                minSize=(50, 50),
                flags=cv2.CASCADE_SCALE_IMAGE,
            )

        if len(faces) == 0 and allow_profile:
            # Pass 3: Relaxed frontal with very low minNeighbors for slightly
            # angled faces that the strict passes miss.
            faces = self.face_cascade.detectMultiScale(
                gray,
                scaleFactor=1.05,
                minNeighbors=2,
                minSize=(40, 40),
                flags=cv2.CASCADE_SCALE_IMAGE,
            )

        if len(faces) == 0 and allow_profile and not self.profile_cascade.empty():
            # Pass 4: Profile cascade — detects left-facing profiles directly
            faces = self.profile_cascade.detectMultiScale(
                gray,
                scaleFactor=1.1,
                minNeighbors=3,
                minSize=(40, 40),
                flags=cv2.CASCADE_SCALE_IMAGE,
            )
            if len(faces) == 0:
                # Pass 5: Horizontally flip → detect right-facing profiles,
                # then mirror the bounding boxes back to the original frame.
                flipped = cv2.flip(gray, 1)
                faces_flipped = self.profile_cascade.detectMultiScale(
                    flipped,
                    scaleFactor=1.1,
                    minNeighbors=3,
                    minSize=(40, 40),
                    flags=cv2.CASCADE_SCALE_IMAGE,
                )
                if len(faces_flipped) > 0:
                    w_frame = gray.shape[1]
                    faces = [
                        (w_frame - x - w, y, w, h)
                        for x, y, w, h in faces_flipped
                    ]

        return [tuple(map(int, bbox)) for bbox in faces]

    def validate_single_face(self, frame: np.ndarray) -> Tuple[bool, str, Optional[Tuple[int, int, int, int]]]:
        """
        Enforce single-face presence constraint for high-integrity attendance and enrollment.
        
        Outcomes:
        - (False, "NO_FACE", None): No face detected
        - (False, "MULTIPLE_FACES", None): Multiple faces detected (security risk)
        - (True, "VALID_FACE", (x, y, w, h)): Exactly one face detected
        """
        faces = self.detect_faces(frame)
        if len(faces) == 0:
            return False, "NO_FACE", None
        elif len(faces) > 1:
            return False, "MULTIPLE_FACES", None
        else:
            return True, "VALID_FACE", faces[0]

    def extract_aligned_face(self, frame: np.ndarray, bbox: Tuple[int, int, int, int]) -> np.ndarray:
        """
        Crop, normalize, resize, and histogram-equalize a face region for LBPH feature extraction.
        Target dimensions: config.FACE_TARGET_SIZE (200x200).
        """
        x, y, w, h = bbox
        h_frame, w_frame = frame.shape[:2]

        # Add slight 5% padding around the face for better boundary capture
        pad_x = int(w * 0.05)
        pad_y = int(h * 0.05)
        x1 = max(0, x - pad_x)
        y1 = max(0, y - pad_y)
        x2 = min(w_frame, x + w + pad_x)
        y2 = min(h_frame, y + h + pad_y)

        face_roi = frame[y1:y2, x1:x2]

        if len(face_roi.shape) == 3:
            face_gray = cv2.cvtColor(face_roi, cv2.COLOR_BGR2GRAY)
        else:
            face_gray = face_roi

        # Resize to fixed target resolution (200x200)
        face_resized = cv2.resize(face_gray, config.FACE_TARGET_SIZE, interpolation=cv2.INTER_AREA)

        # Equalize lighting
        face_normalized = cv2.equalizeHist(face_resized)
        return face_normalized

    def save_enrolled_sample(self, emp_code: str, face_img: np.ndarray, index: int) -> str:
        """Persist a normalized face sample to data/face_dataset/<emp_code>/."""
        emp_folder = config.FACE_DATASET_DIR / emp_code.upper()
        emp_folder.mkdir(parents=True, exist_ok=True)
        filename = f"{emp_code.upper()}_sample_{index:03d}.png"
        save_path = emp_folder / filename
        if not cv2.imwrite(str(save_path), face_img):
            raise OSError(f"Could not save face sample to {save_path}")
        return str(save_path)

    def train_model(self) -> Tuple[bool, str, Dict[str, Any]]:
        """
        Train the LBPH recognizer across all enrolled face samples in data/face_dataset/.
        Saves XML model and JSON label mapping.
        """
        dataset_dir = config.FACE_DATASET_DIR
        if not dataset_dir.exists():
            return False, "Dataset directory does not exist.", {}

        faces: List[np.ndarray] = []
        labels: List[int] = []
        new_label_to_code: Dict[int, str] = {}
        new_code_to_label: Dict[str, int] = {}
        current_label = 1

        emp_dirs = sorted(d for d in dataset_dir.iterdir() if d.is_dir())
        if not emp_dirs:
            return False, "No enrolled employee face folders found. Enrol faces first.", {}

        sample_counts: Dict[str, int] = {}

        for emp_dir in emp_dirs:
            emp_code = emp_dir.name.upper()
            image_files = sorted(
                list(emp_dir.glob("*.jpg"))
                + list(emp_dir.glob("*.png"))
                + list(emp_dir.glob("*.jpeg"))
            )
            if not image_files:
                continue

            employee_faces: List[np.ndarray] = []
            for img_path in image_files:
                img = cv2.imread(str(img_path), cv2.IMREAD_GRAYSCALE)
                if img is None:
                    logger.warning("Skipping unreadable face sample: %s", img_path)
                    continue

                if img.shape != config.FACE_TARGET_SIZE:
                    resize_scale = min(1.0, 640 / max(img.shape))
                    detection_img = cv2.resize(
                        img,
                        None,
                        fx=resize_scale,
                        fy=resize_scale,
                        interpolation=cv2.INTER_AREA,
                    )
                    detected_faces = self.detect_faces(detection_img)
                    if len(detected_faces) != 1:
                        logger.warning(
                            "Skipping face sample %s: expected one detected face, found %s",
                            img_path,
                            len(detected_faces),
                        )
                        continue
                    bbox = tuple(round(value / resize_scale) for value in detected_faces[0])
                    img = self.extract_aligned_face(img, bbox)
                else:
                    img = cv2.equalizeHist(img)

                employee_faces.append(img)

            if not employee_faces:
                continue

            new_label_to_code[current_label] = emp_code
            new_code_to_label[emp_code] = current_label
            sample_counts[emp_code] = len(employee_faces)
            faces.extend(employee_faces)
            labels.extend([current_label] * len(employee_faces))

            current_label += 1

        if not faces:
            return False, "No valid face sample images found in dataset.", {}

        # Train OpenCV LBPH recognizer
        try:
            self.recognizer.train(faces, np.array(labels, dtype=np.int32))
            self.recognizer.write(str(config.MODEL_PATH))

            with open(str(config.LABEL_MAP_PATH), "w", encoding="utf-8") as f:
                json.dump(new_label_to_code, f, indent=2)

            self.label_to_code = new_label_to_code
            self.code_to_label = new_code_to_label
            self.is_trained = True

            # Mark employees as face_enrolled in database
            for emp_code in sample_counts.keys():
                emp = self.emp_repo.get_by_code(emp_code)
                if emp:
                    self.emp_repo.update_face_enrolled(emp["id"], True)

            stats = {
                "enrolled_employees": len(new_label_to_code),
                "total_samples": len(faces),
                "samples_per_employee": sample_counts,
            }
            return True, f"Model successfully trained with {len(faces)} samples across {len(new_label_to_code)} employees.", stats

        except Exception as e:
            logger.error("Training failed: %s", e)
            return False, f"Model training exception: {str(e)}", {}

    def predict_face(self, face_normalized: np.ndarray) -> Tuple[Optional[str], float, float, str]:
        """
        Predict identity from an aligned 200x200 grayscale face ROI.
        
        Returns:
            (emp_code, confidence_pct, raw_distance, outcome_status)
        """
        if not self.is_trained:
            return None, 0.0, 999.0, "MODEL_NOT_TRAINED"

        try:
            label, distance = self.recognizer.predict(face_normalized)
        except Exception as e:
            logger.error("Prediction failed: %s", e)
            return None, 0.0, 999.0, "PREDICTION_ERROR"

        # Convert LBPH distance to an operator-facing match score, not a probability.
        # Distance = 0 -> 100; distance >= DISTANCE_CEILING -> 0.
        confidence_pct = max(0.0, min(100.0, (1.0 - (distance / config.DISTANCE_CEILING)) * 100.0))

        # Check against rejection threshold (e.g. 75.0)
        if distance <= config.FACE_DISTANCE_THRESHOLD:
            emp_code = self.label_to_code.get(label)
            if emp_code:
                return emp_code, round(confidence_pct, 1), round(distance, 1), "SUCCESS"

        # Above threshold: distance too large, similarity too low -> Unknown face
        return None, round(confidence_pct, 1), round(distance, 1), "FAILED_UNKNOWN_FACE"

    def process_frame(self, frame: np.ndarray) -> Dict[str, Any]:
        """
        End-to-end computer vision recognition pipeline for a frame or image:
        1. Multi-face presence validation
        2. Normalization & alignment
        3. LBPH prediction
        4. Bounding box & annotation metadata
        """
        if frame is None or frame.size == 0:
            return {
                "status": "FAILED_NO_FACE",
                "failure_reason": "Empty or corrupted image frame.",
                "emp_code": None,
                "confidence": 0.0,
                "distance": 999.0,
                "bbox": None,
                "aligned_face": None,
            }

        faces = self.detect_faces(frame)

        if len(faces) == 0:
            return {
                "status": "FAILED_NO_FACE",
                "failure_reason": "No face detected in frame. Please face the camera directly in good lighting.",
                "emp_code": None,
                "confidence": 0.0,
                "distance": 999.0,
                "bbox": None,
                "aligned_face": None,
            }

        if len(faces) > 1:
            return {
                "status": "FAILED_MULTIPLE_FACES",
                "failure_reason": f"Multiple faces detected ({len(faces)}). Exactly one face is required for attendance.",
                "emp_code": None,
                "confidence": 0.0,
                "distance": 999.0,
                "bbox": faces[0],
                "aligned_face": None,
            }

        # Exactly 1 face
        bbox = faces[0]
        face_norm = self.extract_aligned_face(frame, bbox)

        if not self.is_trained:
            return {
                "status": "MODEL_NOT_TRAINED",
                "failure_reason": "Facial recognition model has not been trained yet. Please enrol faces first.",
                "emp_code": None,
                "confidence": 0.0,
                "distance": 999.0,
                "bbox": bbox,
                "aligned_face": face_norm,
            }

        emp_code, confidence, distance, outcome = self.predict_face(face_norm)

        failure_reason = ""
        if outcome == "FAILED_UNKNOWN_FACE":
            failure_reason = f"Face not recognized (Distance: {distance:.1f} > Threshold: {config.FACE_DISTANCE_THRESHOLD:.1f}, Match score: {confidence:.1f}%)."

        return {
            "status": outcome,
            "failure_reason": failure_reason,
            "emp_code": emp_code,
            "confidence": confidence,
            "distance": distance,
            "bbox": bbox,
            "aligned_face": face_norm,
        }
