"""
One-Click Automated PyInstaller Build & Packaging Script
--------------------------------------------------------
Author: Phung Tuan Kiet (Phùng Tuấn Kiệt)
Student ID: 20232355
Course: Programming with Python (IIT3241) | Exam Code: CSPY01
Topic: Topic 29 - Development of Human Resource Management Software with Facial Recognition Attendance Tracking
Submission Packaging: PhungTuanKiet_20232355_pythonFinal.zip

This script:
1. Initializes the owner profile and demo employee records, then trains from face data.
2. Builds a standalone Windows executable in a temporary build directory.
3. Includes OpenCV's loader configuration and leaves persistent data in the project.
4. Copies one easy-to-find EXE to the project root.
"""

import sys
import shutil
import tempfile
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent
BUILD_DIR = PROJECT_ROOT / "build"
STAGING_DIST_DIR = BUILD_DIR / "standalone_dist"
STAGING_WORK_DIR = BUILD_DIR / "standalone_work"
STAGING_SPEC_DIR = BUILD_DIR / "standalone_spec"
STAGED_EXE_PATH = STAGING_DIST_DIR / "HRM_FacialAttendance.exe"
PROJECT_EXE_PATH = PROJECT_ROOT / "HRM_FacialAttendance.exe"


def step_1_seed_data():
    """Prepare the database and train from the user's existing face samples."""
    print("\n" + "=" * 75)
    print("[STEP 1/4] INITIALIZING DATABASE & TRAINING BIOMETRIC MODEL...")
    print("=" * 75)
    if str(PROJECT_ROOT) not in sys.path:
        sys.path.insert(0, str(PROJECT_ROOT))

    import seed_data
    seed_data.seed_database_and_faces()
    print("[OK] Step 1 Complete: Database and model ready.")


def step_2_build_pyinstaller():
    """Build and stage a single-file executable with the OpenCV loader assets."""
    print("\n" + "=" * 75)
    print("[STEP 2/4] COMPILING STANDALONE WINDOWS EXECUTABLE WITH PYINSTALLER...")
    print("=" * 75)

    import PyInstaller.__main__
    import cv2
    from PIL import Image

    cascade_xml = PROJECT_ROOT / "data" / "haarcascade_frontalface_default.xml"
    add_data_arg = f"{cascade_xml};data"
    icon_path = PROJECT_ROOT / "icon.png"
    favicon_path = PROJECT_ROOT / "favicon.png"
    missing_icons = [path.name for path in (icon_path, favicon_path) if not path.is_file()]
    if missing_icons:
        raise FileNotFoundError(
            f"Application icon assets are missing: {', '.join(missing_icons)}"
        )

    cv2_package_dir = Path(cv2.__file__).resolve().parent
    cv2_config_files = (
        cv2_package_dir / "config.py",
        cv2_package_dir / "config-3.py",
        cv2_package_dir / "load_config_py3.py",
    )
    missing_configs = [path.name for path in cv2_config_files if not path.is_file()]
    if missing_configs:
        raise FileNotFoundError(
            f"OpenCV installation is missing loader files: {', '.join(missing_configs)}"
        )

    with tempfile.TemporaryDirectory(prefix="hrm-icon-") as temp_dir:
        windows_icon = Path(temp_dir) / "HRM_FacialAttendance.ico"
        with Image.open(favicon_path) as source:
            source.convert("RGBA").save(windows_icon, format="ICO", sizes=[(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])

        pyinstaller_args = [
            str(PROJECT_ROOT / "main.py"),
            "--name=HRM_FacialAttendance",
            "--onefile",
            "--windowed",
            "--clean",
            "--noconfirm",
            f"--icon={windows_icon}",
            f"--add-data={add_data_arg}",
            f"--add-data={icon_path};.",
            f"--add-data={favicon_path};.",
            "--hidden-import=cv2",
            "--hidden-import=PIL",
            "--hidden-import=PIL.ImageTk",
            "--hidden-import=sqlite3",
            "--hidden-import=tkinter",
            "--hidden-import=tkinter.ttk",
            "--hidden-import=tkinter.messagebox",
            "--hidden-import=tkinter.filedialog",
            "--collect-all=cv2",
            *(f"--add-data={path};cv2" for path in cv2_config_files),
            f"--distpath={STAGING_DIST_DIR}",
            f"--workpath={STAGING_WORK_DIR}",
            f"--specpath={STAGING_SPEC_DIR}",
        ]

        print("Running PyInstaller with arguments:")
        for arg in pyinstaller_args:
            print(f"  {arg}")

        PyInstaller.__main__.run(pyinstaller_args)
    if not STAGED_EXE_PATH.is_file():
        raise FileNotFoundError(f"PyInstaller did not create the expected executable: {STAGED_EXE_PATH}")

    shutil.copy2(STAGED_EXE_PATH, PROJECT_EXE_PATH)

    print("\n[OK] Step 2 Complete: Standalone executable built and copied.")
    print(f"[OK] EXE location: {PROJECT_EXE_PATH}")


def step_3_validate_runtime_data():
    """Ensure the project-local runtime data needed by the standalone EXE exists."""
    print("\n" + "=" * 75)
    print("[STEP 3/3] VALIDATING PROJECT DATA & EXECUTABLE...")
    print("=" * 75)

    required_cv2_files = ("config.py", "config-3.py", "load_config_py3.py")
    required_runtime_files = (
        PROJECT_ROOT / "data" / "hrm_attendance.db",
        PROJECT_ROOT / "data" / "haarcascade_frontalface_default.xml",
        PROJECT_ROOT / "data" / "lbph_model.yml",
        PROJECT_ROOT / "data" / "label_map.json",
    )
    missing = [str(path) for path in required_runtime_files if not path.is_file()]
    if missing:
        raise FileNotFoundError("Required project runtime data is missing: " + ", ".join(missing))

    if not PROJECT_EXE_PATH.is_file():
        raise FileNotFoundError(f"Executable not found at project root: {PROJECT_EXE_PATH}")

    print(f"[OK] EXE: {PROJECT_EXE_PATH} ({PROJECT_EXE_PATH.stat().st_size / (1024*1024):.2f} MB)")
    print(f"[OK] Runtime data remains in: {PROJECT_ROOT / 'data'}")
    print(f"[OK] OpenCV loader files bundled: {', '.join(required_cv2_files)}")


def main():
    print("===========================================================================")
    print("HRM FACIAL ATTENDANCE SYSTEM - SINGLE-FILE WINDOWS BUILD")
    print("Author: Phung Tuan Kiet (ID: 20232355) | Course: IIT3241 - CSPY01")
    print("===========================================================================")

    step_1_seed_data()
    step_2_build_pyinstaller()
    step_3_validate_runtime_data()

    print("ALL BUILD & PACKAGING PHASES COMPLETED SUCCESSFULLY!")


if __name__ == "__main__":
    main()
