# Fredy Almaz Telegram bot

## GitHub'ga joylash
`main.py`, `requirements.txt`, va `render.yaml` fayllarini repository'ga yuklang.

## Render sozlamalari
Render'da **New + → Blueprint** ni tanlang va ushbu repository'ni ulang.
`BOT_TOKEN` ga BotFather'dan olingan yangi tokenni, `ADMIN_ID` ga o'zingizning Telegram numeric user ID'ingizni kiriting.
`CHANNEL_USERNAME` odatda `@Free_Fire_aeikh` bo'ladi.

Bot kanal a'zoligini tekshirishi uchun botni kanalga administrator qilib qo'shing.

## Muhim
- Oldin chatga yuborilgan bot tokenini BotFather orqali bekor qilib, yangisini oling.
- Tokenni GitHub kodiga yozmang; faqat Render Environment Variables bo'limiga kiriting.
- Bu boshlang'ich namuna: almaz/ball berish va yechish avtomatik emas, admin tekshiruvini talab qiladi.
- SQLite ma'lumotlari Render qayta ishga tushganda yo'qolishi mumkin. Doimiy ishlatishdan oldin PostgreSQL ulash kerak.
- Bot foydalanuvchilardan parol, SMS-kod yoki Telegram login kodini so'ramaydi.
