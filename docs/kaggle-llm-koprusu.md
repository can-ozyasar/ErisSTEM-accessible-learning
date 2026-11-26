# Kaggle LLM işçi köprüsü

Bu köprü, Kaggle Notebook'u kalıcı bir HTTP model sunucusu gibi kullanmaz.
Notebook, geçici bir GPU işçisi olarak yerel API'den bir işi çeker, sonucu
geri yazar ve sonraki işi bekler. Bu nedenle öğretmen tarafından başlatılan
denemeler, kısa batch işlemleri ve model davranışı incelemesi için uygundur;
anlık öğrenci sohbeti için uygun değildir.

## Sınırlar

- Varsayılan olarak kapalıdır.
- Öğrenci koçluğu bu köprüyü çağırmaz; mevcut deterministik koçluk değişmez.
- Bir iş oluşturulurken `external_processing_confirmed: true` açıkça
  gönderilmelidir.
- İşçi tokenı sadece ortam değişkeninde ve Kaggle Secret'ta tutulur; Git'e,
  notebook koduna veya tarayıcı istemcisine yazılmaz.
- Kaggle, pilot bilgisayarın `localhost` adresine erişemez. Gerekirse yalnız
  `/api/v1/kaggle-llm/worker/*` rotalarını ileten, geçici HTTPS erişim noktası
  gerekir. Tüm uygulama API'sini veya PostgreSQL'i dışarı açmayın.

## Yerel yapılandırma

Yerel ortamda rastgele, uzun bir işçi tokenı üretip yalnız çalışma ortamına
verin:

```bash
export KAGGLE_LLM_BRIDGE_ENABLED=true
export KAGGLE_LLM_WORKER_TOKEN='yalnız-yerel-gizli-deger'
docker compose up -d --build api
```

API iş oluşturma rotası yalnız öğretmen/yönetici rolü ister:

```http
POST /api/v1/teacher/kaggle-llm/jobs
X-Role: teacher
Content-Type: application/json

{
  "prompt": "Yalnız kısa bir yönlendirici soru üret.",
  "max_tokens": 96,
  "external_processing_confirmed": true
}
```

Durum ve sonuç `GET /api/v1/teacher/kaggle-llm/jobs/{id}` ile alınır. İş
tamamlandığında yanıt `text` alanında görünür. `DELETE` aynı işi, saklanan
istem ve yanıtıyla birlikte siler.

## Kaggle Notebook

Private GPU notebook'a
[kaggle_llm_worker.py](../experiments/kaggle/kaggle_llm_worker.py) dosyasını
yükleyin veya içeriğini tek hücre olarak çalıştırın. Kaggle Secrets'a aşağıdaki
iki değer eklenir:

- `ERISTEM_BRIDGE_URL`: geçici HTTPS noktasının `/api` son ekini de içeren
  temel adresi; örneğin `https://gecici-ornek.example/api`
- `ERISTEM_WORKER_TOKEN`: yereldeki `KAGGLE_LLM_WORKER_TOKEN` ile aynı değer

İsteğe bağlı `ERISTEM_MODEL_ID`, varsayılan `Qwen/Qwen3-14B` yerine Kaggle
ortamında erişilebilen modeli seçer. İşçi istemi veya yanıtı terminale
yazdırmaz. Notebook oturumu bittiğinde işçi durur; bekleyen iş varsa yerel API
durumu `queued` kalır ve yeni işçi aynı işi tekrar alabilir.

Kaggle CLI/API, notebook koşumlarının durum ve çıktı dosyalarını yönetebilir;
bu köprü ise model yüklüyken işçinin kendi HTTPS isteğiyle işi çekmesini sağlar.
Kaggle'ın Notebook/CLI çıktıları asenkron çalıştığı için tarayıcıda açık bir
notebook tek başına canlı API uç noktası değildir. [Kaggle notebook output
dokümantasyonu](https://github.com/Kaggle/kaggle-cli/blob/main/skills/references/kernels.md)
ve [Kaggle API dokümantasyonu](https://www.kaggle.com/docs/api) bu çalışma
modelini açıklar.
