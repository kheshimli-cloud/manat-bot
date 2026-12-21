# 💱 Manat Bot

Mərkəzi Bankın (CBAR) rəsmi valyuta məzənnələrini hər səhər Telegram-a göndərən,
valyuta çevirən və məzənnə kəskin dəyişəndə xəbərdarlıq edən bot.

**Problem:** Məzənnəni öyrənmək üçün hər dəfə saytı açıb axtarmaq lazımdır, çevirmək üçün
isə kalkulyator götürmək. Bot bunu avtomatik edir: səhər məzənnələr özü gəlir,
`/convert 100 USD` yazanda isə nəticə dərhal hesablanır.

**Bot:** `@BOT_ADINIZ_bot` ← *öz botunuzun adını yazın*

---

## ✨ Funksiyalar

| Əmr | Nə edir |
|-----|---------|
| `/start` | Salamlama və düyməli menyu |
| `/rates` | Bugünkü məzənnələr + dünənə görə dəyişiklik (🔺/🔻) |
| `/convert 100 USD` | 100 dolları manata çevirir |
| `/convert 50 AZN EUR` | Manatı avroya çevirir |
| `/convert 100 USD EUR` | İki xarici valyuta arasında çevirir |
| `/change` | Hansı valyuta 1%-dən çox dəyişib |
| `/help` | Kömək |

**Avtomatik:**
- ☀️ Hər gün saat **09:00**-da (Bakı vaxtı) məzənnələr özü göndərilir
- ⚠️ Valyuta həddən (default 1%) çox dəyişəndə səhər mesajına xəbərdarlıq əlavə olunur
- 🔘 Düyməli menyu, əmr yazmadan istifadə etmək olar

**Təhlükəsizlik və etibarlılıq:**
- 🔒 Bot yalnız `ALLOWED_USER_IDS` siyahısındakı istifadəçilərə cavab verir
- 🛡️ Xəta olanda bot dayanmır: şəbəkə xətaları tutulur, istifadəçiyə nəzakətli mesaj gedir
- 🔁 Bu günün məzənnəsi hələ dərc olunmayıbsa, əvvəlki günün məzənnəsi götürülür
- 🔑 Token koda yazılmır, `.env` faylında saxlanır və Git-ə düşmür

---

## 🛠 Texnologiyalar

| Nə | Niyə |
|----|------|
| **Python 3.12** | Sadə və oxunaqlıdır |
| **python-telegram-bot 21** | Telegram API üçün kitabxana, içində cədvəl (JobQueue) də var |
| **httpx** | CBAR-dan XML-i asinxron yükləmək üçün |
| **Docker + Docker Compose** | Hər yerdə eyni işləsin, VM restart olanda özü qalxsın |
| **GitHub Actions** | Hər push-da testlər və Docker build avtomatik yoxlanır |
| **Ubuntu VM** | Botun işlədiyi server |

**Məlumat mənbəyi:** `https://www.cbar.az/currencies/DD.MM.YYYY.xml`. Mərkəzi Bankın açıq
XML faylıdır, API açarı tələb etmir.

---

## 🏗 Arxitektura

![Arxitektura](docs/architecture.png)

```mermaid
flowchart LR
    Dev[Developer] -- git push --> GH[GitHub repo]
    GH -- Actions: test + build --> GH
    GH -- git clone / pull --> VM
    subgraph VM[Ubuntu VM]
        D[Docker Engine<br/>systemd enabled] --> C[Konteyner: manat-bot<br/>restart: unless-stopped]
    end
    C <-- polling HTTPS --> TG[Telegram Bot API]
    C -- GET XML --> CBAR[cbar.az]
    U[İstifadəçi] <--> TG
```

**Necə işləyir:**
1. Kod GitHub-dadır. VM-də `git clone` ilə çəkilir, `docker compose up -d` ilə işə düşür.
2. Konteynerin içində bot **polling** rejimində işləyir, yəni özü Telegram-dan
   "yeni mesaj var?" deyə soruşur. Buna görə **VM-də heç bir port açmaq lazım deyil**,
   yalnız çıxan HTTPS (443) bağlantısı istifadə olunur.
