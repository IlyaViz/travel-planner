import requests
from django.core.cache import cache
from .exceptions import APIDoesNotRespond


class ArticAPIClient:
    default_url = "https://api.artic.edu/api/v1/places/"

    @staticmethod
    def get_non_existing_places(ids):
        if not ids:
            return []

        missing_places = []
        ids_to_fetch = []

        for place_id in set(ids):
            cached_status = cache.get(f"artic_place_{place_id}")

            if cached_status is True:
                continue
            elif cached_status is False:
                missing_places.append(place_id)
            else:
                ids_to_fetch.append(place_id)

        if not ids_to_fetch:
            return missing_places

        str_ids = ",".join(str(id) for id in ids_to_fetch)
        url = f"{ArticAPIClient.default_url}?ids={str_ids}"

        try:
            response = requests.get(url, timeout=5)

            if 500 <= response.status_code < 600:
                raise APIDoesNotRespond("Artic API is not responding.")
        except requests.exceptions.RequestException:
            raise APIDoesNotRespond("Artic API is not responding.")

        response_json = response.json()
        data = response_json.get("data", [])

        existing_api_ids = {item["id"] for item in data}

        for place_id in ids_to_fetch:
            if place_id in existing_api_ids:
                cache.set(f"artic_place_{place_id}", True, timeout=60 * 60 * 24)
            else:
                cache.set(f"artic_place_{place_id}", False, timeout=60 * 60 * 24)

                missing_places.append(place_id)

        return missing_places
