# 📘 Addım-addım quraşdırma (sıfırdan)

Bu təlimat heç nə bilməyən birinin də botu işə sala bilməsi üçün yazılıb. Addımları ardıcıl edin.

---

## 1-ci addım: Telegram botunu yaratmaq (5 dəq)

1. Telegram-da **@BotFather**-i tapın və `/start` yazın.
2. `/newbot` yazın.
3. Botun adını yazın, məsələn: `Manat Bot`
4. İstifadəçi adını yazın, sonu `bot` ilə bitməlidir, məsələn: `manat_qrup3_bot`
5. BotFather sizə **token** verəcək, bu cür: `7123456789:AAH...xyz`
   👉 **Bunu heç kimə göstərməyin və Git-ə yazmayın!** Kənarda (məsələn, Notepad-də) saxlayın.
6. (İstəyə bağlı) Əmrlər menyusu üçün BotFather-ə `/setcommands` yazın, botunuzu seçin və bunu göndərin:
   ```
   rates - Bugünkü məzənnələr
   convert - Valyuta çevir (məs: /convert 100 USD)
   change - Dünənə görə dəyişikliklər
   help - Kömək
   ```

---

## 2-ci addım: Kodu GitHub-a yükləmək (GitHub Desktop ilə)

1. Bu zip faylını açın və `manat-bot` qovluğunu `Documents\GitHub\` içinə qoyun.
2. **GitHub Desktop**-u açın və hesabınıza daxil olun.
3. **File → Add local repository…** seçin, `manat-bot` qovluğunu göstərin.
4. "This directory does not appear to be a Git repository" yazacaq. Orada
   **"create a repository"** linkinə basın, sonra **Create repository** düyməsinə.
5. Yuxarıda **Publish repository** düyməsinə basın.
   - Adı: `manat-bot`
   - **"Keep this code private"** işarəsini götürün (müəllim görə bilsin), ya da private saxlayıb müəllimi əlavə edin.
6. Brauzerdə `github.com/<sizin-ad>/manat-bot` açın. Fayllar orada görünməlidir.
   ✅ Yoxlayın: `.env` faylı orada **olmamalıdır**, yalnız `.env.example` olmalıdır.

**Qrup üzvləri üçün:** GitHub-da repo → **Settings → Collaborators → Add people**.
Hər kəs öz kompüterində **File → Clone repository** edir, öz hissəsini dəyişir,
**Commit** və **Push** edir. Müəllim hər kəsin commit-ini görmək istəyir!

---

## 3-cü addım: Ubuntu VM qurmaq (VirtualBox)

1. **VirtualBox** yükləyin: virtualbox.org
2. **Ubuntu Server 24.04 LTS** ISO faylını yükləyin: ubuntu.com/download/server
3. VirtualBox → **New**:
   - RAM: 2048 MB, CPU: 2, Disk: 20 GB
   - ISO olaraq Ubuntu-nu seçin
4. Quraşdırma zamanı:
   - İstifadəçi adı və şifrə təyin edin (yadda saxlayın!)
   - **"Install OpenSSH server"** işarəsini qoyun
5. Quraşdırma bitəndən sonra VM-ə daxil olun və internetin işlədiyini yoxlayın:
   ```bash
   ping -c 3 google.com
   ```

> 💡 Bot port açmır, Telegram-a özü qoşulur. Ona görə VirtualBox-un default **NAT** şəbəkəsi kifayətdir, əlavə şəbəkə ayarı lazım deyil.

---

## 4-cü addım: Docker quraşdırmaq və kodu çəkmək

VM-də bu əmrləri bir-bir yazın:

```bash
# Kodu GitHub-dan çəkirik
sudo apt-get update && sudo apt-get install -y git
git clone https://github.com/<sizin-ad>/manat-bot.git
cd manat-bot

# Docker quraşdırırıq (skript hər şeyi özü edir)
bash scripts/install_docker.sh
newgrp docker

