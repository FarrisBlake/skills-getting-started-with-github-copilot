"""Tests for the Mergington High School Activities API.

Tests follow the Arrange-Act-Assert (AAA) pattern.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from fastapi.testclient import TestClient

from app import app, activities

client = TestClient(app)


def test_get_activities_returns_all_activities():
    # Arrange: the API already has activities loaded
    # Act: request the list of activities
    response = client.get("/activities")

    # Assert: the request succeeds and returns every activity
    assert response.status_code == 200
    data = response.json()
    assert "Chess Club" in data
    assert "Art Club" in data
    assert "Drama Club" in data


def test_signup_for_activity_adds_participant():
    # Arrange: a fresh email that is not signed up yet
    email = "test-student@example.com"
    activity = "Chess Club"

    # Act: sign the student up
    response = client.post(f"/activities/{activity}/signup?email={email}")

    # Assert: the signup succeeds and the student is listed
    assert response.status_code == 200
    assert email in activities[activity]["participants"]


def test_signup_twice_returns_error():
    # Arrange: a student already signed up for Gym Class
    email = "duplicate@example.com"
    activity = "Gym Class"
    client.post(f"/activities/{activity}/signup?email={email}")

    # Act: sign the same student up again
    response = client.post(f"/activities/{activity}/signup?email={email}")

    # Assert: the second signup is rejected
    assert response.status_code == 400
    assert "already signed up" in response.json()["detail"]


def test_signup_for_unknown_activity_returns_404():
    # Arrange: an activity name that does not exist
    # Act: try to sign up for it
    response = client.post("/activities/Unknown%20Club/signup?email=a@example.com")

    # Assert: the API reports the activity was not found
    assert response.status_code == 404


def test_signup_when_activity_is_full_returns_400():
    # Arrange: an activity with no free spots (max 1, already full)
    activities["Tiny Club"] = {
        "description": "A tiny test club",
        "schedule": "Fridays, 1:00 PM",
        "max_participants": 1,
        "participants": ["full@example.com"],
    }

    # Act: try to sign up another student
    response = client.post("/activities/Tiny%20Club/signup?email=extra@example.com")

    # Assert: the signup is rejected because the activity is full
    assert response.status_code == 400
    assert "full" in response.json()["detail"]


def test_unregister_removes_participant():
    # Arrange: a student signed up for Programming Class
    email = "leaving@example.com"
    activity = "Programming Class"
    client.post(f"/activities/{activity}/signup?email={email}")

    # Act: unregister the student
    response = client.delete(f"/activities/{activity}/unregister?email={email}")

    # Assert: the removal succeeds and the student is gone
    assert response.status_code == 200
    assert email not in activities[activity]["participants"]


def test_unregister_unknown_student_returns_404():
    # Arrange: a student who never signed up
    # Act: try to unregister them
    response = client.delete("/activities/Chess%20Club/unregister?email=nobody@example.com")

    # Assert: the API reports the student was not signed up
    assert response.status_code == 404
