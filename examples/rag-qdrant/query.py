import argparse
import json
import httpx

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("question")
    parser.add_argument("--api", default="http://localhost:8088")
    args = parser.parse_args()

    with httpx.Client(timeout=180) as client:
        resp = client.post(f"{args.api}/query", json={"question": args.question})
        resp.raise_for_status()
        print(json.dumps(resp.json(), ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
