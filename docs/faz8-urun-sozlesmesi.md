# Faz 8 ürün sözleşmesi

Bu sözleşme, tek bilgisayardaki kontrollü yerel pilotta öğrenci soru kitabı
ve kaynaklı öğretmen asistanının davranış sınırını tanımlar. Soru metni,
cevap anahtarı, öğrenci girdisi ve özel kabul kayıtları bu belgede yer almaz.

## Kapsam ve mod ayrımı

Soru kitabı, yalnız öğretmen incelemesinden geçmiş soruları tek tek açar.
Öğrenci konu, test ve soru seçebilir; önceki/sonraki soru ile ilerleyebilir.
Bu çalışma akışı ile süreli prova birbirinden ayrıdır:

- Soru kitabında öğrenci seçimini taslak olarak yapar ve isterse kaynaklı
  asistanla birlikte düşünür.
- Süreli prova, yanıtı yalnız prova bitince değerlendirir. Yanlış veya boş
  yanıt için kaynak kanıtı varsa iki aşamalı koçluk açılır; doğru yanıt için
  yanlış-yanıt koçluğu açılmaz.

## Koçluk davranışı

1. Öğrenci kararsız kaldığında **Takıldım, birlikte çözelim** ile asistanı
   açar. İlk ipucu soru köküne yönelir ve doğru şıkkı veya cevap anahtarını
   açıklamaz.
2. Asistanın erken turları, yalnız soru için onaylanmış MEB kanıtına bağlı tek
   bir düşünme sorusu üretir. Kanıt yetersizse kaynaklı çözüm yerine güvenli
   çekimserlik bildirir.
3. Öğrenci seçimini ve gerekçesini ilerleyen turlarda kaynakla denetlemeyi
   isteyebilir. Açıklama, ancak koçluk akışının izin verdiği son aşamada ve
   doğrulanmış yanıt anahtarıyla yapılır.
4. Yerel LLM yalnız kapalı değerlendirme kabulünden sonra ayrıca etkinleştirilir.
   Kullanılamazsa veya çıktısı erken cevap içerirse deterministik, kaynak bağlı
   koçluğa dönülür.

## Erişilebilirlik ve ses

Soru metni ve bütün seçenekler görünür metin olarak kalır. Klavye, ekran
okuyucu, dokunmatik gezinme ve yerel ses birbirinin alternatifi değildir;
öğrenci bunlardan herhangi biriyle ilerleyebilir. Sesli okuma durdurulabilir,
tekrar başlatılabilir ve bölüm bazında dinlenebilir. Yerel ses yoksa görünür
metin ve ekran okuyucu akışı çalışmaya devam eder.

Kabul edilmiş, paket/metin/model sürümüne bağlanmış Nisan Kumru sesi yoksa
Piper kullanılır. Dinleyici kabulü veya kullanım hakkı olmayan ses varlığı
öğrenci yoluna bağlanmaz.

## Veri ve geri dönüş

Soru kitabı koçluğu, ham öğrenci mesajını kalıcı kayda yazmaz. Geçici koçluk
durumu yalnız soru kimliği, kaynak sürümü, aşama ve son seçim bilgisini içerir.
Öğrenci **Konuşmayı sil** ile kendi sorusundaki bu geçici durumu silebilir;
silme başka soru, kaynak veya prova kaydını etkilemez. Süreli prova için ayrı
veri silme denetimi geçerlidir.

## Etkinleştirme sınırı

Bir soru ancak kullanım izni, erişilebilir görsel denetimi, insan onaylı MEB
kanıt demeti ve cevap anahtarı izolasyonu birlikte kayıtlıysa öğrenciye
açılabilir. Uygulama, kaynak checksum'ına bağlı öğretmen kullanım-hakkı kaydı
olmadan kaynak denetiminden geçmiş soruyu bile öğrenci kataloğuna almaz.
Kayıt, öğretmen inceleme ekranında hak sahibi/yetkili kurum, yetki referansı,
inceleme notu ve doğrulama beyanıyla tutulur.
Kaynak sürümüne bağlı tarih alan uzmanı kabulü de ayrıca zorunludur;
uzman soru kapsamını, MEB kanıt sınırlarını ve koçluk sınırlarını birlikte
kayıt altına alır.
Fine-tune LLM, yeni RAG kapsamı ve Nisan Kumru sesi; kapalı kalite
değerlendirmesi, alan uzmanı kabulü ve gerçek erişilebilirlik görevleri
tamamlanmadan etkinleştirilmez.
