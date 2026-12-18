def test_admin_access_logs(client, admin_headers):
    response = client.get("/audit-logs", headers=admin_headers)
    assert response.status_code == 200


def test_student_access_logs(client, booking_data):
    response = client.get("/audit-logs", headers=booking_data["headers"])
    assert response.status_code == 403
    assert response.json()["error"] == "Admin rights required"
