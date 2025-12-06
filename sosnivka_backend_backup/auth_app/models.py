from django.db import models
from django.contrib.auth.models import User

class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    phone = models.CharField(max_length=20, null=True, blank=True)
    telegram_id = models.CharField(max_length=50, null=True, blank=True)
    nickname = models.CharField(max_length=50, null=True, blank=True)

    def __str__(self):
        return self.user.username


class PhoneSession(models.Model):
    session_id = models.CharField(max_length=200)
    phone = models.CharField(max_length=20)

    confirmed_phone = models.BooleanField(default=False)
    confirmed_nick = models.BooleanField(default=False)


    def __str__(self):
        return f"{self.phone} | {self.session_id}"



class Candle(models.Model):
    name = models.CharField(max_length=100)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    power = models.IntegerField(default=0)   # 🔥 сила свічки


    def __str__(self):
        return f"{self.name}: {self.message[:20]}"