# Yoxlayırıq
docker --version
docker compose version
```

> Repo private-dirsa, `git clone` şifrə istəyəcək. GitHub şifrəsi işləmir,
> **Personal Access Token** lazımdır (GitHub → Settings → Developer settings → Tokens).
> Ən asan yol: reponu public etmək.

---

## 5-ci addım: .env faylını yaratmaq

```bash
cp .env.example .env
nano .env
```

- `BOT_TOKEN=` sətrinə BotFather-dən aldığınız tokeni yazın
- `ALLOWED_USER_IDS=` hələlik boş qalsın, ID-ni növbəti addımda öyrənəcəyik

Saxlamaq üçün: `Ctrl+O`, `Enter`, çıxmaq üçün: `Ctrl+X`

---

## 6-cı addım: Botu işə salmaq 🚀

```bash
docker compose up -d --build
docker compose logs -f
```

Logda `Bot işə düşdü` yazısını görməlisiniz. Çıxmaq üçün `Ctrl+C` (bot işləməyə davam edir).

**Öz ID-nizi öyrənmək:**
1. Telegram-da botunuza `/start` yazın.
2. Bot cavab verəcək: `⛔ Bu botdan istifadə icazəniz yoxdur. Sizin ID: 123456789`
3. Bu ID-ni `.env`-ə yazın (qrup yoldaşlarınızın ID-lərini də vergüllə əlavə edin):
   ```bash
   nano .env
   # ALLOWED_USER_IDS=123456789,987654321
   docker compose up -d     # yeni ayarlarla yenidən başladır
   ```
4. Yenidən `/start` yazın. İndi menyu gəlməlidir 🎉

**Yoxlayın:** `/rates`, `/convert 100 USD`, `/change` və düymələr.

---

## ✅ Restart testi (müəllim bunu yoxlaya bilər!)

```bash
sudo reboot
```

VM açılandan sonra daxil olun:

```bash
docker ps
```

`manat-bot` konteyneri **Up** vəziyyətində olmalıdır, bota yazanda cavab verməlidir.

---

## 7-ci addım (bonus): CI/CD

**CI artıq işləyir:** hər push-dan sonra GitHub → **Actions** tabında testləri görəcəksiniz (✅ yaşıl).

**CD (avtomatik deploy) üçün self-hosted runner:**
1. GitHub-da repo → **Settings → Actions → Runners → New self-hosted runner → Linux**
2. Orada göstərilən əmrləri VM-də bir-bir icra edin (yükləmək, `./config.sh ...`).
3. Runner-i servis kimi quraşdırın ki, VM restart olanda da işləsin:
   ```bash
   sudo ./svc.sh install
   sudo ./svc.sh start
   ```
4. Repo → **Settings → Secrets and variables → Actions → Variables → New variable**:
   `DEPLOY_ENABLED` = `true`
5. İndi kodda bir şey dəyişib push edin. Actions-da `deploy` işi VM-də botu özü yeniləyəcək.

> Runner və bot eyni istifadəçi ilə işləməlidir və `manat-bot` qovluğu `~/manat-bot`-da olmalıdır.

---

## 🧰 Faydalı əmrlər

| Əmr | Nə edir |
|-----|---------|
| `docker compose ps` | Konteynerin vəziyyəti |
| `docker compose logs -f` | Canlı loglar |
| `docker compose restart` | Botu yenidən başlat |
| `docker compose down` | Botu dayandır |
| `bash scripts/update.sh` | Git-dən yenilə və yenidən qur |

## ❓ Problem olsa

| Problem | Həll |
|---------|------|
| `BOT_TOKEN təyin olunmayıb` | `.env` faylı yoxdur və ya token boşdur |
| `permission denied ... docker.sock` | `newgrp docker` yazın və ya çıxıb yenidən daxil olun |
| Bot cavab vermir | `docker compose logs` ilə baxın, ID `.env`-dədirmi yoxlayın |
| "Məlumat almaq olmadı" | VM-də internet varmı: `curl -I https://www.cbar.az` |
| `Conflict: terminated by other getUpdates` | Eyni token ilə bot iki yerdə işləyir, birini dayandırın |
