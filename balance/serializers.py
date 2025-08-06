from rest_framework import serializers

from .models import Transaction


class TopUpSerializer(serializers.Serializer):
    amount = serializers.IntegerField(min_value=1)


class TransferSerializer(serializers.Serializer):
    user_id = serializers.IntegerField()
    amount = serializers.IntegerField()  # min_value=1 валидация по минимальной сумме

    def validate_amount(self, value):
        if self.context["request"].user.balance.amount < value:
            raise serializers.ValidationError("Недостаточно средств")
        if value < 1:  # дополнительная валидация по минимальной сумме
            raise serializers.ValidationError("Сумма должна быть положительная")

        return value

    def validate_user_id(self, value):
        if self.context["request"].user.id == value:
            raise serializers.ValidationError("Нельзя переводить самому себе")

        return value


class TransactionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Transaction
        fields = ["sender", "receiver", "amount", "transaction_type"]
