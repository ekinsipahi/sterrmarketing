"""Turkish: the website pages. The offer (websites) and the page for local businesses.

The trade pages (plumbers, electricians, salons) exist in English only: nobody searches for them in Turkish
(keyword notes). So the local page names the trades itself, and its "links" block, which the site
hides in Turkish, keeps the English keys.

Written for Turkish searchers, not translated line by line; the shapes mirror en_web.py exactly. Prices are in
lira and shown "+ KDV". A plan starts with a message and an invoice here, not with an online payment, which is
why the last question of the websites page is answered differently from the English one.

Google's own Turkish words are used for its local ranking factors: alaka düzeyi, mesafe, belirginlik."""

PAGES = {
    # ------------------------------------------------------------------------------------------------
    "websites": {
        "offer": "webplans",
        "title": "Müşteri Getiren Kurumsal Web Sitesi Yaptırmak",
        "description": "Küçük işletmeler için web sitesi: baştan sona biz kurarız; reklam, CRM, Google ve yapay zekâ görünürlüğüyle müşteriyi getiririz. Aylık {w_spark} + KDV.",
        "eyebrow": "Web sitesi + müşteri kazanımı",
        "hero_cta": "Planları görün: aylık {w_spark} + KDV",
        "h1": ("Web sitesi yaptırmak işin kolay kısmı. ", "Biz müşteriyi de getiriyoruz."),
        "lede": "Küçük işletmelerin çoğunun web sitesi güzel görünür ve kimseyi getirmez. Web tasarım ajansı olarak sitenizi ilk satırdan yayına kadar biz kurarız, "
                "her ay doğru insanları siteye yönlendiririz, her talebi bir CRM'de toplarız ve insanların artık sorduğu yerlerde bulunmanızı sağlarız: Google, Haritalar ve ChatGPT gibi yapay zekâ yanıtları.",
        "points": ["Sizin için, baştan sona kurulur", "Talep getiren reklam ve içerik", "90 günde müşteri gelmezse paranız iade."],
        "what_title": ("Ne alırsınız, ", "gerçekleştiği sırayla."),
        "what": [
            ("Yazılmış ve kurulmuş web siteniz", "Tasarım, metinler, sayfalar, WhatsApp ve arama düğmeleri; kendi alan adınızda. Siz incelersiniz; tek satır yazmazsınız."),
            ("Sizin için kurulmuş bir CRM", "Her arama, mesaj ve talep tek listeye düşer: kim sordu, ne için, ne zaman. Kimse unutulmaz."),
            ("Her ay ziyaretçi", "Sattığınız şeyi arayan insanlara yönelik reklam ve içerik. Reklam bütçesi doğrudan platformlara ödenir."),
            ("Google'da, Haritalar'da ve yapay zekâ yanıtlarında görünürlük", "İşletmeniz; Google, Google Haritalar ve ChatGPT gibi asistanlar onu bulabilsin, anlayabilsin ve önerebilsin diye kurulur."),
            ("Okuyabileceğiniz bir rapor", "Talepler, talep başına maliyet, ne işe yaradı, sırada neyi değiştiriyoruz. Her ay."),
        ],
        "ai_title": ("İnsanlar kimi arayacağını ", "yapay zekâya sormaya başladı."),
        "ai_text": "“Yakınımda iyi bir aile diş hekimi kim?” sorusu eskiden Google'a yazılırdı. Şimdi ChatGPT'ye, Gemini'ye ve Google'ın en "
                   "üstündeki yanıt kutusuna da soruluyor. Bu yanıtlar, internetin sizin hakkınızda söylediklerinden kurulur: siteniz, "
                   "Google İşletme Profiliniz, yorumlarınız, sizden söz eden yerler. Hepsini, yanıt siz olabilesiniz diye kurarız.",
        "human_title": ("Yapay zekâ site kurucusu değil. ", "Sonucun hesabını veren insanlar."),
        "human_text": "Bir yapay zekâ aracı size beş dakikada bir sayfa verir. Müşterinizin kim olduğunu çözmez, reklamlarınızı yürütmez, "
                      "telefon görünümünde arama düğmesinin bozulduğunu fark etmez, talepler düştüğünde sizi aramaz. Biz yapay zekâyı araç olarak kullanırız. "
                      "Sisteminizi insanlar planlar, kurar ve yürütür; hesabını da insanlar verir.",
        "refund_title": ("Müşteri gelmedi mi? ", "Paranızı geri alırsınız."),
        "refund_text": "Site ve çevresindeki sistem, işletmenize müşteri getirmek için vardır. İlk 90 günde getirmezse ödediğinizi iade ederiz. Yardım edemediğimiz bir müşteriyi tutmaktansa parayı geri vermeyi tercih ederiz.",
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
        "trades": ["local", "plumbers", "electricians", "salons"],
        "faqs": [
            ("Küçük bir işletme için web sitesi yaptırmak sizde ne kadar tutar?", "Planlar aylık {w_spark} + KDV ile başlar. Buna web sitesi, CRM kurulumu ve müşteri getiren aylık çalışma dahildir. Reklam bütçesi ayrıdır ve platformlara ödenir."),
            ("Yalnızca siteyi mi kuruyorsunuz, müşteri de getiriyor musunuz?", "İkisi de. Site başlangıçtır. Onu talebe çeviren; reklam, içerik ve takipten oluşan aylık sistemdir."),
            ("“Yapay zekâ yanıtlarında bulunmak” pratikte ne demek?", "Sitenizi ve işletme kayıtlarınızı, ChatGPT gibi asistanlar ve Google'ın yapay zekâ yanıtları kim olduğunuzu, ne yaptığınızı ve nerede olduğunuzu okuyabilsin diye düzenleriz. O yanıtlarda kimse yer sipariş edemez; biz sizi, önermesi kolay olan yaparız."),
            ("Müşteri gelmezse ne olur?", "Sistem ilk 90 günde işletmenize müşteri getirmezse ödediğinizi iade ederiz."),
            ("Site ve veriler kimin?", "Sizin. Site kendi alan adınızdadır; reklam hesaplarınız ve CRM verileriniz de sizde kalır."),
            ("Bu yalnızca klinikler için mi?", "Hayır. Örnekler klinik, çünkü oradan başladık. Aynı sistem, taleple yaşayan her yerel işletme ve hizmet işletmesi için çalışır."),
            ("Başlamak için brif ya da form doldurmam gerekiyor mu?", "Hayır. Planınızı seçip bize yazmanız yeter. Faturanızı keser, geri kalan her şeyi sizinle e-posta ve WhatsApp üzerinden ayarlarız. Önce konuşmak isterseniz yine bize yazın."),
        ],
        "related": ["local", "g_cost", "about"],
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
             "keys": ["plumbers", "electricians", "salons"]},
            {"kind": "webplans"},
            {"kind": "callout", "title": "Müşteri gelmedi mi? Paranızı geri alırsınız.",
             "text": "Site ve çevresindeki sistem, işletmenize müşteri getirmek için vardır. İlk 90 günde getirmezse ödediğinizi iade ederiz."},
            {"kind": "work"},
            {"kind": "prose", "title": ("Kimsenin size satamayacağı şey, ", "kim ne derse desin."),
             "paras": [
                 "Google Haritalar'da birinci sırayı kimse satın alamaz, bir yapay zekâ yanıtında adınızın geçmesini de kimse sipariş edemez. Sıra sözü veren, başka bir şey satıyordur. Yapılabilecek olan, bu sistemlerin ödüllendirdiği iştir: eksiksiz ve doğru bir profil, müşterinin sorusunu yanıtlayan bir site, gelmeye devam eden gerçek yorumlar ve işletmenizin geçtiği her yerde aynı bilgiler.",
                 "Bu iş heyecan verici değildir, ama işin çoğu budur. Gerisi reklamdır. Berber reklamı da, kuaför reklamı da, klinik reklamı da aynı işi görür: yavaş iş birikirken, bugün arayan insanlara bugün görünmek için ödeme yaparsınız.",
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
