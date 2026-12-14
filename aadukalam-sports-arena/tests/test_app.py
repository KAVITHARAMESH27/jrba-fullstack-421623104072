import pytest
import app as application

def test_health(client):
    assert client.get("/api/health").json["status"] == "ok"

def test_courts(client):
    r=client.get("/api/courts")
    assert r.status_code==200 and r.json["count"]==5

def test_sport_filter(client):
    assert client.get("/api/courts?sport=badminton").json["count"]==2

def test_inactive_court_hidden(client):
    assert client.get("/api/courts/6").status_code==404

def test_slots(client):
    d=client.get("/api/courts/1/slots?date=2026-12-12").json
    assert len(d["slots"])==16
    assert [s["hour"] for s in d["slots"] if not s["available"]]==[18,19,20]

def test_invalid_date(client):
    assert client.get("/api/courts/1/slots?date=2026-02-30").status_code==400

def test_login_and_private_bookings(client):
    assert client.get("/api/bookings/mine").status_code==401
    assert client.post("/api/auth/login",json={"email":"arun@example.com","password":"Arun@2026"}).status_code==200
    assert client.get("/api/bookings/mine").json["count"]==3

def test_register_forces_customer(client):
    r=client.post("/api/auth/register",json={"name":"Test User","email":"test@example.com","password":"password1","role":"staff"})
    assert r.status_code==201 and r.json["user"]["role"]=="customer"

def test_booking_server_calculates_amount(client):
    client.post("/api/auth/login",json={"email":"arun@example.com","password":"Arun@2026"})
    r=client.post("/api/bookings",json={"court_id":1,"date":"2026-12-12","start_hour":16,"hours":2,"amount":1})
    assert r.status_code==201 and r.json["amount"]==3068

def test_booking_conflict(client):
    client.post("/api/auth/login",json={"email":"arun@example.com","password":"Arun@2026"})
    r=client.post("/api/bookings",json={"court_id":1,"date":"2026-12-12","start_hour":19,"hours":1})
    assert r.status_code==409

def test_owner_protection(client):
    client.post("/api/auth/login",json={"email":"arun@example.com","password":"Arun@2026"})
    assert client.post("/api/bookings/3/cancel").status_code==403

def test_staff_admin(client):
    client.post("/api/auth/login",json={"email":"nandhini@aadukalam.in","password":"Staff@2026"})
    assert client.get("/api/admin/bookings?date=2026-12-12").status_code==200
