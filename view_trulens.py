import os
from pathlib import Path

from trulens_tracking import get_trulens_session


if __name__ == "__main__":
    venv_bin = Path(__file__).parent / ".venv" / "bin"
    os.environ["PATH"] = f"{venv_bin}{os.pathsep}{os.environ.get('PATH', '')}"

    try:
        from trulens.dashboard import run_dashboard
    except ImportError as error:
        raise ImportError(
            "TruLens dashboard is not installed. Run: pip install -r requirements.txt"
        ) from error

    session = get_trulens_session()
    run_dashboard(session)
