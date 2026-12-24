"""One small, bounded HTTP GET."""
import urllib.error
import urllib.request

LIMIT = 20_000_000


class FetchError(Exception):
    pass


def get(url, headers=None):
    """Return (final_url, headers, body). Only http and https are allowed."""
    if not url.lower().startswith(("https://", "http://")):
        raise FetchError("only http and https addresses are supported")
    request = urllib.request.Request(url, headers={"User-Agent": "moneroready", **(headers or {})})
    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            body = response.read(LIMIT + 1)
            if len(body) > LIMIT:
                raise FetchError("the response is too large")
            return response.geturl(), response.headers, body
    except (OSError, ValueError) as error:  # URLError and HTTPError are OSError
        raise FetchError(str(error)) from error
