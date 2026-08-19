from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent.parent
PUBLIC_DEMO_MODE = (PROJECT_ROOT / ".apolo_public_demo").exists()
