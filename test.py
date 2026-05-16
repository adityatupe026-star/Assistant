import argparse
import json
import sys
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


DEFAULT_API_URL = "http://127.0.0.1:8000"


def read_response(response):
    return response.read().decode("utf-8")


def get_json(api_url, path):
    request = Request(f"{api_url}{path}", method="GET")

    with urlopen(request, timeout=10) as response:
        return json.loads(read_response(response))


def post_json(api_url, path, payload):
    data = json.dumps(payload).encode("utf-8")
    request = Request(
        f"{api_url}{path}",
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    with urlopen(request, timeout=300) as response:
        return json.loads(read_response(response))


def post_stream(api_url, path, payload):
    data = json.dumps(payload).encode("utf-8")
    request = Request(
        f"{api_url}{path}",
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    with urlopen(request, timeout=300) as response:
        while True:
            chunk = response.read(1)

            if not chunk:
                break

            print(chunk.decode("utf-8"), end="", flush=True)

    print()


def check_health(api_url):
    health = get_json(api_url, "/health")
    print(json.dumps(health, indent=2))
    return health.get("ollama") is True


def ask_once(api_url, query, stream):
    if stream:
        post_stream(api_url, "/chat/stream", {"query": query})
        return

    response = post_json(api_url, "/chat", {"query": query})
    print(response["response"])


def interactive_chat(api_url, stream):
    print("AI CLI. Type 'exit' or 'quit' to stop.")

    while True:
        query = input("\nYou: ").strip()

        if query.lower() in {"exit", "quit"}:
            break

        if not query:
            continue

        print("AI: ", end="", flush=True)
        ask_once(api_url, query, stream=stream)


def parse_args():
    parser = argparse.ArgumentParser(
        description="CLI client for the FastAPI AI assistant.",
    )
    parser.add_argument(
        "query",
        nargs="*",
        help="Question to send to the AI. Leave empty for interactive chat.",
    )
    parser.add_argument(
        "--api-url",
        default=DEFAULT_API_URL,
        help=f"FastAPI base URL. Default: {DEFAULT_API_URL}",
    )
    parser.add_argument(
        "--health",
        action="store_true",
        help="Check API and Ollama health.",
    )
    parser.add_argument(
        "--no-stream",
        action="store_true",
        help="Use /chat instead of /chat/stream.",
    )

    return parser.parse_args()


def main():
    args = parse_args()
    api_url = args.api_url.rstrip("/")
    stream = not args.no_stream

    try:
        if args.health:
            healthy = check_health(api_url)
            return 0 if healthy else 1

        query = " ".join(args.query).strip()

        if query:
            ask_once(api_url, query, stream=stream)
        else:
            interactive_chat(api_url, stream=stream)

        return 0
    except HTTPError as exc:
        print(f"API error {exc.code}: {read_response(exc)}", file=sys.stderr)
        return 1
    except URLError as exc:
        print(f"Could not connect to {api_url}.", file=sys.stderr)
        print("Start the server with: uvicorn app:app --reload", file=sys.stderr)
        print(f"Details: {exc.reason}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("\nStopped.")
        return 130


if __name__ == "__main__":
    raise SystemExit(main())
