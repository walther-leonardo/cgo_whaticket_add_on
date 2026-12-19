import os
import httpx

class UpstreamError(Exception):
    def __init__(self, code):
        self.code = code

class Whaticket:
    def request(self, method, path, **kwargs):
        token = (os.getenv("WHATICKET_API_TOKEN") or os.getenv("WHATICKET_TOKEN"))
        if not token:
            raise UpstreamError("missing_token")
        try:
            with httpx.Client(timeout=25) as client:
                r = client.request(method, os.getenv("WHATICKET_BASE_URL", "https://api.whaticket.com/api/v1") + path,
                    headers={"Authorization": "Bearer " + token}, **kwargs)
                if not r.is_success:
                    raise UpstreamError("api_" + str(r.status_code))
                return r.json()
        except (httpx.HTTPError, ValueError):
            raise UpstreamError("api_unavailable") from None

    def tickets(self, phone):
        params = {"searchParam": phone}
        found, cursors = {}, set()
        while True:
            data = self.request("GET", "/tickets", params=params)
            rows = data["tickets"]
            for row in rows:
                found[row["id"]] = row
            if not data.get("hasMore"):
                return list(found.values())
            if not rows:
                raise UpstreamError("pagination_invalid")
            last = rows[-1]
            cursor = (last["updatedAt"], last["id"])
            if cursor in cursors:
                raise UpstreamError("pagination_invalid")
            cursors.add(cursor)
            params.update(cursorUpdatedAt=cursor[0], cursorId=cursor[1])

    def ticket(self, ticket_id):
        return self.request("GET", "/tickets/" + ticket_id)
