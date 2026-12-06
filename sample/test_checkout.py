"""Original executable release fixture. RC2 contains an intentional ledger regression."""
import importlib
import os

checkout = importlib.import_module("sample." + os.environ.get("PROOFLINE_BUILD", "rc1"))


def test_partial_refund():
    assert checkout.refund_cents(1000, 3, 2) == 667


def test_redelivery():
    assert checkout.ledger_entries(["evt-7", "evt-7"]) == 1


def test_receipt():
    assert checkout.receipt_total([425, 600]) == 1025
