from enum import StrEnum

from django.contrib.auth.models import User
from django.core.validators import MinValueValidator
from django.db import models


class UserBalance(models.Model):
    """Модель баланса пользователя"""

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="balance")
    amount = models.BigIntegerField(
        default=0, validators=[MinValueValidator(0)]
    )  # в копейках

    def __str__(self):
        return f"{self.user.username}'s balance: {self.amount}"

    class Meta:
        verbose_name_plural = "User balance"


class TransactionType(StrEnum):
    TOP_UP = "topup"
    TRANSFER_OUT = "transfer_out"
    TRANSFER_IN = "transfer_in"


class Transaction(models.Model):
    """Модель транзакций"""

    TRANSACTION_TYPES = (
        (TransactionType.TOP_UP, "Пополнение"),
        (TransactionType.TRANSFER_OUT, "Перевод (исходящий)"),
        (TransactionType.TRANSFER_IN, "Перевод (входящий)"),
    )

    sender = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, related_name="sent_transactions"
    )

    receiver = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, related_name="received_transactions"
    )

    amount = models.BigIntegerField()  # в копейках
    timestamp = models.DateTimeField(auto_now_add=True)
    transaction_type = models.CharField(max_length=20, choices=TRANSACTION_TYPES)

    def __str__(self):
        return f"{self.transaction_type}: {self.amount}"
