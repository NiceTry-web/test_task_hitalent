import pytest
from rest_framework.test import APIClient

@pytest.mark.django_db
def test_create_department():
    client = APIClient()
    response = client.post("/departments/", {"name": "Backend"})
    assert response.status_code == 201
