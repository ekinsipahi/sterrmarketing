"""Turkish: the website pages. The offer (websites) and the page for local businesses.

The trade pages (beauty, salons, plumbers, electricians) exist in English only: nobody searches for them in Turkish
(keyword notes). So the local page names the trades itself, and its "links" block, which the site
hides in Turkish, keeps the English keys.

Written for Turkish searchers, not translated line by line; the shapes mirror en_web.py exactly. Prices are in
lira and shown "+ KDV". A plan starts with a message and an invoice here, not with an online payment, which is
why the last question of the websites page is answered differently from the English one.

Google's own Turkish words are used for its local ranking factors: alaka düzeyi, mesafe, belirginlik."""

PAGES = {
    # ------------------------------------------------------------------------------------------------
    # The offer: a website with the work that brings customers, billed by the month. Named for people who look for
    # a firm to build their site ("web sitesi yapan firmalar"). The plan cards and the work stand on the local page too.
    "websites": {
        "offer": "webplans",
        "title": "Web Sitesi Yapan Firmalar: Siteyi Kuran, Müşteriyi Getiren",
        "description": "Web sitesi yapan firmalar siteyi teslim eder, biz müşteriyi de getiririz: tasarım, metin, reklam, CRM ve aylık rapor tek planda. Aylık {w_spark} + KDV.",
        "eyebrow": "Web tasarım hizmeti, müşterisiyle birlikte",
        "hero_cta": "Planları görün: aylık {w_spark} + KDV",
        "h1": ("Web sitesi yapan firmalar çoktur. ", "Biz müşteriyi de getiriyoruz."),
        "lede": "Web sitesi yapan firmaların çoğunda iş teslimde biter: site güzel durur, telefon çalmaz. Bizde orada başlar. Siteyi yazar, "
                "tasarlar ve yayına alırız; sonra her ay reklam ve içerikle ziyaretçi getiririz. Gelen her talep bir CRM'e düşer, siz de "
                "kaç kişinin aradığını sayabilirsiniz.",
        "points": ["Metni, tasarımı ve kurulumu bizden", "Talep getiren reklam ve içerik", "90 günde müşteri gelmezse paranız iade."],
        "what_title": ("Aylık fiyatın içinde ne var, ", "gerçekleştiği sırayla."),
        "what": [
            ("İnternet sitesi tasarımı ve metinler", "Metinleri yazar, sayfaları tasarlar, arama ve WhatsApp düğmelerini parmağın bulduğu yere koyarız; kendi alan adınızda. Siz okur, neyin yanlış olduğunu söylersiniz."),
            ("Kimseyi unutmayan bir liste", "Bir CRM kurarız. Her arama ve mesaj; kimin, ne için ve ne zaman sorduğuyla birlikte tek yere düşer."),
            ("Ziyaretçi", "Sattığınız şeyi arayan insanlara reklam ve içerik. Reklama harcadığınız para bizden geçmez, doğrudan Google'a ya da Meta'ya gider."),
            ("İnsanların sorduğu yerde bulunmak", "Google, Haritalar ve ChatGPT gibi asistanlar işletmeniz hakkında aynı açık bilgileri görür; biri sorduğunda adınızı verebilsinler diye."),
            ("Her ay bir rapor", "Kaç talep geldi, her biri neye mal oldu, ne işe yaradı ve sırada ne değişecek. Okunmak için yazılır."),
        ],
        "ai_title": ("İnsanlar kimi arayacağını ", "yapay zekâya sormaya başladı."),
        "ai_text": "“Yakınımda iyi bir aile diş hekimi kim?” sorusu eskiden Google'a yazılırdı. Şimdi ChatGPT'ye, Gemini'ye ve Google'ın en "
                   "üstündeki yanıt kutusuna da soruluyor. Bu yanıtlar, internetin sizin hakkınızda söylediklerinden kurulur: siteniz, "
                   "Google İşletme Profiliniz, yorumlarınız, sizden söz eden yerler. Bunları birbiriyle tutarlı hale getiririz; asistan, "
                   "işletmeniz hakkında tek ve açık bir hikâye bulur.",
        "human_title": ("En iyi web tasarım firmaları ", "nasıl ayırt edilir."),
        "human_text": "Teslimden sonrasını sorun. Siteye kim ziyaretçi getirecek, gelen aramaları kim sayacak, telefonda arama düğmesi "
                      "bozulursa kim fark edecek? Beş dakikada sayfa açan bir yapay zekâ aracı bunları yanıtlayamaz. O araçları biz de "
                      "kullanırız; ama siteyi insanlar planlar, kurar ve izler. Hesabını da insanlar verir.",
        "refund_title": ("90 günde müşteri gelmedi mi? ", "Paranız iade."),
        "refund_text": "Site ve çevresindeki sistem, işletmenize müşteri getirmek için vardır. İlk 90 günde getirmezse ödediğinizi iade ederiz.",
        "plans": {
            "spark": {"name": "Kıvılcım", "for": "Bir-iki kanaldan düzenli talep akışı",
                      "items": ["Baştan sona kurulan web siteniz", "CRM'inizin kurulması", "Google, Haritalar ve yapay zekâ görünürlüğü kurulumu", "Google ya da Meta reklamları", "Aylık içerik", "Aylık sonuç raporu"]},
            "momentum": {"name": "İvme", "for": "Aynı anda birkaç kanalda büyüme",
                         "items": ["Kıvılcım'daki her şey", "Google ve Meta reklamları", "Yapay zekâ destekli içerik dağıtımı", "Bölgenize yönelik organik Instagram büyümesi"]},
            "dominance": {"name": "Hakimiyet", "for": "Ülkeler ve diller arasında pazar liderliği",
                          "items": ["İvme'deki her şey", "Size ayrılmış içerik ekibi", "Haftalık rapor ve görüşme"]},
        },
        "work": [
            ("dentaltourism.tr", "https://dentaltourism.tr/", "img/dentaltourism.webp", "16 dilde talep alan bir hasta platformu."),
            ("drdevrim.com", "https://drdevrim.com/", "img/drdevrim.webp", "Randevu ve WhatsApp bağlantılı, çok dilli bir diş kliniği sitesi."),
            ("devrimbirikensipahi.com.tr", "https://devrimbirikensipahi.com.tr/", "img/devrimbirikensipahi.webp", "Yerel hastalar için kurulmuş bir klinik sitesi."),
        ],
        "trades_title": ("Mesleğinize göre yazılır, ", "“işletmeler” için değil."),
        "trades_lead": "Bir tesisatçının müşterisi ile bir kuaförün müşterisi farklı arar, sayfadan da farklı şeyler bekler. Neyin değiştiğini aşağıda tek tek anlatıyoruz.",
        "trades": ["local", "beauty", "salons", "plumbers", "electricians"],
        "faqs": [
            ("Firma web sitesi kurma işi sizde ne kadar tutar?", "Planlar aylık {w_spark} + KDV ile başlar. Web sitesi, CRM'in kurulması ve müşteri getiren aylık çalışma bunun içindedir. Reklama harcadığınız para ayrıdır ve platformlara ödenir."),
            ("Aylık ödemek, siteyi tek seferde yaptırmaktan ucuz mu?", "Yalnızca sayfaları sayarsanız hayır; tek seferlik kurulum birkaç yılda daha ucuza gelebilir. Aylık plan, onun size bıraktığı bakımı ve ziyaretçi getiren çalışmayı da karşılar."),
            ("Metinleri benim mi yazmam gerekiyor?", "Hayır, biz yazarız. Siz işletmeyi anlatır, taslağı okur ve neyin yanlış olduğunu söylersiniz."),
            ("“Yapay zekâ yanıtlarında bulunmak” pratikte ne demek?", "Kim olduğunuz, ne yaptığınız ve nerede olduğunuz; sitenizde ve işletme kayıtlarınızda aynı biçimde, asistanların okuyabileceği gibi yazar. O yanıtlarda kimse yer sipariş edemez. Biz sizi önermesi kolay bir işletme yaparız."),
            ("Müşteri gelmezse ne olur?", "Sistem ilk 90 günde işletmenize müşteri getirmezse ödediğinizi iade ederiz."),
            ("Site ve veriler kimin?", "Sizin. Alan adı, reklam hesapları ve CRM verileri sizindir, sizde kalır."),
            ("Yalnızca kliniklere mi site yapıyorsunuz?", "Hayır. Örnekler klinik, çünkü oradan başladık. Aynı sistem, taleple yaşayan her işletmeye uyar. Sizinkine uyup uymadığından emin değilseniz önce bize sorun."),
            ("Başlamak için brif ya da form doldurmam gerekiyor mu?", "Hayır. Planınızı seçip bize yazmanız yeter. Faturanızı keser, geri kalan her şeyi sizinle e-posta ve WhatsApp üzerinden ayarlarız. Önce konuşmak isterseniz yine bize yazın."),
        ],
        "related": ["local", "g_cost", "marketing"],
    },
    # ------------------------------------------------------------------------------------------------
    "local": {
        "offer": "webplans",
        "title": "Yerel İşletme Web Sitesi + Google Haritalar'da Görünürlük",
        "description": "Yerel işletme web sitesi ve telefonu çaldıran kısım: Google İşletme Profili, Google Haritalar, yorumlar ve yapay zekâ yanıtları. Aylık {w_spark} + KDV.",
        "eyebrow": "Yerel işletmeler için web sitesi",
        "h1": ("Yerel işletmeler için ", "telefonu çaldıran web sitesi."),
        "lede": "Yerel müşteri uzun uzun gezinmez. “Yakınımda” diye arar, Google Haritalar'da üç isme bakar, birkaç yorum okur ve birini arar. "
                "Yerel işletme web sitenizi kurar, çevresindeki her şeyi de düzenleriz: Google İşletme Profiliniz, yorumlarınız, yapay zekâ "
                "asistanlarının sizi nasıl okuduğu. Aranan o tek işletme siz olun diye.",
        "points": ["Arama, mesaj ve randevu için kurulmuş bir site", "Google İşletme Profili kurulur ve güncel tutulur", "90 günde müşteri gelmezse paranız iade."],
        "blocks": [
            {"kind": "list", "title": ("Yerel müşteri ", "dört yerde karar verir."),
             "lead": "Çoğu yerel işletme bunlardan yalnızca biriyle ilgilenir. Müşteri dördüne de bir dakikadan kısa sürede bakar.",
             "items": [
                 ("Harita", "Çoğu insan, Google'ın haritada gösterdiği birkaç işletme arasından seçer. Google, bunları alaka düzeyine, mesafeye ve belirginliğe göre sıraladığını söylüyor."),
                 ("Google İşletme Profiliniz", "Çalışma saatleri, fotoğraflar, hizmetler, yorumlar ve arama düğmesi. Birçok müşteri için vitrininizin tamamı budur."),
                 ("Web siteniz", "Titiz müşteri gelip burada kontrol eder: bu işi yapıyor musunuz, benim semtime geliyor musunuz, fiyatı ne, size şimdi nasıl ulaşırım."),
                 ("Bir yapay zekâ yanıtı", "“Semtimde iyi bir elektrikçi kim?” sorusu artık asistanlara da soruluyor. Yanıtı sitenizden, profilinizden ve yorumlarınızdan çıkarırlar."),
             ]},
            {"kind": "list", "title": ("Neyi kurarız, ", "neyi sürdürürüz."),
             "items": [
                 ("Web sitesi", "Her hizmet ve hizmet verdiğiniz her bölge için bir sayfa, her ekranda arama ve WhatsApp düğmesi, teklif ya da randevu istemenin açık bir yolu."),
                 ("Google İşletme Profili optimizasyonu", "Doğru ana kategori, eksiksiz hizmet listesi, gerçek fotoğraflar, doğru çalışma saatleri, hizmet verdiğiniz bölgeler ve düzenli güncellemeler."),
                 ("Doğru biçimde istenen yorumlar", "Kısa bir bağlantı ve basit bir alışkanlık: memnun kalan her müşteriden yorum isteyin. Yorumu asla biz yazmayız, karşılığında da hiçbir şey önermeyiz."),
                 ("Yapay zekânın okuyabildiği bilgiler", "Sitenizde ve kayıtlarınızda aynı bilgiler, aynı sözcüklerle yer alır; asistanlar kim olduğunuzu, ne yaptığınızı ve nerede olduğunuzu ayırt edebilsin diye işaretlenir."),
             ]},
            {"kind": "links", "title": ("Meslek meslek: ", "müşterileriniz neye bakar."),
             "lead": "Ayrıntılar mesleğe göre değişir. Bu sayfalar onları tek tek ele alır.",
             "keys": ["beauty", "salons", "plumbers", "electricians"]},
            {"kind": "webplans"},
            {"kind": "callout", "title": "Müşteri gelmedi mi? Paranızı geri alırsınız.",
             "text": "Site ve çevresindeki sistem, işletmenize müşteri getirmek için vardır. İlk 90 günde getirmezse ödediğinizi iade ederiz."},
            {"kind": "work"},
            {"kind": "prose", "title": ("Kimsenin size satamayacağı şey, ", "kim ne derse desin."),
             "paras": [
                 "Google Haritalar'da birinci sırayı kimse satın alamaz, bir yapay zekâ yanıtında adınızın geçmesini de kimse sipariş edemez. Sıra sözü veren, başka bir şey satıyordur. Yapılabilecek olan, bu sistemlerin ödüllendirdiği iştir: eksiksiz ve doğru bir profil, müşterinin sorusunu yanıtlayan bir site, gelmeye devam eden gerçek yorumlar ve işletmenizin geçtiği her yerde aynı bilgiler.",
                 "Bu iş heyecan verici değildir, ama işin çoğu budur. Gerisi reklamdır. Berber reklamı da, kuaför reklamı da, klinik reklamı da aynı işi görür: yavaş iş birikirken, bugün arayan insanlara bugün görünmek için ödeme yaparsınız. Dükkânınızı daha açmadıysanız sıra başkadır: önce belge, sonra dükkân, sonra müşteri. Bir salon için bunu [güzellik salonu açmak](g_salon) rehberinde adım adım yazdık.",
             ],
             "to": "g_maps", "to_label": "Okuyun: işletmenizi Google Haritalar'a nasıl eklersiniz"},
        ],
        "faqs": [
            ("Hangi yerel işletmelerle çalışıyorsunuz?", "Kendi bölgesinden gelen taleplerle yaşayan her işletmeyle: tesisatçı, elektrikçi, kuaför, berber, güzellik salonu, klinik, oto servis, restoran. Sistem hepsinde aynıdır; ayrıntılar mesleğe göre değişir."),
            ("Google İşletme Profilim zaten var. Yetmez mi?", "Başlangıçtır. Profil, sizi haritada bulanları getirir. Web sitesi, aramadan önce kontrol edenleri ikna eder; reklamların ve yapay zekâ yanıtlarının gösterdiği yer de orasıdır."),
            ("Beni Google Haritalar'da en üste çıkarabilir misiniz?", "Kimse sıra sözü veremez. Google, yerel sonuçların alaka düzeyine, mesafeye ve belirginliğe bağlı olduğunu söylüyor. Biz değiştirebileceğiniz ikisi üzerinde çalışırız: profilinizin ve sitenizin insanların aradığıyla ne kadar örtüştüğü ve işletmenizin internette ne kadar tanındığı."),
            ("Yorum yazıyor ya da satın alıyor musunuz?", "Asla. Gerçek müşterilerinizden yorum istemenin basit bir yolunu kurarız, gelen yorumları yanıtlamanıza da yardım ederiz."),
            ("İşim Instagram'dan ya da tavsiyeyle geliyor. Yine de site gerekir mi?", "Onlar işlemeye devam eder. Site ve profil, sizi henüz tanımayan ve tam şu anda arayan insanları ekler."),
            ("Fiyatı ne kadar?", "Planlar aylık {w_spark} + KDV ile başlar; siteyi, profil çalışmasını, CRM'inizin kurulmasını ve müşteri getiren aylık çalışmayı kapsar. Reklam bütçesi ayrıdır ve platformlara ödenir."),
        ],
        "related": ["websites", "g_maps", "g_cost"],
    },
}
