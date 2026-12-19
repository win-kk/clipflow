"""Local desktop API launcher for ClipFlow."""
import os
from pathlib import Path

def main() -> None:
    # Keep all user data outside the application install directory.
    app_data = Path(os.environ.get("LOCALAPPDATA", Path.home())) / "ClipFlow"
    app_data.mkdir(parents=True, exist_ok=True)
    (app_data / "downloads").mkdir(exist_ok=True)
    os.environ["CLIPFLOW_DATA_DIR"] = str(app_data)
    os.environ["CLIPFLOW_DESKTOP_MODE"] = "1"

    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="127.0.0.1",
        port=int(os.environ.get("CLIPFLOW_API_PORT", "8765")),
        log_level="warning",
        access_log=False,
    )

if __name__ == "__main__":
    main()
