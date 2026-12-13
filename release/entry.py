"""Starting point for the packaged app (PyInstaller runs this file)."""
from app_tk.main import main   # importing app_tk.main calls maybe_run_child() first

if __name__ == "__main__":
    main()
