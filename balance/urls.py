from django.urls import path

from .views import BalanceView, TopUpView, TransferView

urlpatterns = [
    path("topup/", TopUpView.as_view(), name="topup"),
    path("transfer/", TransferView.as_view(), name="transfer"),
    path("balance/", BalanceView.as_view(), name="balance"),
]
