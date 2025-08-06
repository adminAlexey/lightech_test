from django.contrib import admin

from .models import Transaction, UserBalance

admin.site.register(UserBalance)
admin.site.register(Transaction)
