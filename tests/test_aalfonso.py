from app import cli
from app.order_service import OrderService
from app.payment_gateway import PaymentGateway
from tests.support.fake_db import FakeDb


def test_top_down_cli_order_service_stock_insuficiente(mocker, capsys):
    # Preparación
    db = FakeDb(stock={"MOUSE": 2}, prices={"MOUSE": 25.0})
    pasarela = mocker.Mock(spec=PaymentGateway)
    servicio = OrderService(db, pasarela)

    mocker.patch("app.cli.build_service", return_value=servicio)
    mocker.patch("builtins.input", side_effect=["MOUSE", "5", "tok_visa_4242"])

    # Ejecución
    codigo = cli.main()

    # Comprobaciones
    assert codigo == 1
    assert (
        capsys.readouterr().out
        == "ERROR: sin stock (Stock insuficiente para 'MOUSE': solicitado=5, disponible=2.)\n"
    )
    pasarela.charge.assert_not_called()
    assert db.get_stock("MOUSE") == 2
    assert db.orders == {}