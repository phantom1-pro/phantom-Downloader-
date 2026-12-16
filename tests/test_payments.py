from phantom_downloader.payments import get_payment_methods


def test_rwanda_payment_numbers_are_mapped_to_correct_networks():
    methods = {method.key: method for method in get_payment_methods()}
    assert methods["airtel_money_rw"].receiver == "0735941430"
    assert methods["mtn_momo_rw"].receiver == "0790577820"
    assert methods["paypal"].automatic_verification is False


def test_payment_methods_do_not_claim_automatic_verification():
    assert all(not method.automatic_verification for method in get_payment_methods())


def test_paypal_receiver_is_read_from_environment(monkeypatch):
    monkeypatch.setenv("PHANTOM_PAYPAL_RECEIVER_EMAIL", "test@example.com")
    methods = {method.key: method for method in get_payment_methods()}
    assert methods["paypal"].receiver == "test@example.com"
    assert methods["paypal"].automatic_verification is False
