# Kiçik ölçülü rəsmi Python image-i
FROM python:3.12-slim

# Python logları dərhal göstərsin, .pyc faylları yaratmasın
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    TZ=Asia/Baku

WORKDIR /bot

# Əvvəlcə yalnız requirements.txt-ni köçürürük ki, Docker bu qatı keşləsin:
# kod dəyişəndə kitabxanalar yenidən yüklənməsin
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Sonra kodun özünü köçürürük
COPY app ./app

# Təhlükəsizlik üçün konteyner root kimi yox, adi istifadəçi kimi işləyir
RUN useradd --create-home botuser
USER botuser

CMD ["python", "-m", "app.main"]
