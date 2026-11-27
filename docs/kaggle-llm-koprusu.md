# Kaggle LLM işçi köprüsü

Bu köprü, Kaggle Notebook'u kalıcı bir HTTP model sunucusu gibi kullanmaz.
Notebook, geçici bir GPU işçisi olarak yerel API'den bir işi çeker, sonucu
geri yazar ve sonraki işi bekler. Bu nedenle öğretmen tarafından başlatılan
denemeler, kısa batch işlemleri ve model davranışı incelemesi için uygundur;
anlık öğrenci sohbeti için uygun değildir.

## Sunum için çalışma akışı

```mermaid
sequenceDiagram
    participant U as Yerel uygulama
    participant A as Yerel API
    participant K as Kaggle GPU işçisi

    U->>A: LLM görevi oluşturur
    K->>K: Modeli bir kez yükler
    loop İşçi çalıştığı sürece
        K->>A: Bekleyen görev var mı?
        A-->>K: İstem ve iş kimliği
        K->>K: Yüklü modelle yanıt üretir
        K->>A: Sonucu geri yazar
    end
    A-->>U: Görev durumu ve sonuç
```

Bu düzende her görevde model yeniden yüklenmez. Kaggle işçisi başladığında
model GPU belleğine bir kez alınır; sonraki görevler aynı yüklü modelle
çalışır. Yerel uygulama görevi asenkron olarak oluşturur, sonra işin durumunu
ve tamamlanmış sonucunu yerel API'den alır.

`Save Version` günlük istek akışının parçası değildir. Yalnız işçi kodu,
model seçimi veya Secret'lar değiştiğinde ya da Kaggle çalışması sonlandığında
yeni sürüm başlatmak için kullanılır. Çalışma devam ettiği sürece işçi görev
çekmeye devam eder. Kaggle oturumunun süre ve erişilebilirlik sınırları
nedeniyle bu tasarım denetimli yerel pilot içindir; kesintisiz üretim modeli
sunucusu değildir.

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

Kaggle işçisinin erişeceği dar ara geçidi ayrıca başlatın. Bu servis sadece
makinenin kendisinde `127.0.0.1:8787` dinler ve yalnız iki işçi rotasını API'ye
iletir; öğretmen, öğrenci, OpenAPI ve veritabanı rotalarını iletmez:

```bash
docker compose -f docker-compose.yml -f docker-compose.kaggle.yml up -d kaggle-bridge
curl -i http://127.0.0.1:8787/v1/kaggle-llm/worker/jobs/next
```

Son komut, token gönderilmediği için `403` dönmelidir. Bu, ara geçidin ana
uygulama yerine yalnız işçi sınırını gördüğünü doğrular.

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

- `ERISTEM_BRIDGE_URL`: geçici HTTPS noktasının temel adresi; örneğin
  `https://gecici-ornek.example`
- `ERISTEM_WORKER_TOKEN`: yereldeki `KAGGLE_LLM_WORKER_TOKEN` ile aynı değer

`ERISTEM_BRIDGE_URL` için bir HTTPS tüneli gerekir. Tüneli yerel makinede
başlatın ve **yalnız** loopback ara geçidine hedefleyin:

```bash
cloudflared tunnel --url http://127.0.0.1:8787
```

Komutun ürettiği geçici `https://...trycloudflare.com` adresini
`ERISTEM_BRIDGE_URL` olarak Kaggle Secret'a kaydedin. Tünel komutu açık olduğu
sürece çalışır; notebook veya tünel kapandığında yeni iş alınmaz. Geçici URL,
işçi tokenı veya istem/yanıt Git'e, terminal kaydına ya da ekran görüntüsüne
konmaz. `cloudflared` kurulu değilse önce sağlayıcının resmî kurulum adımıyla
kurulmalıdır; tünel yerine modem yönlendirmesi ya da API portu yayınlama
kullanılmaz.

İşçi, varsayılan olarak `Qwen/Qwen3-14B` temel modelinin doğrulanmış
`40c069…3e18` revision'ını NF4 4-bit ile yükler ve private
`history-tutor-qlora-final-adapter-v1` veri kümesindeki eğitilmiş LoRA
adaptörünü bunun üstüne ekler. Bu, eğitimdeki adaptör ağırlıklarını değiştirmez;
tek T4 üzerinde ölçülmüş çıkarım yapılandırmasıdır. Köprü işi en fazla 80 yeni
token üretir ve ilk token ile tam yanıt gecikmesini ayrı kaydeder. Bu nedenle
görev yanıtları temel modelden değil,
`Qwen/Qwen3-14B@40c069…+history-tutor-qlora-v1-nf4` olarak kaydedilen
eğitilmiş uyarlamadan gelir.

İsteğe bağlı `ERISTEM_MODEL_ID`, `ERISTEM_MODEL_REVISION` ve yalnız gerekliyse
`ERISTEM_ADAPTER_DIR` temel model/adaptör yolunu değiştirir. Bunları değiştiren
bir çalışma, mevcut değerlendirme kanıtının dışına çıkar; önce aynı güvenlik ve
kalite kapılarından geçirilmelidir. İşçi istemi veya yanıtı terminale yazdırmaz.
Notebook oturumu bittiğinde işçi durur; bekleyen iş varsa yerel API durumu
`queued` kalır ve yeni işçi aynı işi tekrar alabilir.

Kaggle CLI/API, notebook koşumlarının durum ve çıktı dosyalarını yönetebilir;
bu köprü ise model yüklüyken işçinin kendi HTTPS isteğiyle işi çekmesini sağlar.
Kaggle'ın Notebook/CLI çıktıları asenkron çalıştığı için tarayıcıda açık bir
notebook tek başına canlı API uç noktası değildir. [Kaggle notebook output
dokümantasyonu](https://github.com/Kaggle/kaggle-cli/blob/main/skills/references/kernels.md)
ve [Kaggle API dokümantasyonu](https://www.kaggle.com/docs/api) bu çalışma
modelini açıklar.
