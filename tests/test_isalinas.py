cat << 'EOF' > tests/test_isalinas.py
import pytest

from app.order_service import OrderService, PaymentRejectedError
from app.payment_gateway import PaymentGateway
from tests.support.fake_db import FakeDb


def test_bottom_up_order_service_payment_gateway_pago_rechazado(requests_mock):
    # Preparación: inventario inicial y pasarela real con respuesta HTTP de rechazo
        db = FakeDb(stock={"TECLADO": 4}, prices={"TECLADO": 50.0})
            servicio = OrderService(db, PaymentGateway())

                requests_mock.post(
                        "https://payments.example.com/api/v1/charges",
                                status_code=402,
                                        json={"reason": "fondos_insuficientes"},
                                            )

                                                # Ejecución directa en la capa de negocio (sin pasar por app/cli.py)
                                                    with pytest.raises(PaymentRejectedError):
                                                            servicio.place_order("TECLADO", 2, "tok_rechazada_0000")

                                                                # Comprobaciones: se envió el monto con IVA (50 * 2 * 1.16 = 116.0),
                                                                    # el stock no cambió y no se registró ningún pedido
                                                                        assert requests_mock.call_count == 1
                                                                            assert requests_mock.last_request.json() == {
                                                                                    "card_token": "tok_rechazada_0000",
                                                                                            "amount": 116.0,
                                                                                                }
                                                                                                    assert db.get_stock("TECLADO") == 4
                                                                                                        assert db.orders == {}
                                                                                                        EOF
                                                                                                        