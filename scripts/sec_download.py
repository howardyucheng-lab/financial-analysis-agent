"""Read one SEC address. A temporary failure (time-out, dropped connection, too many requests, server error) is tried again (BC-96)."""
import time
from http.client import HTTPException
from urllib.error import HTTPError
from urllib.request import Request, urlopen

PAUSES = (2, 5)  # seconds before the second and the third attempt
TEMPORARY = {429, 500, 502, 503, 504}


class DownloadFailed(OSError):
    """The SEC did not answer in any attempt. app/s3_ui/live_runner.py looks for these words in the log."""


def read(url, agent, opener=urlopen, record=None):
    """Return (status, bytes). A lasting error such as 404 is raised at once, unchanged."""
    for attempt, pause in enumerate((*PAUSES, None), 1):
        if record is not None:
            record["attempts"] = attempt
        try:
            with opener(Request(url, headers={"User-Agent": agent}), timeout=40) as response:
                return getattr(response, "status", None), response.read()
        except HTTPError as error:
            if error.code not in TEMPORARY:
                raise
            last = error
        except (OSError, HTTPException) as error:
            last = error
        if pause is None:
            raise DownloadFailed(f"SEC download failed after {attempt} attempts ({last}): {url}") from last
        time.sleep(pause)
