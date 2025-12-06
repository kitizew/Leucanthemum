from django.shortcuts import render
from django.http import JsonResponse
from django.contrib.auth.models import User
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth import authenticate

from django.utils.timezone import localtime
from rest_framework.decorators import api_view

import uuid
from .models import PhoneSession, Profile

from whitelist import add_to_whitelist

# =====================================================
# HTML сторінки
# =====================================================
def candle_page(request):
    return render(request, "candle.html")

def login_page(request):
    return render(request, "login.html")


def account_page(request):
    return render(request, "account.html")

def server_page(request):
    return render(request, "server.html")



def ping(request):
    return JsonResponse({"status": "ok"})

@api_view(["POST"])
def login_phone(request):
    phone = request.data.get("phone")
    if not phone:
        return Response({"status": "error", "msg": "no_phone"})

    phone = normalize_phone(phone)

    profile = Profile.objects.filter(phone=phone).first()
    if not profile:
        return Response({"status": "error", "msg": "not_registered"})

    session = PhoneSession.objects.create(
        session_id=str(uuid.uuid4()),
        phone=phone,
        confirmed_phone=False,
        confirmed_nick=False
    )

    qr_link = f"https://t.me/SosnivkaAuthBot?start={session.session_id}"

    return Response({
        "status": "ok",
        "session_id": session.session_id,
        "qr": qr_link,
        "login": True
    })



@api_view(["POST"])
def register_user(request):
    email = request.data.get("email")
    username = request.data.get("username")
    password = request.data.get("password")

    if User.objects.filter(username=username).exists():
        return Response({"status": "error", "msg": "username_taken"})

    user = User.objects.create_user(
        email=email,
        username=username,
        password=password
    )

    return Response({"status": "ok"})


@api_view(["POST"])
def login_user(request):
    username = request.data.get("username")
    password = request.data.get("password")

    user = authenticate(username=username, password=password)

    if user:
        return Response({"status": "ok"})
    else:
        return Response({"status": "error", "msg": "invalid_credentials"})




# =====================================================
# Нормалізація номера
# =====================================================

def normalize_phone(phone: str) -> str:
    phone = phone.replace(" ", "").replace("-", "").replace("(", "").replace(")", "")
    if phone.startswith("+380"):
        return phone
    if phone.startswith("380"):
        return "+" + phone
    if phone.startswith("0"):
        return "+38" + phone
    return phone


# =====================================================
# 1) Крок — Клієнт вводить телефон → генеруємо QR
# =====================================================
@api_view(["POST"])
def register_phone(request):
    phone = request.data.get("phone")
    if not phone:
        return Response({"status": "error", "msg": "no_phone"})

    phone = normalize_phone(phone)

    session = PhoneSession.objects.create(
        session_id=str(uuid.uuid4()),
        phone=phone,
        confirmed_phone=False,
        confirmed_nick=False
    )

    qr_link = f"https://t.me/SosnivkaAuthBot?start={session.session_id}"

    return Response({
        "status": "ok",
        "session_id": session.session_id,
        "qr": qr_link,
        "register": True
    })



# =====================================================
# 2) Крок — Telegram прислав номер / нік
# =====================================================
@csrf_exempt
@api_view(["POST"])
def telegram_finish(request):
    data = request.data

    session_id = data.get("session_id")
    telegram_id = str(data.get("telegram_id"))
    phone = data.get("phone")
    nick = data.get("nick")

    if not session_id:
        return Response({"status": "error", "msg": "no_session"})

    try:
        s = PhoneSession.objects.get(session_id=session_id)
    except PhoneSession.DoesNotExist:
        return Response({"status": "error", "msg": "invalid_session"})

    # -------------------------------
    #   КРОК 1 — Telegram дає номер
    # -------------------------------
    if phone and not s.confirmed_phone:

        s.confirmed_phone = True
        s.save()

        # Якщо є профіль з цим номером → це ЛОГІН
        if Profile.objects.filter(phone=s.phone).exists():
            return Response({"status": "ask_nick_login"})

        # Якщо профіля нема → це РЕЄСТРАЦІЯ
        return Response({"status": "ask_nick_register"})

    # -------------------------------
    #   КРОК 2 — Telegram дає нік
    # -------------------------------
    if nick:

        # ===== ЛОГІН =====
        existing = Profile.objects.filter(phone=s.phone).first()
        if existing:
            # якщо нік співпадає → логін успішний
            if existing.nickname.lower() == nick.lower():
                s.confirmed_nick = True
                s.save()
                return Response({"status": "ok", "mode": "login"})
            else:
                return Response({"status": "error", "msg": "wrong_nick"})

        # ===== РЕЄСТРАЦІЯ =====
        if Profile.objects.filter(nickname=nick).exists():
            return Response({"status": "error", "msg": "nick_taken"})

        user = User.objects.create(username=nick)
        Profile.objects.create(
            user=user,
            phone=s.phone,
            telegram_id=telegram_id,
            nickname=nick
        )

        # 🟢 ДОДАЄМО В WHITELIST MINECRAFT-СЕРВЕРА
        add_to_whitelist(nick)

        s.confirmed_nick = True
        s.save()

        return Response({"status": "ok", "mode": "register"})

    return Response({"status": "error", "msg": "invalid"})


# =====================================================
# 3) Frontend перевіряє статус сесії
# =====================================================

@api_view(["GET"])
def check_session(request):
    session_id = request.GET.get("session_id")

    try:
        s = PhoneSession.objects.get(session_id=session_id)
    except PhoneSession.DoesNotExist:
        return Response({"status": "fail"})

    # Успішний логін/реєстрація тільки тоді,
    # коли Telegram підтвердив нік
    if s.confirmed_nick:
        return Response({"status": "ok"})

    return Response({"status": "wait"})



@api_view(["GET"])
def get_profile(request):
    session_id = request.GET.get("session_id")
    try:
        s = PhoneSession.objects.get(session_id=session_id)
    except PhoneSession.DoesNotExist:
        return Response({"status": "fail"})

    profile = Profile.objects.filter(phone=s.phone).first()
    if not profile:
        return Response({"status": "fail"})

    return Response({
        "status": "ok",
        "nickname": profile.nickname,
        "phone": profile.phone
    })




from rest_framework.decorators import api_view
from rest_framework.response import Response
from .models import Candle


@api_view(["GET"])
def candle_list(request):
    candles = Candle.objects.all().order_by("-id")
    return Response({
        "status": "ok",
        "candles": [
            {
                "id": c.id,
                "name": c.name,
                "reason": c.message,
                "date": localtime(c.created_at).strftime("%Y-%m-%d %H:%M"),
                "power": c.power,
            }
            for c in candles
        ]
    })

@api_view(["POST"])
def candle_create(request):
    name = request.data.get("name")
    reason = request.data.get("reason")

    if not name or not reason:
        return Response({"status": "fail"})

    Candle.objects.create(name=name, message=reason)
    return Response({"status": "ok"})

@api_view(["POST"])
def candle_boost(request):
    cid = request.data.get("id")
    try:
        c = Candle.objects.get(id=cid)
    except Candle.DoesNotExist:
        return Response({"status": "fail"})

    c.power += 1
    c.save()
    return Response({"status": "ok", "power": c.power})
