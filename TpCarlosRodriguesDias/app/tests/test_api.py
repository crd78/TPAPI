def test_create_user(client):
    response = client.post(
        "/api/v1/auth/register",
        json={"email": "test@example.com", "password": "password123", "role": "user"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["email"] == "test@example.com"
    assert "id" in data

def test_login_user(client):
    response = client.post(
        "/api/v1/auth/login",
        data={"username": "test@example.com", "password": "password123"},
    )
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    return data["access_token"]

def test_read_users_unauthorized(client):
    response = client.get("/api/v1/users/")
    assert response.status_code == 401

def test_create_admin_and_access(client):
    # Create admin
    response = client.post(
        "/api/v1/auth/register",
        json={"email": "admin@example.com", "password": "adminpass", "role": "admin"},
    )
    assert response.status_code == 200
    
    # Login
    login_res = client.post(
        "/api/v1/auth/login",
        data={"username": "admin@example.com", "password": "adminpass"},
    )
    token = login_res.json()["access_token"]
    
    # Access users list
    headers = {"Authorization": f"Bearer {token}"}
    response = client.get("/api/v1/users/", headers=headers)
    assert response.status_code == 200
    assert len(response.json()) >= 2 # user + admin
