"""Read-only host diagnostic; no root permissions or destructive operations."""
import argparse, json, psutil
def snapshot(path="/"):
    return {"cpu_pct": psutil.cpu_percent(interval=0.2),
            "memory_pct": psutil.virtual_memory().percent,
            "disk_pct": psutil.disk_usage(path).percent}
if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--path", default="/")
    parser.add_argument("--threshold", type=float, default=90)
    args = parser.parse_args()
    if not 0 < args.threshold <= 100: parser.error("threshold must be between 0 and 100")
    report = snapshot(args.path)
    report["alerts"] = [key for key, val in report.items() if val >= args.threshold]
    print(json.dumps(report, indent=2))
    raise SystemExit(1 if report["alerts"] else 0)
