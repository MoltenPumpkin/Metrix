from .base import ActivityProvider
from .strava import strava

# Register new providers (e.g. Garmin) here.
PROVIDERS: dict[str, ActivityProvider] = {strava.name: strava}

__all__ = ["PROVIDERS", "ActivityProvider"]
