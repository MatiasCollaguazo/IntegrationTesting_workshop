from app.order_service import OrderService
from app.payment_gateway import PaymentGateway
from tests.support.fake_db import FakeDb


def test_bottom_up_order_service_payment_gateway_descuenta_stock(requests_mock):
  # Preparación
    db = FakeDb(stock={"AUDIFONOS": 6}, prices={"AUDIFONOS": 25.0})
    servicio = OrderService(db, PaymentGateway())

    requests_mock.post(
       "https://payments.example.com/api/v1/charges",
        status_code=200,
        json={"transaction_id": "tx_afeijoo_01"},
    )

    # Ejecución
    resultado = servicio.place_order("AUDIFONOS", 2, "tok_visa_9999")

    # Comprobaciones
    assert resultado["status"] == "CONFIRMED"
    assert resultado["total"] == 58.0
    assert resultado["order_id"] == "ORD-1"
    assert requests_mock.call_count == 1
    assert requests_mock.last_request.json() == {
        "card_token": "tok_visa_9999",
        "amount": 58.0,
    }
    assert db.get_stock("AUDIFONOS") == 2
    assert db.orders == {
        "ORD-1": {
            "product_id": "AUDIFONOS",
            "quantity": 2,
            "total": 58.0,
            "transaction_id": "tx_afeijoo_01",
        }
    }