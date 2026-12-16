"""Patient.info Community (community.patient.info) app package."""
from apps.discourse_base import DiscourseClient

class PatientInfoClient(DiscourseClient):
    app_name = "patientinfo"
    base_url = "https://community.patient.info"

__all__ = ["PatientInfoClient"]
