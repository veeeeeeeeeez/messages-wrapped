"""Messages Wrapped: move the sync screen's progress bar. Usage: python3 -I progress.py <appdir> <step> <total> "<label>"
Writes the app's data.json in its syncing state and saves the app, so the open page shows it within a few seconds."""
import json, os, subprocess, sys
app, step, total, label = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
os.makedirs(app, exist_ok=True)
json.dump({"status": "syncing", "step": step, "total": total, "label": label}, open(f"{app}/data.json", "w"))
done = subprocess.run(["blob", "space", "save", app], capture_output=True, text=True)
print((done.stdout or done.stderr).strip().splitlines()[-1][:300] if (done.stdout or done.stderr).strip() else "saved")
