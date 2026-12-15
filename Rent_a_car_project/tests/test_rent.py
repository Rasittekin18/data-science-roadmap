"""Rent-a-Car OOP kiralama ve faturalandırma birim testleri."""

import datetime

import pytest

from rent import BikeRent, CarRent, Customer, VehicleRent


def test_stock_and_rent_validation():
    """Geçersiz veya stok üstü kiralamalar None döndürmeli, geçerliler stoğu düşürmelidir."""
    vr = VehicleRent(5)
    assert vr.displayStock() == 5
    assert vr.rentHourly(0) is None
    assert vr.rentHourly(-2) is None
    assert vr.rentDaily(6) is None

    t1 = vr.rentHourly(2)
    assert isinstance(t1, datetime.datetime)
    assert vr.stock == 3

    t2 = vr.rentDaily(3)
    assert isinstance(t2, datetime.datetime)
    assert vr.stock == 0


def test_car_and_bike_return_billing_and_discounts():
    """Araç ve bisiklet iadelerinde stok geri eklenmeli, saatlik/günlük ücret ve çoklu indirim uygulanmalıdır."""
    car = CarRent(10)
    two_hours_ago = datetime.datetime.now() - datetime.timedelta(hours=2)
    car.stock -= 2
    bill = car.returnVehicle((two_hours_ago, 1, 2), "car")
    assert car.stock == 10
    # 2 saat * 10$/saat * 2 araç * 0.8 (2+ araç %20 indirim) = 32.0
    assert bill == pytest.approx(32.0, abs=0.1)
    assert car.discount(100.0) == pytest.approx(85.0)

    bike = BikeRent(10)
    four_hours_ago = datetime.datetime.now() - datetime.timedelta(hours=4)
    bike.stock -= 4
    bike_bill = bike.returnVehicle((four_hours_ago, 1, 4), "bike")
    assert bike.stock == 10
    # 4 saat * 5$/saat * 4 bisiklet * 0.8 (4+ bisiklet %20 indirim) = 64.0
    assert bike_bill == pytest.approx(64.0, abs=0.1)

    assert bike.returnVehicle((four_hours_ago, 1, 1), "scooter") is None


def test_customer_request_and_return_flow(monkeypatch):
    """Customer sınıfı geçerli/geçersiz kullanıcı girdilerini yönetip doğru iade demeti döndürmelidir."""
    cust = Customer()
    monkeypatch.setattr("builtins.input", lambda _: "3")
    assert cust.requestVehicle("car") == 3

    monkeypatch.setattr("builtins.input", lambda _: "abc")
    assert cust.requestVehicle("bike") == -1

    monkeypatch.setattr("builtins.input", lambda _: "0")
    assert cust.requestVehicle("bike") == -1

    assert cust.returnVehicle("bike") == (0, 0, 0)
    cust.rentalTime_c = datetime.datetime.now()
    cust.rentalBasis_c = 1
    assert cust.returnVehicle("car") == (cust.rentalTime_c, 1, 3)
