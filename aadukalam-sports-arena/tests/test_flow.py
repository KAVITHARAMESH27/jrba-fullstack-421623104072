def test_customer_booking_flow(client):
    # This test is intentionally a whole journey: login, quote, booking, then ownership.
    login=client.post("/api/auth/login",json={"email":"arun@example.com","password":"Arun@2026"})
    assert login.status_code==200
    quote=client.get("/api/quote?court_id=1&date=2026-12-12&start_hour=16&hours=2")
    assert quote.status_code==200 and quote.json["total"]==3068
    booking=client.post("/api/bookings",json={"court_id":1,"date":"2026-12-12","start_hour":16,"hours":2})
    assert booking.status_code==201
    assert client.get("/api/bookings/mine").status_code==200
