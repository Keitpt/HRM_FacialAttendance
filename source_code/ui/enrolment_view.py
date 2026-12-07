"""
Face Enrolment View Module
--------------------------
Author: Phung Tuan Kiet (Phùng Tuấn Kiệt)
Student ID: 20232355
Course: Programming with Python (IIT3241) | Exam Code: CSPY01
Topic: Topic 29 - Development of Human Resource Management Software with Facial Recognition Attendance Tracking
Submission Packaging: PhungTuanKiet_20232355_pythonFinal.zip

Facilitates multi-sample face enrolment through live webcam capture
or external image import, validates single-face presence, and triggers LBPH model training.
"""

import os
import time
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from typing import Optional, Dict, Any
from PIL import Image, ImageTk
import cv2

import config
from database.repositories import EmployeeRepository
from services.face_service import FaceService


_CAPTURE_GUIDE_BOUNDS = (0.10, 0.08, 0.90, 0.92)
_MIN_FACE_WIDTH_RATIO = 0.14
_MIN_FACE_HEIGHT_RATIO = 0.18


def face_fits_capture_guide(
    face_bbox: tuple[int, int, int, int],
    frame_shape: tuple[int, ...],
    preview_size: tuple[int, int],
) -> bool:
    """Return whether a detected face is large enough and inside the visible guide."""
    frame_height, frame_width = frame_shape[:2]
    preview_width, preview_height = preview_size
    if frame_width <= 0 or frame_height <= 0 or preview_width <= 0 or preview_height <= 0:
        return False

    x, y, width, height = face_bbox
    scale_x = preview_width / frame_width
    scale_y = preview_height / frame_height
    left, top, right, bottom = _CAPTURE_GUIDE_BOUNDS

    return (
        width * scale_x >= preview_width * _MIN_FACE_WIDTH_RATIO
        and height * scale_y >= preview_height * _MIN_FACE_HEIGHT_RATIO
        and x * scale_x >= preview_width * left
        and y * scale_y >= preview_height * top
        and (x + width) * scale_x <= preview_width * right
        and (y + height) * scale_y <= preview_height * bottom
    )


def expand_profile_face_bbox(
    face_bbox: tuple[int, int, int, int],
    frame_shape: tuple[int, ...],
) -> tuple[int, int, int, int]:
    """Widen a side-profile detection to preserve facial context when cropping."""
    frame_height, frame_width = frame_shape[:2]
    x, y, width, height = face_bbox
    if frame_width <= 0 or frame_height <= 0 or width <= 0 or height <= 0:
        return face_bbox

    target_width = min(frame_width, max(width, round(height * 0.9)))
    left = x - (target_width - width) // 2
    left = max(0, min(left, frame_width - target_width))
    top = max(0, y - round(height * 0.04))
    bottom = min(frame_height, y + height + round(height * 0.04))
    return left, top, target_width, bottom - top


