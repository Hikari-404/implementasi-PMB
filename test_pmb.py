def test_register_success(client):
    payload = {
        "nama_lengkap": "A",
        "email": "a@example.com",
        "phone": "081234567890",
        "program_studi_kode": "001"
    }
    # ensure program_studi exists (insert via fixture or setup)
    r = client.post("/register", json=payload)
    assert r.status_code == 201
    data = r.json()
    assert data["status"] == "pending"

def test_register_duplicate_email(client):
    payload = {"nama_lengkap":"B","email":"dup@example.com","phone":"081234567891","program_studi_kode":"001"}
    r1 = client.post("/register", json=payload)
    assert r1.status_code == 201
    r2 = client.post("/register", json=payload)
    assert r2.status_code == 409

# More tests: test_invalid_phone_format, test_approve_generate_nim, test_approve_idempotent, test_concurrent_approvals