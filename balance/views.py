from django.contrib.auth.models import User
from django.db import transaction
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Transaction, TransactionType, UserBalance
from .serializers import TopUpSerializer, TransactionSerializer, TransferSerializer


class TopUpView(APIView):
    permission_classes = [IsAuthenticated]

    @staticmethod
    def post(request: Request) -> Response:
        serializer = TopUpSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        amount = serializer.validated_data["amount"]

        with transaction.atomic():
            user = User.objects.select_for_update().get(id=request.user.id)
            # Получаем или создаем баланс
            balance, _ = UserBalance.objects.get_or_create(user=user)
            # Проводим операцию
            balance.amount += amount
            balance.save()
            # Записываем транзакцию
            Transaction.objects.create(
                sender=user,
                receiver=user,
                transaction_type=TransactionType.TOP_UP,
                amount=amount,
            )

            return Response(
                status=status.HTTP_200_OK,
            )


class TransferView(APIView):
    permission_classes = [IsAuthenticated]

    @staticmethod
    def post(request: Request) -> Response:
        serializer = TransferSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        amount = serializer.validated_data["amount"]
        recipient_id = serializer.validated_data["user_id"]
        sender_id = request.user.id

        # Еще раз удостоверимся что не переводим самому себе
        assert recipient_id != sender_id

        with transaction.atomic():
            # Блокируем всегда в одном и том же порядке во избежание дедлоков
            first_user = User.objects.select_for_update().filter(
                id=min(recipient_id, sender_id)
            ).first()
            second_user = User.objects.select_for_update().filter(
                id=max(recipient_id, sender_id)
            ).first()
            
            if first_user is None or second_user is None:
                return Response(status=status.HTTP_400_BAD_REQUEST,)    

            if first_user.id == recipient_id:
                recipient = first_user
                sender = second_user
            else:
                recipient = second_user
                sender = first_user

            # Списание у отправителя
            sender_balance, _ = UserBalance.objects.get_or_create(user=sender)
            sender_balance.amount -= amount
            sender_balance.save()

            # Зачисление получателю
            recipient_balance, _ = UserBalance.objects.get_or_create(user=recipient)
            recipient_balance.amount += amount
            recipient_balance.save()

            # Записываем операции

            Transaction.objects.bulk_create(
                [
                    Transaction(
                        sender=request.user,
                        receiver=recipient,
                        transaction_type=TransactionType.TRANSFER_OUT,
                        amount=amount,
                    ),
                    Transaction(
                        sender=recipient,
                        receiver=request.user,
                        transaction_type=TransactionType.TRANSFER_IN,
                        amount=amount,
                    ),
                ]
            )

        return Response(
            status=status.HTTP_200_OK,
        )


class BalanceView(APIView):
    permission_classes = [IsAuthenticated]

    @staticmethod
    def get(request: Request) -> Response:
        balance, _ = UserBalance.objects.get_or_create(user=request.user)
        return Response(
            status=status.HTTP_200_OK,
        )
