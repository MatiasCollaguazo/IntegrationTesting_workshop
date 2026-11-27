from app import cli
from app.order_service import OrderService
from app.payment_gateway import PaymentGateway
from tests.support.fake_db import FakeDb


def test_top_down_cli_order_service_payment_gateway_exitoso(mocker, capsys, requests_mock):
    # Preparación
    db = FakeDb(stock={"LAPTOP": 5}, prices={"LAPTOP": 100.0})
    servicio = OrderService(db, PaymentGateway())

    requests_mock.post(
        "https://payments.example.com/api/v1/charges",
        status_code=200,
        json={"transaction_id": "tx_901"},
    )
    mocker.patch("app.cli.build_service", return_value=servicio)
    mocker.patch("builtins.input", side_effect=["LAPTOP", "2", "tok_visa_4242"])

    # Ejecución
    codigo = cli.main()

    # Comprobaciones
    assert codigo == 0
    assert capsys.readouterr().out == "OK: pedido ORD-1 confirmado, total=232.0\n"
    assert requests_mock.call_count == 1
    assert requests_mock.last_request.method == "POST"
    assert requests_mock.last_request.url == "https://payments.example.com/api/v1/charges"
    assert requests_mock.last_request.json() == {
        "card_token": "tok_visa_4242",
        "amount": 232.0,
    }
    assert db.orders == {
        "ORD-1": {
            "product_id": "LAPTOP",
            "quantity": 2,
            "total": 232.0,
            "transaction_id": "tx_901",
        }
    }
