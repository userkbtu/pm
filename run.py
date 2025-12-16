import atexit
import subprocess
import sys
import time
from typing import List


def start_process(cmd: List[str], name: str) -> subprocess.Popen:
    print(f"Starting {name}: {' '.join(cmd)}", flush=True)
    proc = subprocess.Popen(cmd)
    return proc


def stop_process(proc: subprocess.Popen, name: str) -> None:
    if proc and proc.poll() is None:
        print(f"Stopping {name}", flush=True)
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.kill()


def main() -> None:
    uvicorn_cmd = [sys.executable, "-m", "uvicorn", "app.main:app", "--port", "8000"]
    streamlit_cmd = [
        sys.executable,
        "-m",
        "streamlit",
        "run",
        "streamlit_app.py",
        "--server.port",
        "8501",
        "--server.headless",
        "true",
    ]

    uvicorn_proc = start_process(uvicorn_cmd, "FastAPI (uvicorn)")
    streamlit_proc = start_process(streamlit_cmd, "Streamlit")

    atexit.register(stop_process, streamlit_proc, "Streamlit")
    atexit.register(stop_process, uvicorn_proc, "FastAPI (uvicorn)")

    try:
        while True:
            time.sleep(1)
            if uvicorn_proc.poll() is not None:
                print("FastAPI process exited; shutting down Streamlit", flush=True)
                break
            if streamlit_proc.poll() is not None:
                print("Streamlit process exited; shutting down FastAPI", flush=True)
                break
    except KeyboardInterrupt:
        print("Interrupt received, shutting down...", flush=True)
    finally:
        stop_process(streamlit_proc, "Streamlit")
        stop_process(uvicorn_proc, "FastAPI (uvicorn)")


if __name__ == "__main__":
    main()
