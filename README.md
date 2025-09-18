## Comment Summarizer API

Yorum metinlerini depolayan ve yapay zekâ ile kısa özetler üreten, üretim odaklı bir FastAPI projesi. Mimari, sürdürülebilirlik ve test edilebilirlik için katmanlı yapıdadır ve asenkron işleme için Celery + Redis kullanır.

### İçindekiler
- Proje Mimarisine Genel Bakış
- Klasör Yapısı
- Teknolojiler
- Hızlı Başlangıç (Docker ile)
- Yerelde Çalıştırma (Geliştirme)
- Ortam Değişkenleri
- Veritabanı Migrasyonları
- API Uç Noktaları ve Örnekler
- Özetleme İş Akışı Nasıl Çalışır?
- AI Sağlayıcısını Değiştirme
- Günlükleme (Logging)
- Sorun Giderme (FAQ)

### Proje Mimarisine Genel Bakış
- API katmanı: FastAPI endpoint’leri (Swagger/OpenAPI otomatik)
- Servis katmanı: İş kuralları ve orkestrasyon
- Repository katmanı: Veritabanı CRUD işlemleri
- Model/Schema: SQLAlchemy modelleri ve Pydantic şemaları
- AI entegrasyonu: Dummy veya OpenAI ile özetleme
- İş kuyruğu: Celery ile asenkron görevler (Redis broker)

### Klasör Yapısı
- `app/main.py`: FastAPI uygulaması, CORS, router kayıtları
- `app/core/`: Ayarlar (`config.py`), loglama (`logging.py`)
- `app/db/`: SQLAlchemy Base (`base.py`), Session/Engine (`session.py`)
- `app/models/`: SQLAlchemy modelleri (örn. `comment.py`)
- `app/schemas/`: Pydantic veri şemaları
- `app/repositories/`: CRUDBase ve kaynak repository’ler
- `app/services/`: İş mantığı (örn. `comment_service.py`), AI istemcileri (`services/ai/*`)
- `app/api/`: Versiyonlu router’lar (`api/v1/comments.py`)
- `app/jobs/`: Celery uygulaması ve görevleri (`celery_app.py`, `tasks.py`)
- `alembic/`: Migrasyonlar ve `alembic.ini`
- `docker-compose.yml`, `Dockerfile`, `requirements.txt`, `README.md`

### Teknolojiler
- FastAPI, Uvicorn
- SQLAlchemy 2.x, Alembic
- Celery, Redis
- PostgreSQL (varsayılan)
- Pydantic 2, pydantic-settings
- Loguru
- Docker & Docker Compose

### Hızlı Başlangıç (Docker ile)
Docker ile tüm bağımlılıklar (Postgres, Redis, Celery worker/beat) otomatik gelir.

```bash
docker compose up --build
```

- API: http://localhost:8000
- Swagger: http://localhost:8000/docs

Notlar:
- API, başlarken `alembic upgrade head` komutunu çalıştırır.
- API konteyneri Postgres’e `db` host adıyla bağlanır.
- Kuyruktaki görevler `worker` tarafından icra edilir; periyodik işler `beat` ile zamanlanabilir.

### Yerelde Çalıştırma (Geliştirme)
Önkoşullar: Python 3.11, Postgres, Redis (lokalde çalışıyor olmalı)

1) Sanal ortam ve bağımlılıklar
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

2) .env dosyası oluşturun (örnek değerler)
```bash
cat > .env << 'EOF'
ENV=development
DEBUG=true
PROJECT_NAME="Comment Summarizer API"
API_V1_STR=/api/v1
DATABASE_URL=postgresql+psycopg2://user:password@localhost:5432/comment_db
AI_PROVIDER=dummy
OPENAI_API_KEY=
LOG_LEVEL=INFO
CORS_ORIGINS=["*"]
CELERY_BROKER_URL=redis://localhost:6379/0
CELERY_RESULT_BACKEND=redis://localhost:6379/0
EOF
```

3) Veritabanı şemasını oluşturun
```bash
alembic upgrade head
```

4) API’yi çalıştırın
```bash
uvicorn app.main:app --reload
```

