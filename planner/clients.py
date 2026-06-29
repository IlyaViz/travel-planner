import requests
from .exceptions import APIDoesNotRespond


class ArticAPIClient:
    default_url = "https://api.artic.edu/api/v1/places/"

    @staticmethod
    def get_non_existing_places(ids):
        str_ids = ",".join(str(id) for id in ids)
        url = f"{ArticAPIClient.default_url}?ids={str_ids}"

        response = requests.get(url)

        if 500 <= response.status_code < 600:
            raise APIDoesNotRespond(
                "Artic API is not responding. Please try again later."
            )

        response_json = response.json()

        data = response_json["data"]

        response_ids = [item["id"] for item in data]

        set_ids = set(ids)
        set_response_ids = set(response_ids)

        return list(set_ids - set_response_ids)
