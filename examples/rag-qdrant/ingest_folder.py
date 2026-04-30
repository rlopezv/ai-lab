import argparse
import pathlib
import httpx

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--folder", default="sample-docs")
    parser.add_argument("--api", default="http://localhost:8088")
    args = parser.parse_args()

    folder = pathlib.Path(args.folder)
    files = [p for p in folder.rglob("*") if p.is_file() and p.suffix.lower() in {".txt", ".md"}]

    if not files:
        raise SystemExit(f"No hay documentos .txt/.md en {folder}")

    with httpx.Client(timeout=180) as client:
        for path in files:
            text = path.read_text(encoding="utf-8", errors="ignore")
            resp = client.post(
                f"{args.api}/ingest/text",
                json={"source": str(path), "text": text, "metadata": {"path": str(path)}},
            )
            resp.raise_for_status()
            print(path, resp.json())

if __name__ == "__main__":
    main()