5) Celery worker ve (opsiyonel) beat’i çalıştırın
```bash
# Worker
celery -A app.jobs.celery_app.celery_app worker --loglevel=INFO

# Beat (zamanlayıcı, opsiyonel)
celery -A app.jobs.celery_app.celery_app beat --loglevel=INFO
```

### Ortam Değişkenleri
- `DATABASE_URL`: Postgres bağlantısı (varsayılan: `postgresql+psycopg2://user:password@localhost:5432/comment_db`)
- `AI_PROVIDER`: `dummy` (varsayılan) veya `openai`
- `OPENAI_API_KEY`: `AI_PROVIDER=openai` ise zorunlu
- `CELERY_BROKER_URL`: Redis broker URL (örn. `redis://localhost:6379/0`)
- `CELERY_RESULT_BACKEND`: Redis result backend URL
- `LOG_LEVEL`: `DEBUG`, `INFO`, `WARNING`, `ERROR`
- `CORS_ORIGINS`: JSON dizisi (örn. `["*"]`)
- `API_V1_STR`, `PROJECT_NAME`, `ENV`, `DEBUG`

### Veritabanı Migrasyonları
- Yeni değişiklik için:
```bash
alembic revision --autogenerate -m "add something"
alembic upgrade head
```
- Geri almak için: `alembic downgrade -1`

### API Uç Noktaları ve Örnekler
- Swagger: http://localhost:8000/docs

1) Yorum oluştur
```bash
curl -X POST http://localhost:8000/api/v1/comments \
  -H "Content-Type: application/json" \
  -d '{"text":"Bu bir örnek yorumdur.", "source":"web", "author":"ali", "language":"tr"}'
```

2) Listele
```bash
curl http://localhost:8000/api/v1/comments
```

3) Detay
```bash
curl http://localhost:8000/api/v1/comments/1
```

4) Güncelle
```bash
curl -X PATCH http://localhost:8000/api/v1/comments/1 \
  -H "Content-Type: application/json" \
  -d '{"text":"Güncellenmiş yorum"}'
```

5) Sil
```bash
curl -X DELETE http://localhost:8000/api/v1/comments/1 -i
```

6) Özetleme (asenkron)
```bash
curl -X POST http://localhost:8000/api/v1/comments/1/summarize
```
Bu çağrı, özeti kuyrukta işler. Birkaç saniye sonra `GET /api/v1/comments/1` ile `summary` alanını kontrol edin.

### Özetleme İş Akışı Nasıl Çalışır?
1) API, `POST /api/v1/comments/{id}/summarize` ile görevi kuyruğa gönderir.
2) Celery worker görevi alır ve metni AI istemcisine gönderir.
3) Üretilen özet veritabanına yazılır (`summary` alanı).
4) İstemci, ilgili kaydı tekrar sorgulayarak özeti görür.

### AI Sağlayıcısını Değiştirme
- Varsayılan `dummy` hızlı geliştirme içindir.
- OpenAI kullanmak için `.env` içinde:
```bash
AI_PROVIDER=openai
OPENAI_API_KEY=sk-... # kendi anahtarınız
```

### Günlükleme (Logging)
- Loglar `loguru` ile stdout’a basılır.
- Seviye `LOG_LEVEL` ile yönetilir (`INFO` varsayılan).

### Sorun Giderme (FAQ)
- Postgres bağlantı hatası: Servisin çalıştığından, kullanıcı/şifre/port bilgilerinin doğru olduğundan emin olun. Docker’da `db` servisi hazır olmadan API başlamasın diye bekleme komutu eklenmiştir.
- Redis bağlantı hatası: Redis’in 6379 portundan erişilebilir olduğundan emin olun (Docker’da `redis` servisi).
- Alembic şema tutmuyor: `alembic upgrade head` çalıştırın; model değiştiyse `alembic revision --autogenerate` ile yeni revizyon ekleyin.
- OpenAI hatası: `OPENAI_API_KEY` tanımlı ve doğru mu? Yoksa sistem otomatik `DummyAIClient`’a geri düşer.