3. İstifadəçi `/rates` yazanda bot CBAR-dan XML-i yükləyir, emal edir və cavab göndərir.
   Yüklənmiş məzənnələr yaddaşda saxlanır (keş), eyni gün yenidən yüklənmir.
4. **JobQueue** hər gün 09:00-da səhər mesajını göndərir. Cron lazım deyil, cədvəl botun içindədir.
5. VM restart olanda: `systemd` Docker-i işə salır, Docker isə `restart: unless-stopped`
   sayəsində konteyneri özü qaldırır.

---

## 📁 Layihə strukturu

```
manat-bot/
├── app/
│   ├── main.py          # Bot: əmrlər, düymələr, səhər tapşırığı, xəta idarəsi
│   ├── cbar.py          # CBAR XML-ni oxumaq, keş, valyuta çevirmə
│   ├── texts.py         # Mesaj mətnləri
│   └── config.py        # .env-dən ayarları oxuyur
├── tests/               # pytest testləri (CI-da işləyir)
├── scripts/
│   ├── install_docker.sh  # VM-də Docker quraşdırmaq
│   └── update.sh          # git pull + yenidən qurmaq
├── docs/architecture.png  # Arxitektura diaqramı
├── .github/workflows/ci.yml  # CI/CD
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── .env.example         # .env üçün nümunə (gizli məlumat yoxdur)
└── .gitignore           # .env Git-ə düşməsin
```

---

## 🚀 Necə işə salınır

Ətraflı, addım-addım təlimat: **[QURASDIRMA.md](QURASDIRMA.md)**

Qısa variant (Ubuntu VM-də):

```bash
git clone https://github.com/<istifadeci>/manat-bot.git
cd manat-bot
bash scripts/install_docker.sh     # yalnız ilk dəfə
newgrp docker

cp .env.example .env
nano .env                          # BOT_TOKEN və ALLOWED_USER_IDS yazın

docker compose up -d --build
docker compose logs -f             # loglara baxmaq
```

Yeniləmək üçün: `bash scripts/update.sh`

Testlər (lokal):

```bash
pip install -r requirements.txt pytest
pytest -v
```

---

## 🔁 CI/CD

`.github/workflows/ci.yml` hər `main`-ə push-da:
1. **test**: Python qurur, `pytest` işə salır, `docker build` edir. Bir şey sınsa GitHub-da qırmızı ❌ görünür.
2. **deploy** (istəyə bağlı): VM-də quraşdırılmış GitHub **self-hosted runner** kodu çəkib
   konteyneri yeniləyir. VM-in xaricdən açıq olmasına ehtiyac yoxdur, çünki runner özü GitHub-a qoşulur.
   Aktivləşdirmək üçün: repo → Settings → Variables → `DEPLOY_ENABLED = true`.

---

## 👥 Kim nə edib

| Ad | Nə edib |
|----|---------|
| Həşimli Kənan | Bot kodu (Python), Mərkəzi Bank inteqrasiyası, Ubuntu VM və Docker quraşdırması, serverdə işə salma |
| Mustafazadə Cəmil | Dockerfile, docker-compose, .dockerignore, CI/CD (GitHub Actions), skriptlər |
| Osmanov Ramil | README, quraşdırma təlimatı, arxitektura diaqramı, testlər |
---

## 🧗 Çətinliklər və həllər

- **Səhər tezdən bu günün məzənnəsi hələ dərc olunmur.** Həll: tapılmasa, 7 günə qədər geriyə baxırıq.
- **Bəzi valyutalar 100 vahidlə verilir** (məs. yapon yeni). Həll: `Nominal`-ı nəzərə alıb 1 vahidin qiymətini hesablayırıq.
- **Botu hər kəs istifadə edə bilərdi.** Həll: `ALLOWED_USER_IDS` ilə yalnız icazəlilərə cavab veririk.
- **VM restart olanda bot dayanırdı.** Həll: `restart: unless-stopped` + `systemctl enable docker`.
