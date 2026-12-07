"""Backward-compatible entry point for preparing real, user-owned project data."""


def seed_database_and_faces():
    """Initialize the owner profile and train from data/face_dataset without seeding samples."""
    from main import bootstrap_environment

    bootstrap_environment(retrain_model=True)


if __name__ == "__main__":
    seed_database_and_faces()