class FaceEnrolmentView(ttk.Frame):
    """View handling facial biometric data collection and model retraining."""

    def __init__(self, parent: tk.Widget, navigate_callback: Optional[callable] = None):
        super().__init__(parent)
        self.navigate_callback = navigate_callback

        self.emp_repo = EmployeeRepository()
        self.face_service = FaceService(self.emp_repo)

        # Video capture state
        self.cap: Optional[cv2.VideoCapture] = None
        self.is_camera_running = False
        self.is_capturing = False
        self.capture_count = 0
        self.target_samples = config.ENROLMENT_SAMPLE_COUNT
        self.pose_index = 0
        self.pose_sample_count = 0
        self.next_capture_time = 0.0
        self.pose_start_time = 0.0  # tracks when the current pose began (for timeout)
        self.sample_index_offset = 0
        self.current_emp: Optional[Dict[str, Any]] = None

        self._build_ui()
        self.refresh_employee_dropdown()

    def _build_ui(self) -> None:
        """Construct Enrolment View interface."""
        container = ttk.Frame(self, padding="20 15 20 15")
        container.pack(fill=tk.BOTH, expand=True)

        # 1. Header
        header_frame = ttk.Frame(container)
        header_frame.pack(fill=tk.X, pady=(0, 10))

        title_lbl = ttk.Label(header_frame, text="Facial Biometric Enrolment & Model Training", font=config.FONT_TITLE, foreground=config.COLOR_PRIMARY_DARK)
        title_lbl.pack(side=tk.LEFT)

        # 2. Employee Selection Card
        sel_frame = ttk.LabelFrame(container, text=" Step 1: Select Employee for Enrolment ", padding="12 10 12 10")
        sel_frame.pack(fill=tk.X, pady=(0, 12))

        ttk.Label(sel_frame, text="Employee Profile:", font=config.FONT_BODY_BOLD).pack(side=tk.LEFT, padx=(0, 10))
        self.cmb_employee = ttk.Combobox(sel_frame, width=50, state="readonly", font=config.FONT_BODY)
        self.cmb_employee.pack(side=tk.LEFT, padx=(0, 15))
        self.cmb_employee.bind("<<ComboboxSelected>>", self._on_employee_selected)

        self.lbl_emp_status = ttk.Label(sel_frame, text="Status: None selected", font=config.FONT_BODY, foreground=config.COLOR_TEXT_MUTED)
        self.lbl_emp_status.pack(side=tk.LEFT)

        # 3. Main Split View: Left (Camera / Gallery) | Right (Controls & Instructions)
        main_content = ttk.Frame(container)
        main_content.pack(fill=tk.BOTH, expand=True)

        # Left Column: Video / Image Canvas
        left_box = ttk.LabelFrame(main_content, text=" Biometric Capture Feed ", padding="10 10 10 10")
        left_box.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 12))

        self.canvas_width = 480
        self.canvas_height = 360
        self.video_canvas = tk.Canvas(left_box, width=self.canvas_width, height=self.canvas_height, bg="#1E293B", highlightthickness=0)
        self.video_canvas.pack(anchor=tk.CENTER, pady=(0, 8))

        # Progress bar for live capture
        self.prog_var = tk.DoubleVar(value=0.0)
        self.progress_bar = ttk.Progressbar(left_box, variable=self.prog_var, maximum=100)
        self.progress_bar.pack(fill=tk.X, pady=(0, 4))

        self.lbl_progress = ttk.Label(
            left_box,
            text=f"0/{self.target_samples} samples (0%)",
            font=config.FONT_SMALL,
            foreground=config.COLOR_TEXT_MUTED,
        )
        self.lbl_progress.pack(anchor=tk.CENTER)

        self.lbl_capture_status = ttk.Label(left_box, text="Camera is offline. Select employee and start webcam.", font=config.FONT_SMALL, foreground=config.COLOR_TEXT_MUTED)
        self.lbl_capture_status.pack(anchor=tk.CENTER)

        # Right Column: Controls & Training
        right_box = ttk.Frame(main_content)
        right_box.pack(side=tk.RIGHT, fill=tk.BOTH, ipadx=5)

        # Method A: Live Camera Enrolment
        cam_card = ttk.LabelFrame(right_box, text=" Method A: Live Webcam Multi-Angle Capture ", padding="12 10 12 10")
        cam_card.pack(fill=tk.X, pady=(0, 10))

        btn_cam_row = ttk.Frame(cam_card)
        btn_cam_row.pack(fill=tk.X, pady=(0, 8))

        self.btn_toggle_cam = ttk.Button(btn_cam_row, text="▶ Start Webcam", command=self.toggle_camera, width=18)
        self.btn_toggle_cam.pack(side=tk.LEFT, padx=(0, 6))

        self.btn_capture = ttk.Button(
            btn_cam_row,
            text="📸 Capture Guided Poses",
            command=self.start_sample_capture,
            state="disabled",
            width=22,
        )
        self.btn_capture.pack(side=tk.LEFT)

        next_pose = config.ENROLMENT_POSES[1] if len(config.ENROLMENT_POSES) > 1 else ""
        self.btn_next_pose = ttk.Button(
            cam_card,
            text=f"Next Pose: {next_pose}",
            command=self.advance_capture_pose,
            state="disabled",
        )
        self.btn_next_pose.pack(anchor=tk.W, pady=(0, 8))

        cam_tips = (
            "Instructions:\n"
            "1. Keep your face inside the guide and follow the prompts.\n"
            "2. Hold each pose until its samples are complete; use Next Pose when prompted.\n"
            f"3. {config.ENROLMENT_SAMPLES_PER_POSE} samples are collected per pose;\n"
            "   only centered, single-face frames are stored."
        )
        ttk.Label(cam_card, text=cam_tips, font=config.FONT_SMALL, foreground=config.COLOR_TEXT_MUTED, justify=tk.LEFT).pack(anchor=tk.W)

        # Method B: Import Static Portrait Images
        import_card = ttk.LabelFrame(right_box, text=" Method B: Import Consenting Portrait Images ", padding="12 10 12 10")
        import_card.pack(fill=tk.X, pady=(0, 10))

        btn_import = ttk.Button(import_card, text="📁 Select Portrait Image Files...", command=self.import_images_dialog, width=35)
        btn_import.pack(pady=(0, 6))

        ttk.Label(
            import_card,
            text="Supports PNG, JPG, JPEG files.\nAutomated face validation ensures single face per image.",
            font=config.FONT_SMALL,
            foreground=config.COLOR_TEXT_MUTED,
            justify=tk.LEFT,
        ).pack(anchor=tk.W)

        # Action: Train LBPH Model
        train_card = ttk.LabelFrame(right_box, text=" Step 2: Recognition Model Retraining ", padding="12 10 12 10")
        train_card.pack(fill=tk.X)

        self.btn_train = ttk.Button(train_card, text="⚙ Train / Re-train LBPH Model", command=self.train_recognition_model, width=35)
        self.btn_train.pack(pady=(0, 6))

        self.lbl_train_info = ttk.Label(
            train_card,
            text="Model Status: Initialized",
            font=config.FONT_SMALL,
            foreground=config.COLOR_TEXT_MUTED,
        )
        self.lbl_train_info.pack(anchor=tk.W)

    def refresh_employee_dropdown(self) -> None:
        """Populate active employees into combobox."""
        employees = self.emp_repo.get_all()
        self.emp_list = employees
        display_values = [
            f"{e['emp_code']} - {e['full_name']} ({e.get('dept_name', '')}) {'[✓ Enrolled]' if e.get('face_enrolled') else '[Pending]'}"
            for e in employees
        ]
        self.cmb_employee.configure(values=display_values)
        if display_values:
            self.cmb_employee.current(0)
            self._on_employee_selected(None)

    def select_employee_by_code(self, emp_code: str) -> bool:
        """Select an employee after the directory's add-and-enrol workflow."""
        for index, employee in enumerate(self.emp_list):
            if employee["emp_code"].upper() == emp_code.upper():
                self.cmb_employee.current(index)
                self._on_employee_selected(None)
                return True
        return False

    def _on_employee_selected(self, event) -> None:
        """Update selected employee record reference."""
        idx = self.cmb_employee.current()
        if idx >= 0 and idx < len(self.emp_list):
            self.current_emp = self.emp_list[idx]
            enrolled = self.current_emp.get("face_enrolled") == 1

            status_str = f"Selected: {self.current_emp['full_name']} | Face Status: {'✓ Enrolled' if enrolled else 'Pending Enrolment'}"
            status_color = config.COLOR_SUCCESS if enrolled else config.COLOR_WARNING
            self.lbl_emp_status.config(text=status_str, foreground=status_color)

    def toggle_camera(self) -> None:
        """Start or stop the webcam video loop."""
        if not self.is_camera_running:
            self.start_camera()
        else:
            self.stop_camera()

    def start_camera(self) -> None:
        """Initialize camera stream and launch frame pump."""
        try:
            self.cap = cv2.VideoCapture(config.DEFAULT_CAMERA_INDEX, cv2.CAP_DSHOW if os.name == "nt" else cv2.CAP_ANY)
            if not self.cap or not self.cap.isOpened():
                # Try default index
                self.cap = cv2.VideoCapture(config.DEFAULT_CAMERA_INDEX)

            if not self.cap.isOpened():
                messagebox.showwarning(
                    "Camera Unavailable",
                    "No physical webcam was detected on this device.\n\n"
                    "You can still enrol employees using 'Method B: Import Consenting Portrait Images'!\n"
                    "Choose image files containing the employee's face.",
                )
                return

            self.is_camera_running = True
            self.btn_toggle_cam.config(text="⏹ Stop Webcam")
            self.btn_capture.config(state="normal")
            self.lbl_capture_status.config(text="Camera live. Ready to capture face reference samples.")
            self._update_webcam_frame()

        except Exception as e:
            messagebox.showerror("Camera Error", f"Failed to initialize webcam:\n{str(e)}")
            self.stop_camera()

    def stop_camera(self) -> None:
        """Release webcam and clear canvas."""
        self.is_camera_running = False
        self.is_capturing = False
        self.cmb_employee.configure(state="readonly")
        self.btn_next_pose.config(state="disabled")
        self.btn_capture.config(state="disabled")
        if self.cap:
            try:
                self.cap.release()
            except Exception:
                pass
            self.cap = None

        self.btn_toggle_cam.config(text="▶ Start Webcam")
        self.btn_capture.config(state="disabled")
        self.lbl_capture_status.config(text="Camera stopped.")
        self.lbl_progress.config(text=f"0/{self.target_samples} samples (0%)")
        self.video_canvas.delete("all")
        self.prog_var.set(0.0)

    def _update_webcam_frame(self) -> None:
        """Read webcam frame, perform face detection, annotate, and render to Canvas."""
        if not self.is_camera_running or not self.cap:
            return

        ret, frame = self.cap.read()
        if ret and frame is not None:
            # Flip horizontally for natural mirror feel
            frame = cv2.flip(frame, 1)

            # Determine whether the current pose is an angled one (left/right)
            is_angled_pose = self.pose_index in config.ENROLMENT_ANGLED_POSE_INDEXES

            # Detect face — use profile cascade fallback for angled poses
            faces = self.face_service.detect_faces(
                frame, allow_profile=is_angled_pose
            )

            annotated = frame.copy()
            face_in_guide = False
            if len(faces) == 1:
                detected_bbox = faces[0]
                capture_bbox = (
                    expand_profile_face_bbox(detected_bbox, frame.shape)
                    if is_angled_pose
                    else detected_bbox
                )
                x, y, w, h = capture_bbox
                face_in_guide = face_fits_capture_guide(
                    capture_bbox,
                    frame.shape,
                    (self.canvas_width, self.canvas_height),
                )
                accept_for_capture = face_in_guide

                face_color = (70, 220, 100) if accept_for_capture else (0, 180, 255)
                cv2.rectangle(annotated, (x, y), (x + w, y + h), face_color, 2)
                face_status = (
                    "SIDE FACE READY" if is_angled_pose and accept_for_capture
                    else "FACE ALIGNED" if accept_for_capture
                    else "MOVE FACE INTO FRAME"
                )
                cv2.putText(annotated, face_status, (20, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.65, face_color, 2)

                # Capture sample if capture sequence is active
                if (
                    self.is_capturing
                    and self.current_emp
                    and accept_for_capture
                    and time.monotonic() >= self.next_capture_time
                ):
                    self.capture_count += 1
                    self.pose_sample_count += 1
                    aligned = self.face_service.extract_aligned_face(frame, capture_bbox)
                    try:
                        self.face_service.save_enrolled_sample(
                            self.current_emp["emp_code"],
                            aligned,
                            self.sample_index_offset + self.capture_count,
                        )
                    except OSError as exc:
                        self.is_capturing = False
                        self.cmb_employee.configure(state="readonly")
                        self.btn_capture.config(state="normal")
                        messagebox.showerror("Face Sample Save Error", str(exc))
                        self.lbl_capture_status.config(text="Could not save the face sample.")
                    else:
                        self.next_capture_time = (
                            time.monotonic() + config.ENROLMENT_CAPTURE_INTERVAL_MS / 1000
                        )

                        pct = (self.capture_count / self.target_samples) * 100.0
                        self.prog_var.set(pct)
                        self.lbl_progress.config(
                            text=f"{self.capture_count}/{self.target_samples} samples ({pct:.0f}%)"
                        )
                        self.lbl_capture_status.config(
                            text=(
                                f"Pose {self.pose_index + 1}/{len(config.ENROLMENT_POSES)}: "
                                f"{self.pose_sample_count}/{config.ENROLMENT_SAMPLES_PER_POSE} samples"
                            )
                        )

                        if self.pose_sample_count >= config.ENROLMENT_SAMPLES_PER_POSE:
                            self._finish_current_pose()

                elif self.is_capturing and not accept_for_capture:
                    self.lbl_capture_status.config(text="Center your face inside the guide to capture samples.")

            elif len(faces) > 1:
                for x, y, w, h in faces:
                    cv2.rectangle(annotated, (x, y), (x + w, y + h), (0, 165, 255), 2)
                cv2.putText(annotated, "WARNING: MULTIPLE FACES", (20, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 165, 255), 2)
            else:
                cv2.putText(annotated, "NO FACE DETECTED", (20, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)

            # Auto-timeout: if the pose has been running too long without
            # collecting enough samples, auto-advance to the next pose.
            if (
                self.is_capturing
                and len(faces) != 1
                and self.pose_start_time > 0
                and (time.monotonic() - self.pose_start_time)
                    >= config.ENROLMENT_POSE_TIMEOUT_SECONDS
            ):
                remaining = config.ENROLMENT_SAMPLES_PER_POSE - self.pose_sample_count
                if remaining > 0:
                    self.lbl_capture_status.config(
                        text=(
                            f"Pose timeout — skipped {remaining} sample(s). "
                            f"Got {self.pose_sample_count}/{config.ENROLMENT_SAMPLES_PER_POSE}."
                        )
                    )
                self._finish_current_pose()

            # Convert to RGB & resize to Canvas
            rgb = cv2.cvtColor(annotated, cv2.COLOR_BGR2RGB)
            pil_img = Image.fromarray(rgb).resize((self.canvas_width, self.canvas_height), Image.Resampling.BILINEAR)
            self.tk_frame_img = ImageTk.PhotoImage(image=pil_img)

            self.video_canvas.delete("all")
            self.video_canvas.create_image(0, 0, anchor=tk.NW, image=self.tk_frame_img)
            self._draw_capture_guide(
                (70, 220, 100) if face_in_guide else (0, 180, 255) if len(faces) == 1 else (235, 235, 235)
            )

        # Schedule next frame in 30ms (~33 FPS)
        if self.is_camera_running:
            self.after(30, self._update_webcam_frame)

    def _finish_current_pose(self) -> None:
        """Complete the current pose and either advance or finish the sequence."""
        self.is_capturing = False
        self.btn_capture.config(state="normal")
        if self.pose_index < len(config.ENROLMENT_POSES) - 1:
            next_pose = config.ENROLMENT_POSES[self.pose_index + 1]
            self.btn_next_pose.config(
                text=f"Next Pose: {next_pose}",
                state="normal",
            )
            self.lbl_capture_status.config(
                text=f"Pose captured. Next: {next_pose}."
            )
        else:
            self.btn_next_pose.config(state="disabled")
            self.cmb_employee.configure(state="readonly")
            total_captured = self.capture_count
            messagebox.showinfo(
                "Capture Completed",
                f"Successfully captured {total_captured} face samples "
                f"for {self.current_emp['full_name']}!\n\n"
                "Click 'Train / Re-train LBPH Model' to update recognition.",
            )
            self.lbl_capture_status.config(
                text=f"Completed {total_captured} samples. Ready for training."
            )

    def _draw_capture_guide(self, color: tuple[int, int, int]) -> None:
        """Draw corner markers over the live preview to show the valid capture area."""
        left, top, right, bottom = _CAPTURE_GUIDE_BOUNDS
        x1 = int(self.canvas_width * left)
        y1 = int(self.canvas_height * top)
        x2 = int(self.canvas_width * right)
        y2 = int(self.canvas_height * bottom)
        color_hex = "#{:02x}{:02x}{:02x}".format(color[2], color[1], color[0])
        marker = 24
        for x, y, horizontal, vertical in (
            (x1, y1, 1, 1),
            (x2, y1, -1, 1),
            (x1, y2, 1, -1),
            (x2, y2, -1, -1),
        ):
            self.video_canvas.create_line(
                x, y, x + horizontal * marker, y,
                fill=color_hex, width=3,
            )
            self.video_canvas.create_line(
                x, y, x, y + vertical * marker,
                fill=color_hex, width=3,
            )

    def start_sample_capture(self) -> None:
        """Start the guided forward, left, and right face capture sequence."""
        if not self.current_emp:
            messagebox.showwarning("Selection Required", "Please select an employee profile first.")
            return
        if not self.is_camera_running:
            messagebox.showwarning("Camera Required", "Start the webcam before capturing face samples.")
            return

        self.capture_count = 0
        self.pose_index = 0
        self.pose_sample_count = 0
        self.next_capture_time = time.monotonic()
        self.pose_start_time = time.monotonic()
        emp_folder = config.FACE_DATASET_DIR / self.current_emp["emp_code"]
        self.sample_index_offset = sum(
            1
            for path in emp_folder.iterdir()
            if path.is_file() and path.suffix.lower() in {".png", ".jpg", ".jpeg"}
        ) if emp_folder.exists() else 0
        self.prog_var.set(0.0)
        self.lbl_progress.config(text=f"0/{self.target_samples} samples (0%)")
        self.is_capturing = True
        self.cmb_employee.configure(state="disabled")
        self.btn_capture.config(state="disabled")
        if len(config.ENROLMENT_POSES) > 1:
            self.btn_next_pose.config(
                text=f"Next Pose: {config.ENROLMENT_POSES[1]}",
                state="disabled",
            )
        self.lbl_capture_status.config(
            text=f"Pose 1/{len(config.ENROLMENT_POSES)}: {config.ENROLMENT_POSES[0]}."
        )

    def advance_capture_pose(self) -> None:
        """Continue guided capture after the user has changed their head pose."""
        if self.pose_index >= len(config.ENROLMENT_POSES) - 1:
            return

        self.pose_index += 1
        self.pose_sample_count = 0
        self.next_capture_time = time.monotonic()
        self.pose_start_time = time.monotonic()
        self.is_capturing = True
        self.btn_capture.config(state="disabled")
        if self.pose_index + 1 < len(config.ENROLMENT_POSES):
            self.btn_next_pose.config(
                text=f"Next Pose: {config.ENROLMENT_POSES[self.pose_index + 1]}",
                state="disabled",
            )
        else:
            self.btn_next_pose.config(state="disabled")
        self.lbl_capture_status.config(
            text=(
                f"Pose {self.pose_index + 1}/{len(config.ENROLMENT_POSES)}: "
                f"{config.ENROLMENT_POSES[self.pose_index]}."
            )
        )

    def import_images_dialog(self) -> None:
        """Import portrait image files from disk, validate, and store for employee."""
        if not self.current_emp:
            messagebox.showwarning("Selection Required", "Please select an employee profile first.")
            return

        file_paths = filedialog.askopenfilenames(
            title=f"Select Portrait Images for {self.current_emp['full_name']}",
            filetypes=[("Image Files", "*.png *.jpg *.jpeg *.bmp"), ("All Files", "*.*")],
        )

        if not file_paths:
            return

        emp_code = self.current_emp["emp_code"]
        valid_count = 0
        rejected_count = 0

        # Existing sample count in directory
        emp_folder = config.FACE_DATASET_DIR / emp_code
        emp_folder.mkdir(parents=True, exist_ok=True)
        existing_samples = len(list(emp_folder.glob("*.png")) + list(emp_folder.glob("*.jpg")))

        for fp in file_paths:
            img = cv2.imread(fp)
            if img is None:
                rejected_count += 1
                continue

            valid, _, bbox = self.face_service.validate_single_face(img)
            if valid and bbox:
                valid_count += 1
                existing_samples += 1
                aligned = self.face_service.extract_aligned_face(img, bbox)
                self.face_service.save_enrolled_sample(emp_code, aligned, existing_samples)
            else:
                rejected_count += 1

        messagebox.showinfo(
            "Import Results",
            f"Image Import Complete for {self.current_emp['full_name']} ({emp_code}):\n\n"
            f"• Successfully Enrolled: {valid_count} valid face images\n"
            f"• Rejected: {rejected_count} images (No face or multiple faces detected)\n\n"
            f"Click 'Train / Re-train LBPH Model' to compile encodings into the model.",
        )
        self.lbl_capture_status.config(text=f"Imported {valid_count} face samples from disk.")

    def train_recognition_model(self) -> None:
        """Train OpenCV LBPH recognizer across all enrolled face samples."""
        self.lbl_train_info.config(text="Training in progress, please wait...")
        self.update_idletasks()

        success, message, stats = self.face_service.train_model()

        if success:
            messagebox.showinfo(
                "Training Successful",
                f"LBPH Facial Recognition Model successfully trained!\n\n"
                f"• Enrolled Employees: {stats.get('enrolled_employees', 0)}\n"
                f"• Total Face Samples: {stats.get('total_samples', 0)}\n\n"
                f"{message}",
            )
            self.lbl_train_info.config(text=f"Model: Trained ({stats.get('enrolled_employees', 0)} employees enrolled)")
            self.refresh_employee_dropdown()
        else:
            messagebox.showerror("Training Error", f"Model training failed:\n{message}")
            self.lbl_train_info.config(text="Model Status: Training Failed")

    def destroy(self) -> None:
        """Release camera hardware before widget destruction."""
        self.stop_camera()
        super().destroy()
