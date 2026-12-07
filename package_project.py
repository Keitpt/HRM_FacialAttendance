"""
Packaging & Submission Helper Script
------------------------------------
Author: Phung Tuan Kiet (Phùng Tuấn Kiệt)
Student ID: 20232355
Course: Programming with Python (IIT3241) | Exam Code: CSPY01
Topic: Topic 29 - Development of Human Resource Management Software with Facial Recognition Attendance Tracking
Submission Packaging: PhungTuanKiet_20232355_pythonFinal.zip

Packages the full official submission:
1. report/ (Word report + PowerPoint slides)
2. source_code/ (Python code, SQLite data, models, test suite, and HRM_FacialAttendance.exe)
3. README.md (root guide for the examiner)
"""

import os
import sys
import zipfile
import argparse
import uuid
from pathlib import Path
from typing import Optional


def create_submission_archive(
    student_name: str,
    student_id: str,
    include_exe: bool = True,
    output_path: Optional[Path] = None,
):
    # Sanitize
    clean_name = "".join(c for c in student_name if c.isalnum() or c in ("_", "-")).strip()
    clean_id = "".join(c for c in student_id if c.isalnum() or c in ("_", "-")).strip()

    if not clean_name or not clean_id:
        print("[ERROR] Student Name and Student ID cannot be empty.")
        sys.exit(1)

    script_dir = Path(__file__).resolve().parent
    # If script is inside source_code/, workspace_root is the parent
    if script_dir.name.lower() == "source_code":
        workspace_root = script_dir.parent
    else:
        workspace_root = script_dir

    suffix = "" if include_exe else "_no_exe"
    archive_name = f"{clean_name}_{clean_id}_pythonFinal{suffix}.zip"
    archive_path = output_path.resolve() if output_path else workspace_root / archive_name
    if archive_path.exists():
        raise FileExistsError(f"Refusing to overwrite an existing archive: {archive_path}")
    if not archive_path.parent.is_dir():
        raise FileNotFoundError(f"Archive output directory does not exist: {archive_path.parent}")
    staging_path = archive_path.with_name(
        f".{archive_path.name}.{uuid.uuid4().hex}.tmp"
    )

    print("=" * 75)
    print("PACKAGING OFFICIAL PYTHON FINAL PROJECT SUBMISSION")
    print(f"Target Archive: {archive_name}")
    print(f"Include EXE:    {include_exe}")
    print(f"Output Path:    {archive_path}")
    print(f"Workspace Root: {workspace_root}")
    print("=" * 75)

    # Keep project data while excluding shortcuts, caches, build output, and temporary files.
    exclude_dirs = {
        "__pycache__", ".git", ".idea", ".vscode", ".venv", "venv",
        ".pytest_cache", ".mypy_cache", ".ruff_cache", "build", "dist",
    }
    exclude_extensions = {
        ".pyc", ".pyo", ".pyd", ".zip", ".pdf", ".lnk", ".tmp", ".temp",
        ".swp", ".swo", ".bak", ".orig", ".lock", ".log", ".spec",
    }
    if not include_exe:
        exclude_extensions.add(".exe")

    # Items to package relative to workspace_root
    target_items = ["report", "source_code", "README.md"]

    file_count = 0
    try:
        with zipfile.ZipFile(staging_path, "x", zipfile.ZIP_DEFLATED) as zipf:
            for item_name in target_items:
                item_path = workspace_root / item_name
                if not item_path.exists():
                    raise FileNotFoundError(
                        f"Required package item '{item_name}' was not found at {item_path}"
                    )

                if item_path.is_file():
                    if item_path.suffix.lower() not in exclude_extensions:
                        rel_path = item_path.relative_to(workspace_root)
                        zipf.write(item_path, arcname=str(rel_path))
                        file_count += 1
                    continue

                for root, dirs, files in os.walk(item_path):
                    dirs[:] = [directory for directory in dirs if directory.lower() not in exclude_dirs]

                    for file in files:
                        if file.startswith("~$") or file.lower() in {"thumbs.db", "desktop.ini"}:
                            continue
                        ext = os.path.splitext(file)[1].lower()
                        if ext in exclude_extensions:
                            continue

                        full_path = Path(root) / file
                        rel_path = full_path.relative_to(workspace_root)
                        zipf.write(full_path, arcname=str(rel_path))
                        file_count += 1

        with zipfile.ZipFile(staging_path, "r") as zipf:
            corrupt_member = zipf.testzip()
        if corrupt_member:
            raise zipfile.BadZipFile(
                f"Archive verification failed at member: {corrupt_member}"
            )
        if archive_path.exists():
            raise FileExistsError(f"Refusing to overwrite an existing archive: {archive_path}")
        staging_path.rename(archive_path)
    finally:
        if staging_path.exists():
            staging_path.unlink()

    archive_size_mb = archive_path.stat().st_size / (1024 * 1024)
    print("\n" + "=" * 75)
    print(f"[OK] Successfully packaged {file_count} files into {archive_name}")
    print(f"[OK] Archive File Size: {archive_size_mb:.2f} MB")
    print(f"[OK] Archive Location:  {archive_path.resolve()}")
    print("=" * 75)
    print("Your submission package is ready for upload!")


def main():
    parser = argparse.ArgumentParser(description="Package Python Final Project Submission")
    parser.add_argument("--name", type=str, default="PhungTuanKiet", help="Student Name (default: PhungTuanKiet)")
    parser.add_argument("--id", type=str, default="20232355", help="Student ID (default: 20232355)")
    parser.add_argument("--no-exe", action="store_true", help="Exclude the .exe file to reduce archive size (< 10 MB)")
    parser.add_argument(
        "--output",
        type=Path,
        help="Write to a new archive path; existing files are never overwritten.",
    )
    args = parser.parse_args()

    name = args.name or "PhungTuanKiet"
    sid = args.id or "20232355"

    create_submission_archive(
        name,
        sid,
        include_exe=not args.no_exe,
        output_path=args.output,
    )


if __name__ == "__main__":
    main()
