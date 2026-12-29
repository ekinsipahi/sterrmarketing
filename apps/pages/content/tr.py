"""Turkish pages. Written for Turkish searchers, not translated line by line; the shapes mirror en.py exactly
(same keys, same nesting, same number of blocks, rows, items and questions on every page).
The website pages are in tr_web.py, the guides in tr_guides.py and the one on opening a beauty salon, which only Turkish
has, in tr_salon.py; this file holds the rest and joins them.

Placeholders are the same as in en.py: {p_starter} {p_rising} {p_pro} (package prices, US dollars),
{r_starter} {r_rising} {r_pro} (typical follower ranges), {w_spark} {w_momentum} {w_dominance} (website plan
prices, in lira; shown "+ KDV"). The website plans are not paid online in Turkish: the visitor writes to us and
is invoiced.

House rules are those of en.py: numbers are typical ranges; likes, comments and views are only sold inside
packages; nobody chooses which posts get attention or which country followers come from; we never ask for the
password of an Instagram or TikTok account (an account here has its own, so say which one is meant); the delivery
network is "kendi ağımız"; no reply-time promise; no customer counts or invented reviews.

A block may carry "id" (an anchor other pages link to) and "to" + "to_label" (a button to another page)."""
from . import tr_guides, tr_salon, tr_web

CHROME = {
    "nav": {"home": "Ana sayfa", "promotion": "Instagram", "tiktok": "TikTok", "marketing": "İşletmeler için Instagram",
            "influencer": "İçerik üreticileri için",
            "websites": "Web sitesi", "local": "Yerel işletmeler", "plumbers": "Tesisatçılar", "electricians": "Elektrikçiler",
            "salons": "Kuaför ve berberler", "beauty": "Güzellik salonları", "guides": "Rehberler", "g_followers": "Instagram'da büyümek",
            "g_influencer": "Influencer nasıl olunur", "g_maps": "Google Haritalar", "g_cost": "Bir site kaça çıkar",
            "g_salon": "Güzellik salonu açmak", "contact": "İletişim", "about": "Hakkımızda", "terms": "Koşullar", "privacy": "Gizlilik"},
    "skip": "İçeriğe geç",
    "menu": "Menü",
    "close": "Kapat",
    "theme_to_light": "Açık temaya geç",
    "theme_to_dark": "Koyu temaya geç",
    "account": "Hesabım",
    "start": "Başla",
    "start_from": "Ayda {p_starter} ile başlayın",
    "tagline": "Yerel işletmelere Google Haritalar, web sitesi ve yapay zekâ yanıtlarıyla müşteri; Instagram ve TikTok'a gerçek insanlar.",
    "buybar": "Paketler ayda {p_starter} fiyatla başlar",
    "footer_social": "Instagram ve TikTok",
    "footer_websites": "Web siteleri",
    "footer_company": "Şirket",
    "footer_contact": "Bize ulaşın",
    "footer_legal": "Sterr Marketing, Sterr Technologies OÜ tarafından işletilir. Sicil numarası 17591465, Tornimäe tn 5, 10145 Tallinn, Estonya. Ödemeleri Stripe alır.",
    "google_reviews": "Google yorumlarımızı okuyun",
    "google_profile": "Google İşletme Profilimiz",
    "instagram_founder": "Instagram'da Dt. Ekin Sipahi",
    "whatsapp": "WhatsApp",
    "write_to_us": "Bize yazın",
    "faq_title": "İlk sorulan sorular",
    "related_title": "Okumaya devam edin",
    "breadcrumb_home": "Ana sayfa",
    "consent_text": "Hangi sayfaların işe yaradığını görmek için ziyaretleri Google Analytics ile saymak istiyoruz. Siz kabul etmedikçe hiçbir şey sayılmaz.",
    "consent_yes": "Kabul ediyorum",
    "consent_no": "Hayır, teşekkürler",
    "not_found_title": "Bu sayfa burada değil.",
    "not_found_text": "Adres değişmiş olabilir. En çok aranan sayfalar şunlar:",
    "lang_switch": "English",
    "plans_title": ("Bir ay, ", "üç boy."),
    "plans_lead": "Her paket aynı hizmettir, yalnızca gücü farklıdır: takipçi, beğeni, yorum ve izlenme birlikte, aynı gerçek insanlardan gelir.",
    "audience_section": ("Ödemeden önce bilin: ", "sizi gerçekte kim görecek."),
    "audience_section_lead": "Çoğu hizmet bunu gizler. Biz yayımlıyoruz; çünkü yanlış kitleden gelen bir takipçi, hiç gelmemiş bir takipçiden daha az işinize yarar.",
    "audience_points": ["Ağımızın son 30 gününden alınır.", "Ülkeyi kimse seçmez: gelen kitle budur.", "Kitlenizin dili burada küçük görünüyorsa önce bize yazın."],
    "closing_title": ("Hazır olduğunuzda başlayın. ", "Üç adım yeter."),
    "closing_text": "Paketi seçin, Google ile ya da e-postanızla hesabınızı açın, ödemeyi Stripe'ta yapın; Instagram ya da TikTok kullanıcı adınızı da orada yazarsınız. Dilediğiniz gün hesabınızdan iptal edersiniz.",
    "closing_web_title": ("Planlara bakın ", "ya da önce bize sorun."),
    "closing_web_text": "Bir plan seçip bize yazın, faturayla başlayalım; ya da önce WhatsApp'tan işletmenizi anlatın. İkisinde de yazdığınızı bir insan okur.",
    "closing_web_cta": "Planları görün: aylık {w_spark} + KDV",
    "web_plans_title": ("Üç plan. ", "Hepsi web sitenizle başlar."),
    "web_plans_lead": "Aylıktır. Reklam bütçesi ayrıdır; doğrudan Google'a ya da Meta'ya ödenir.",
    "web_start": "{name} ile başla",
    "web_ask": "{name} planını sorun",
    "web_start_note": "Önce hesabınız, sonra Stripe'ta güvenli ödeme. Aylık faturalanır, dilediğiniz an iptal edersiniz.",
    "web_ask_note": "Fiyatlar aylıktır ve + KDV'dir. Bize yazın, faturayla başlayalım.",
    "web_canceled": "Ödemeden ayrıldınız, hiçbir ücret alınmadı.",
    "web_hero_points_title": "Her planda olanlar",
    "work_title": ("Karar vermeden önce ", "açıp bakabileceğiniz işler."),
    "work_lead": "Bunlar bizim kurduğumuz ve işlettiğimiz siteler. Açıp gezin, sonra müşterilerimizin Google'da hakkımızda yazdıklarını okuyun.",
    "founder_eyebrow": "Bu işin arkasında kim var",
    "founder_title": ("Başında, ", "yazabileceğiniz biri var."),
    "founder_text": "Sterr Marketing'i 2026'da Dt. Ekin Sipahi kurdu; kendisi diş hekimidir. Bu sitede gördüğünüz klinik "
                    "sitelerini ve hasta platformunu ekibimiz kurdu ve işletiyor; Instagram ve TikTok büyütme işini ise bizzat kendisi "
                    "yürütüyor. Aklınıza takılan bir şey varsa, herhangi bir ödeme yapmadan önce ona Instagram'dan yazın.",
    "founder_role": "Kurucu",
    "verify_title": "Güvenmeden önce bizi kontrol edin",
    "verify_items": [
        ("Şirket", "Sterr Technologies OÜ, Tallinn, Estonya (AB). Sicil numarası 17591465."),
        ("Kuruluş", "2026"),
        ("Ödemeler", "Stripe alır. Kartınızı biz hiç görmeyiz."),
        ("Hesabınız", "Yalnızca kullanıcı adınız yeter. Burada kimse sizden Instagram ya da TikTok şifrenizi istemez."),
    ],
    # Bir platformun paket sayfasından ötekine giden yol (satın alma kutusunun sonunda).
    "other_platform": {"instagram": "Hesabınız TikTok'ta mı? Oradaki paketlere bakın",
                       "tiktok": "Hesabınız Instagram'da mı? Oradaki paketlere bakın"},
    # Paket sayfasının schema.org serviceType değeri: tek platform ya da ikisi (ana sayfa, içerik üreticileri).
    "service_type": {"instagram": "Instagram tanıtımı", "tiktok": "TikTok tanıtımı", "both": "Instagram ve TikTok tanıtımı"},
    # Cloudflare'ın bot kontrolü, sayfanın altındaki kutusunda (apps/core/turnstile.py).
    "ts_title": "Kısa bir kontrol",
    "ts_wait": "İnsan olduğunuz kontrol ediliyor. Basışınız birazdan iletilir.",
    "ts_ask": "İnsan olduğunuzu göstermek için kutuyu işaretleyin. Basışınız hemen ardından iletilir.",
    "ts_error": "Güvenlik kontrolü yüklenemedi. Sayfayı yenileyin ya da bize WhatsApp'tan yazın.",
    # --- guides -------------------------------------------------------------------------------------
    "guide_by": "Yazan",
    "guide_role": "Kurucu, Sterr Marketing",
    "guide_published": "Yayın tarihi",
    "guide_updated": "Güncelleme",
    "guide_points": "Kısaca",
    "guide_contents": "Bu rehberde",
    "guide_all": "Tüm rehberler",
    "guide_read": "Rehberi okuyun",
}

PAGES = {
    # ------------------------------------------------------------------------------------------------
    "home": {
        # Önce yerel işletmeler.
        "title": "Yerel İşletme Tanıtımı ve Google Haritalar | Sterr Marketing",
        "description": "Yerel işletmeler için telefonu çaldıran site, Google İşletme Profili, gerçek yorumlar ve yapay zekâ yanıtları. Aylık {w_spark} + KDV.",
        "eyebrow": "Yerel işletmeler için tanıtım",
        "h1": ("Yerel işletme tanıtımı, ", "gelen aramayla ölçülür."),
        "lede": "Yakınınızdaki biri sizin işinize ihtiyaç duyar. Bir haritaya, bir profile, bir siteye ve giderek daha sık bir yapay zekâ "
                "yanıtına bakar ve tek bir ismi arar. Dördünü de sizin için kurar ve işletiriz; o isim sizinki olabilsin diye. Gelen her "
                "arama ve mesaj, kontrol edebileceğiniz tek bir listeye düşer.",
        "points": ["Web siteniz baştan sona kurulur ve bakılır", "Google İşletme Profiliniz doğru kurulur",
                   "Gerçek müşterilerden, doğru şekilde istenen yorumlar", "90 günde müşteri gelmezse paranız iade"],
        "steps_title": ("İlk mesajınızdan ", "ilk yeni müşterinize."),
        "steps": [
            ("İşletmenizi anlatırsınız", "Ne yaptığınızı, nerede çalıştığınızı ve hangi işlerden daha çok istediğinizi. WhatsApp'tan, e-postayla ya da iletişim sayfamızdaki kısa notla."),
            ("Siteyi kurar, profili düzeltiriz", "Kendi alan adınızda web siteniz; doğru kategori, hizmetler, fotoğraflar ve çalışma saatleriyle bir Google İşletme Profili."),
            ("Yakındakiler sizi bulmaya başlar", "Reklamlar bugün arayanları getirir; profil, yorumlar ve site önümüzdeki aylar için birikmeye devam eder."),
            ("Gelenleri görürsünüz", "Her arama, mesaj ve talep tek bir listede; her ay bir rapor: neye mal oldu, ne işe yaradı, sırada ne değişecek."),
        ],
        "doors_title": ("İhtiyacınız olanla başlayın. ", "Gerisini biz yaparız."),
        "doors": [
            {"key": "local", "label": "Yerel bir işletme için", "title": "Telefonu çaldıran bir site",
             "text": "Site, Google İşletme Profili, yorumlar ve çevresindeki yapay zekâ yanıtları; her ay sizin için kurulur ve işletilir.",
             "price": "aylık {w_spark} + KDV ile başlar", "cta": "Planları görün"},
            {"key": "websites", "label": "Her küçük işletme için", "title": "Siteyi kuran ve müşteriyi getiren ekip",
             "text": "Web sitesini yazar, tasarlar, reklam ve içerikle ziyaretçi getirir, her talebi sayabileceğiniz bir listeye düşürürüz.",
             "price": "aylık {w_spark} + KDV ile başlar", "cta": "Fiyatın içinde ne var, görün"},
            {"key": "g_maps", "label": "Kendiniz yapın", "title": "Google Haritalar'a işletme ekleme",
             "text": "Bir Google İşletme Profilini nasıl kuracağınızı ve bakacağınızı, bir arkadaşımıza anlatır gibi adım adım.",
             "price": "Dt. Ekin Sipahi'nin rehberi", "cta": "Rehberi okuyun"},
            {"key": "promotion", "label": "Instagram hesabınız için", "title": "Instagram'da takip, beğeni ve yorum",
             "text": "Sabit aylık fiyatla hesabınızı kendi ağımızın ziyaretçilerine gösterir, takip etmelerini, beğenmelerini ve yorum yazmalarını rica ederiz.",
             "price": "ayda {p_starter} fiyatla başlar", "cta": "Nasıl işlediğini görün"},
            {"key": "tiktok", "label": "TikTok hesabınız için", "title": "TikTok'ta takipçi arttırma",
             "text": "Ağımızın ziyaretçileri bir ay boyunca profilinizle ve en yeni videonuzla karşılaşır. Kalıp kalmayacağına her biri kendisi karar verir.",
             "price": "ayda {p_starter} fiyatla başlar", "cta": "Bir ay ne getirir, görün"},
            {"key": "guides", "label": "Para harcamadan önce", "title": "Sade rehberler",
             "text": "Beş uzun yanıt: bir güzellik salonu açmak, haritaya girmek, bir sitenin fiyatı, büyüyen bir hesap ve bir markayla ilk anlaşma.",
             "price": "Kurucunun kaleminden", "cta": "Rehberleri okuyun"},
        ],
        "honest_title": ("Size söz vermeyeceklerimiz, ", "çünkü kimse yerine getiremez."),
        "honest": [
            ("“Google Haritalar'da ilk sıra”", "Haritada bir sırayı kimse satın alamaz, sipariş edemez. Google yerel sonuçları alaka, mesafe ve öne çıkma ölçütlerine göre sıraladığını söyler; biz değiştirebileceğiniz kısımlar üzerinde çalışırız."),
            ("“Yüzlerce beş yıldızlı yorum”", "Asla yorum yazmayız, satın almayız, yorum karşılığında bir şey teklif etmeyiz. Gerçek müşterilerinizin yorum bırakmasını kolaylaştırır, yanıtlamanıza yardım ederiz."),
            ("“Pazartesiye müşteri”", "Reklam aramaları hızlı getirebilir. Getirmeye devam eden bir profil ve site, aylarca süren düzenli bir iştir. Hangisinin hangisi olduğunu her ay söyleriz."),
        ],
        "faqs": [
            ("Sterr Marketing yerel bir işletme için ne yapar?", "Web sitenizi kurar ve ona müşteri getiren işi yürütürüz: Google İşletme Profiliniz, yorumlarınız, Google ya da Meta reklamları ve yapay zekâ asistanlarının sizi nasıl anlattığı. Gelen her arama ve mesaj tek bir listeye düşer; her ay bir rapor alırsınız."),
            ("Fiyatı ne kadar?", "Planlar aylık {w_spark} + KDV ile başlar; web sitesini, profil çalışmasını, CRM'in kurulmasını ve aylık çalışmayı kapsar. Reklam bütçesi ayrıdır ve doğrudan Google'a ya da Meta'ya gider."),
            ("Müşteri gelmezse ne olur?", "Sistem ilk 90 günde işletmenize müşteri getirmezse ödediğinizi iade ederiz."),
            ("Nasıl başlarım?", "Yerel işletme sayfasından bir plan seçip bize yazın, faturayla başlayalım; ya da önce WhatsApp'tan işletmenizi anlatın. Başlamadan önce doldurulacak bir brif yoktur; gerisini sonra sizinle birlikte ayarlarız."),
            ("Instagram ve TikTok'ta da çalışıyor musunuz?", "Evet. Hesabınızı sabit bir aylık fiyatla kendi ağımızı ziyaret eden gerçek insanlara gösterir, sizi takip etmelerini rica ederiz. Kararı kendileri verir. Instagram ya da TikTok şifrenizi asla istemeyiz."),
        ],
    },
    # ------------------------------------------------------------------------------------------------
    # The one Instagram page: what a package is, and each thing inside it (followers, likes, comments, engagement)
    # as a section with its own anchor. There is no page per metric. It is written for somebody who types
    # "instagram etkileşim satın al" and is ready to pay; the guide g_followers is for those who are not.
    "promotion": {
        "offer": "packages",
        "title": "Instagram Etkileşim Satın Al: Aylık Paket, Tek Fiyat",
        "description": "Instagram etkileşim satın al: takip, beğeni ve yorum aynı gerçek kişilerden gelir. Aylık paket {p_starter} ile başlar, dilediğiniz gün iptal edersiniz.",
        "eyebrow": "Instagram profilleri için aylık tanıtım",
        "h1": ("Instagram etkileşim satın al: ", "takip, beğeni ve yorum aynı kişiden."),
        "lede": "Instagram etkileşim satın al diye arayınca önünüze sayaçlar çıkar: şu kadar beğeni, bu kadar yorum. Oysa etkileşim, gönderinizi "
                "görüp tepki veren insandan doğar. Biz o insanı profilinize getiririz: hesabınızı bir ay boyunca kendi ağımızı kullananlara "
                "gösterir, takip etmelerini, son gönderinizi beğenmelerini ve yorum yazmalarını rica ederiz. Kararı her biri kendisi verir.",
        "points": ["Yalnızca gerçek insanlar: bot yok, yazılım yok", "Beğeni ve yorum, takip eden kişilerden", "Sabit aylık fiyat; dilediğiniz gün iptal"],
        "blocks": [
            {"kind": "compare", "id": "followers", "title": ("Gerçek insan mı, toplu paket mi: ", "elinizde ne kalır."),
             "lead": "On dakikada 10.000 takipçi satan yer çoktur. Elinizde kalanı, takip etmeye kendi karar vermiş insanlarla yan yana koyduk.",
             "cols": ["", "Toplu takipçi paketleri", "Paketlerimizle gelenler"],
             "rows": [
                 ("Kimdirler", "Yazılım hesapları ve boş profiller", "Profilinizi görüp takip etmeyi seçen insanlar"),
                 ("Ne zaman gelirler", "Ödemeden dakikalar sonra", "Ay boyunca, gün gün"),
                 ("Sonra ne yaparlar", "Hiçbir şey", "Kimi beğenir, kimi yorum yazar, kimi izler"),
                 ("Sizden ne istenir", "Çoğu zaman şifreniz", "Kullanıcı adınız"),
             ]},
            {"kind": "prose", "id": "package", "title": ("Takip, beğeni ve yorum ", "tek pakette."),
             "paras": [
                 "Bir gönderinize takılıp sizi takip eden kişi, çoğunlukla gönderiyi beğenen, ara sıra da altına bir şey yazan kişidir. Bu, tek insanın tek kararıdır; parçalara bölüp ayrı ayrı satmayız. Beğeni, yorum ve izlenme her paketin içindedir, hiçbirinde ayrıca satılmaz.",
                 "Kartlardaki rakamlar tipik ayların aralığıdır; çünkü kararı insanlar verir ve hiçbir ay ötekine benzemez.",
             ]},
            {"kind": "plans"},
            {"kind": "list", "id": "where", "title": ("Kimden alırsanız alın, ", "satıcıya dört soru."),
             "lead": "Takipçi satan siteler birbirine benzer, verdikleri yanıtlar benzemez. Bize de sorun.",
             "items": [
                 ("Takipçiler nereden geliyor?", "Belirsiz yanıt çoğu zaman yazılım demektir. Bizimki bir yer: kendi sitelerimiz ve araçlarımız. Oradaki insan önce profilinizi görür, sonra karar verir."),
                 ("Beğeniyi tek başına satıyor musunuz?", "Satıyorsa o beğeni ziyaretsiz ve takipsiz gelir; rakamları yan yana koyan herkes bunu görür."),
                 ("Kitleyi ödemeden önce görebilir miyim?", "Takipçisi insan olan satıcı, onların kim olduğunu da söyleyebilir. Biz son 30 günü dillere göre bu sayfada yayımlıyoruz."),
                 ("Daha az gelirse ne olur?", "Yazılım her zaman tam sayıyı tutturur. İnsanla çalışınca zayıf aylar olur; nasıl telafi edildiğini sorun. Biz farkı kaydeder, sonraki aylarda ek ücret almadan tamamlarız; o arada iptal etmiş olsanız da."),
             ]},
            {"kind": "prose", "id": "likes", "title": ("Beğeni, ", "takipçiyle birlikte gelir."),
             "paras": [
                 "Profilinizi gören herkesten üçünü birden rica ederiz: takip, beğeni ve yorum. Bu yüzden beğeni ve yorum takipçilerle birlikte, genelde benzer sayılarda gelir. Kararı kişi verdiği için bunlara rakam yazmayız, tek bir gönderi için de söz vermeyiz.",
                 "600 takipçili bir hesapta 4.000 beğeni almış gönderi popüler görünmez, satın alınmış görünür. Gönderiyi siz seçemezsiniz: beğeniyi son gönderiniz için rica ederiz, kimisi profilde aşağılara da bakar. En iyi gönderinizi göstermek için onu sabitleyin.",
             ]},
            {"kind": "prose", "id": "comments", "title": ("Yorumu, ", "bırakan kişi kendisi yazar."),
             "paras": [
                 "Satın alınmış yorumu tanımak kolaydır: vergi hukuku üzerine bir gönderinin altında on tane “Harika paylaşım 🔥”. Listeden yorum satmayız, kimsenin yerine yorum yazmayız. Ziyaretçilerimizin yazdığı, kendi cümlesidir: fotoğraftaki ürünle ilgili bir soru ya da kendi dilinde bir söz.",
             ]},
            {"kind": "prose", "id": "views", "title": ("Reels ve hikâye izlenmesi: ", "burada satılmaz."),
             "paras": [
                 "Satın alınan izlenme, kimsenin izlemediği bir videoda artan bir sayaçtır. Paketlerimizde izlenme, profilinize gelen insanlardan doğar: bir Reels videosu açar, onları tuttuğu kadar izler, sonra giderler. Buna sayı biçmeyiz; Keşfet'te ya da Reels sekmesinde bir yer için de söz vermeyiz. Instagram dışında kimse veremez.",
             ]},
            {"kind": "example", "id": "engagement", "title": ("Instagram etkileşim arttırma: ", "önce şu hesabı yapın."),
             "lead": "Etkileşim oranı, bir gönderideki beğeni ve yorum toplamının takipçi sayısına bölünmesidir. Aşağıdakiler, hesabı göstermek için seçilmiş yuvarlak sayılardır; bir ölçüm değildir.",
             "cols": ["", "Takipçi", "Gönderi başına beğeni + yorum", "Etkileşim oranı"],
             "rows": [
                 ("Önce", "2.000", "100", "%5,0"),
                 ("5.000 bot takipçiden sonra", "7.000", "100", "%1,4"),
                 ("İlk 2.000 gibi davranan 5.000 takipçiden sonra", "7.000", "350", "%5,0"),
             ],
             "note": "Ortadaki satır toplu takipçi paketidir: profilde daha büyük bir sayı, üçte ikiden fazla düşmüş bir oran. Etkileşim satın almak, ancak takip eden insanla birlikte geldiğinde anlamlıdır; o da son satırdır."},
            {"kind": "compare", "id": "boost", "title": ("Gönderiyi öne çıkarmak mı, ", "profili tanıtmak mı?"),
             "lead": "Instagram'ın Öne Çıkar düğmesi ile bizim paketlerimiz farklı şeyler satın alır. Paranızın hangisine gittiğini bilin.",
             "cols": ["", "Instagram'ın Öne Çıkar düğmesi", "Aylık tanıtım paketimiz"],
             "rows": [
                 ("Neye para ödersiniz", "Tek bir gönderi için, açık artırmayla satılan reklam alanına", "Sabit fiyatlı bir aylık tanıtıma"),
                 ("Ne hazırlarsınız", "Gönderi, kitle, bütçe ve gün sayısı", "Kullanıcı adınız"),
                 ("İnsanlar sizi nerede görür", "Akışta ve Reels'te, “Sponsorlu” etiketiyle", "Kendi ağımızın içinde, uğramaya değer bir profil olarak"),
                 ("Neyi kontrol edebilirsiniz", "Erişimi ve tıklamayı, Instagram'ın kendi rakamlarında", "Günlük yeni takipçiyi ve ziyareti, ziyaretlerin geldiği ülkeleri"),
             ]},
            {"kind": "prose", "title": ("Profiliniz nerede gösterilir, ", "kime gösterilir."),
             "paras": [
                 "Kendi sitelerimizden ve araçlarımızdan oluşan, ayda 180'den fazla ülkeden 15.000'i aşkın ziyaretçisi olan bir ağ işletiyoruz (Kasım 2026 ölçümü). Tanıttığımız herkes bu ağı paylaşır. Ziyaretçiye bir öneri gösterebildiğimiz noktalarda ona bir profil öneririz. Ziyaretçi profile bakar ve karar verir; kimsenin yerine yazılım hareket etmez.",
             ]},
            {"kind": "audience"},
            {"kind": "callout", "title": "Instagram büyütme işine para harcamadan mı başlamak istiyorsunuz?",
             "text": "Rehberimizden başlayın. Biyografiyi, ziyaretçinin ilk baktığı dokuz gönderiyi, Reels'i ve aranınca bulunmayı bu sırayla anlatır. Para değil zaman ister; aynı emek, sonradan bir paket eklediğinizde yeniden işinize yarar.",
             "to": "g_followers", "to_label": "Okuyun: Instagram'da adım adım büyümek"},
        ],
        "faqs": [
            ("Sizde etkileşim satın almak ne kadar?", "Üç sabit fiyat var: ayda {p_starter}, {p_rising} ya da {p_pro}. Üstüne bir şey eklenmez; başka birine ödenecek reklam bütçesi de yoktur."),
            ("Instagram'da takipçi kazandıran hesaplar işe yarar mı?", "Çoğu “takip et, takip edelim” düzeniyle çalışır: karşı taraf sizi paylaştıklarınız için değil, karşılığını almak için takip eder; sonra susar ya da çıkar. Biz böyle bir takas kurmayız, sizden kimseyi takip etmenizi istemeyiz."),
            ("Gönderiyi ya da ülkeyi seçebilir miyim?", "Hayır. Beğeni ve yorumu son gönderiniz için rica ederiz, ziyaretçilerimiz de nerede yaşıyorsa orada yaşar. Umduğunuz bir şehir ya da ülke varsa söyleyin: oradan başlarız, sözünü vermeyiz."),
            ("Hesabım için güvenli mi?", "Hesabınıza hiç giriş yapmayız, ona otomatik hiçbir şey dokunmaz. İnsanlar herkese açık bir profile gelir ve takip eder. Paket sürerken hesabın herkese açık kalması gerekir; kişisel ya da işletme hesabı olması fark etmez."),
            ("Apple Pay ya da Google Pay ile ödeyebilir miyim?", "Evet. Ödemeyi Stripe alır: kart, Apple Pay ya da Google Pay. Önce burada Google ile ya da e-postanızla hesabınızı açarsınız; Instagram kullanıcı adınızı ödeme sayfasında yazarsınız."),
        ],
        "related": ["marketing", "g_followers", "influencer"],
    },
    # ------------------------------------------------------------------------------------------------
    # The one TikTok page, for somebody who types "tiktok takipçi arttırma": what happens after the payment, what a
    # month brings, how it differs from TikTok's own Tanıt button, and who should keep the money. The product is
    # the one on the Instagram page, the text is not: NoTemplatedPages measures what the two have in common.
    # Likes, comments and views are sections with their own anchors; there is no page per metric.
    "tiktok": {
        "offer": "packages",
        "title": "TikTok'ta Takipçi Arttırma: Bir Ay Ne Getirir, Ne Tutar",
        "description": "TikTok'ta takipçi arttırma, gerçek kişilerle: profilinizi bir ay kendi ağımızda gösterir, takip, beğeni ve yorum rica ederiz. Ayda {p_starter}.",
        "eyebrow": "TikTok tanıtım",
        "h1": ("TikTok'ta takipçi arttırma: ", "bir ay boyunca yeni insanlarla tanışın."),
        "lede": "TikTok'ta takipçi arttırma işi, hesabınızı ilk kez açacak insanları bulmakla başlar; bir kısmı kalır, bir kısmı gider. "
                "Biz o insanları buluruz: profilinizi bir ay boyunca kendi ağımızın ziyaretçilerine gösterir, sizi takip etmelerini, son "
                "videonuza beğeni ve yorum bırakmalarını rica ederiz. Evet ya da hayır demek onlara kalır.",
        "points": ["Tek aylık fiyat; beğeni ve yorum içinde", "Yalnızca kullanıcı adı yeter, TikTok şifrenizi istemeyiz",
                   "İptal dilediğiniz gün; ödediğiniz ay sonuna kadar sürer"],
        "blocks": [
            {"kind": "list", "title": ("Ödemeden sonra ", "ilk günler."),
             "lead": "Tanışma görüşmesi yok, doldurulacak brif yok.",
             "items": [
                 ("Bir kullanıcı adı verirsiniz", "Hesap hakkında başka bir şey sormayız. Herkese açık olması gerekir; kilitli bir profil kimseye gösterilemez."),
                 ("İnsanlar uğramaya başlar", "Azar azar gelir, bütün aya yayılırlar. Paneliniz yeni takipçileri ve profil ziyaretlerini sayar; ilk rakamlar birkaç gün sonra belirir."),
                 ("Siz çekmeye devam edersiniz", "Her ziyaretçiden en yeni videonuzu izlemesini isteriz. Bu akşam paylaştığınız video, yarın gelenlerin karşısına çıkan videodur."),
             ]},
            {"kind": "prose", "id": "package", "title": ("Parasını ödediğiniz şey, ", "bir ay boyunca tanıştırılmaktır."),
             "paras": [
                 "TikTok'ta takipçi kasma işi iki türlü yapılır. Birincisinde hesap alırsınız: bir yazılım, siz daha sekmeyi kapatmadan sizi bin kez takip eder ve o hesapların hiçbiri bir video açmaz. İkincisinde tanıştırmanın parasını öder, kararı tanıştığınız kişiye bırakırsınız.",
                 "Biz ikincisini yaparız. TikTok tanıtım paketlerimizde kesin bir sayı değil bir aralık yazması bundandır. Beğeni ve yorumun takipten ayrı satılmaması da: hepsi aynı ziyaretçiden gelir.",
             ]},
            {"kind": "plans"},
            {"kind": "prose", "id": "comments", "title": ("Yorumlar da ", "videonun parçasıdır."),
             "paras": [
                 "TikTok'ta video, insanlar altındaki yorumları okurken dönmeye devam eder. Gerçek bir soru onları bir tur daha tutar. On kez yazılmış “Çok doğru 😂” ise kalabalığın parayla toplandığını söyler.",
                 "Bizde yorum takipçilerle birlikte, genelde benzer sayılarda gelir ve her birini yazan kişi kendi sözüyle yazar. Videoyu dört kelimeyle yanıtlanabilecek bir soruyla bitirirseniz yazmayı kolaylaştırırsınız.",
             ]},
            {"kind": "prose", "id": "likes", "title": ("Beğeni de ", "aynı ziyaretçiden gelir."),
             "paras": [
                 "Kalmaya karar veren ziyaretçi, onu ikna eden videoyu çoğu zaman beğenir de; bu video sık sık sabitledikleriniz arasından çıkar. Beğeni de takipçilerle birlikte, genelde benzer sayılarda gelir. Kartlarda onun için rakam yoktur, tek bir video için söz de vermeyiz.",
             ]},
            {"kind": "prose", "id": "views", "title": ("İzlenme ve Keşfet: ", "bizden sayı beklemeyin."),
             "paras": [
                 "Bir video açan her ziyaretçi aynı zamanda bir izlenmedir. Bunları ne sayarız ne satarız. Sana Özel akışında, yani çoğu kişinin Keşfet dediği yerde neyin duracağına yalnızca TikTok karar verir; orada yer satan biri, kendisinin olmayan bir şeyi pazarlıyordur.",
             ]},
            {"kind": "list", "id": "followers", "title": ("TikTok'ta nasıl takipçi kazanılır: ", "kalmak için bir neden verin."),
             "lead": "Ziyaretçiyi getirmek bizim işimiz. Geldiğinde ne bulacağı sizin elinizde.",
             "items": [
                 ("Üç sabit video", "Sizi hiç tanımayan birinin de anlayacağı videoları seçin."),
                 ("Okunabilen kapaklar", "Profilde videolarınız üçerli sıralar halinde küçük resimlerdir. Dört büyük kelime, bulanık bir kareden daha çok şey anlatır."),
                 ("Tek konu", "Ekmek tarifi için gelip altında halı saha maçı bulan kişi, neyi takip edeceğini bilemez."),
                 ("Birkaç günde bir video", "İkinci hafta gelenler, ilk hafta gelenlerin görmediği bir şey bulmalı."),
             ]},
            {"kind": "compare", "id": "promote", "title": ("TikTok tanıtım yapmanın iki yolu: ", "Tanıt düğmesi ve paketimiz."),
             "lead": "Tanıt (Promote) TikTok'un kendi düğmesidir: bir video, bir hedef ve bir bütçe seçersiniz, para bitene kadar video reklam olarak gösterilir. Biz başka bir iş yaparız; ikisi yan yana da yürür.",
             "cols": ["", "TikTok'un Tanıt düğmesi", "Aylık paketimiz"],
             "rows": [
                 ("Ne gösterilir", "Tek bir video", "Profiliniz, en üstte son videonuzla"),
                 ("Neye karar verirsiniz", "Her seferinde videoya, hedefe, kitleye ve bütçeye", "Kullanıcı adından sonra hiçbir şeye"),
                 ("Ne zaman biter", "Bütçe tükendiğinde", "İptal ettiğinizde; o zamana kadar her ay yenilenir"),
                 ("Ne zaman doğru seçim", "Zaten iyi giden ve izleyeni bir yere yönlendiren bir videonuz varsa", "Düzenli paylaşıyor ve hesabı daha çok kişi görsün istiyorsanız"),
             ]},
            {"kind": "prose", "id": "where", "title": ("Bu insanlar ", "nereden geliyor?"),
             "paras": [
                 "Kendi sitelerimizden ve araçlarımızdan. Bir ayda 180'den fazla ülkeden 15.000'den fazla kişi buralara uğruyor (Kasım 2026 ölçümü). Bu, ağın tamamıdır; hiçbir profil hepsini almaz. Bir şey önerebildiğimiz yerde bir profil öneririz, paketiniz sürerken sizinki de onların arasındadır.",
                 "Ülke sipariş edilemez. İzleyicilerinizin belli bir yerden gelmesini umuyorsanız bunu bize söyleyin: önce orada deneriz, söz vermeyiz.",
             ]},
            {"kind": "audience"},
            {"kind": "list", "title": ("Kimler ", "parasını cebinde tutmalı."),
             "items": [
                 ("Videosu olmayan hesaplar", "Boş profil, ziyaretçiyi dolu profille aynı fiyata geri çevirir. Önce on video koyun."),
                 ("Belli bir güne belli bir sayı isteyenler", "Takipçiler bir aya yayılarak gelir, hızı onlar belirler. Cumaya rakam yetiştirmek için doğru adres biz değiliz."),
                 ("Müşterisi tek bir semtte olan dükkânlar", "Ziyaretçilerimiz birçok ülkede yaşıyor. Yan sokaktaki insana haritadaki kayıt ve bir web sitesi daha kolay ulaşır."),
             ],
             "to": "local", "to_label": "Yerel dükkânlar için: web sitesi ve Google Haritalar"},
            {"kind": "callout", "title": "Hesap hazır mı, emin değil misiniz?",
             "text": "Ödemeden önce bize yazın ve hangi hesap olduğunu söyleyin. Bir ziyaretçinin gözüyle bakar, önce neyi düzelteceğinizi anlatırız; yanıt bir ay beklemek olsa bile.",
             "to": "influencer", "to_label": "Markalar küçük bir hesapta neye bakar"},
        ],
        "faqs": [
            ("Para ödemeden TikTok'ta takipçi arttırma olur mu?", "Olur. Tek konuda haftada birkaç kez paylaşın; ilk iki saniye videonun neyle ilgili olduğunu göstersin. Yorumlara yanıt verin, izleyicilerinizin zaten baktığı hesaplarla Düet yapın. Bizim sattığımız, bunları yapan bir hesaba fazladan ziyaretçidir."),
            ("TikTok'ta nasıl 1000 takipçi olunur?", "Belli bir sayıya söz veren paketimiz yok. Starter tipik bir ayda {r_starter} yeni takipçi getirir; düzenli paylaşan bir hesap için 1.000 çoğunlukla ilk ayın içindedir. Kimin canlı yayın açabileceğine ise takipçi sayısına ve yaşa bakarak TikTok karar verir."),
            ("TikTok hesap satın alma daha kolay bir yol mu?", "Kolay görünür. Ama o hesabın takipçileri başkasının videoları için gelmiştir; karşılarına sizinkiler çıkınca kalmaları için bir neden yoktur. Biz hesap alıp satmayız, var olan hesabınıza insan getiririz."),
            ("Gelen takipçiler kalır mı?", "Bunlar insan; her hesapta olduğu gibi bir kısmı bir gün takibi bırakır. Onları tutan şey bir sonraki videodur."),
            ("Bir ay sonra bırakırsam ne olur?", "Ödediğiniz ay sonuna kadar sürer, başka ücret alınmaz. Ay, aralığının altında bittiyse eksik takipçiler ek ücret alınmadan yine gelir."),
            ("Apple Pay ya da Google Pay ile ödeyebilir miyim?", "Evet. Ödemeyi Stripe alır: kart, Apple Pay ya da Google Pay. Önce burada Google ile ya da e-postanızla hesabınızı açarsınız; TikTok kullanıcı adınızı ödeme sayfasında yazarsınız."),
        ],
        "related": ["influencer", "g_influencer", "about"],
    },
    # ------------------------------------------------------------------------------------------------
    # For businesses. The searchers of "sosyal medya danışmanlığı" want to hear what to do with their account: the
    # page says it (what the first row must show, who should wait) and sells the monthly package, not hours.
    "marketing": {
        "offer": "packages",
        "title": "Sosyal Medya Danışmanlığı ve Instagram Tanıtımı, Aylık",
        "description": "Sosyal medya danışmanlığı, Instagram için: yazın, profilinizin eksiğini söyleyelim; sonra ağımızdan insan getirelim. Ayda {p_starter}, sözleşme yok.",
        "eyebrow": "İşletmeler için Instagram",
        "h1": ("Sosyal medya danışmanlığı: ", "önce profil, sonra her gün yeni insanlar."),
        "lede": "Sosyal medya danışmanlığı çoğu zaman saatle satılır: içerik takvimi, strateji toplantısı, ay sonunda bir PDF. Biz yalnızca "
                "Instagram'a bakarız ve saat satmayız. Başlamadan önce yazarsanız profilinizde neyin eksik olduğunu söyleriz. Başlayınca gün "
                "gün kendi ağımızdan insanları işletme profilinize getirir; takip, beğeni ve yorum rica ederiz. Yanıtı onlar verir.",
        "points": ["Tek aylık fiyat; sözleşme yok, reklam bütçesi yok", "Hesap sizde kalır: kimse şifre istemez", "Takipçi ve profil ziyareti, gün gün sayılır"],
        "blocks": [
            {"kind": "list", "title": ("Bu hizmet nedir, ", "ne değildir."),
             "lead": "Ödemeden önce bilmek, ikinci ayda öğrenmekten iyidir.",
             "items": [
                 ("Kitledir", "Profilinizi kendi ağımızda gösteririz; insanlar sizin gibi bir işletmeyi akışlarında isteyip istemediklerine karar verir."),
                 ("Instagram yönetimi değildir", "Paylaşım yapmayız, açıklama yazmayız, mesajlara yanıt vermeyiz. Burada kimse hesabınıza giriş yapamaz; çünkü şifre kimsede yoktur."),
                 ("Reklam yönetimi değildir", "Hiçbir şey Reklam Yöneticisi'nden geçmez. Ayrıca reklam veriyorsanız ikisi birbirine karışmaz."),
                 ("Ölçülür", "Paneliniz yeni takipçileri ve profil ziyaretlerini her gün için sayar, ziyaretlerin geldiği ülkeleri de yazar."),
             ]},
            {"kind": "list", "title": ("İşletmeniz için sosyal medya pazarlama: ", "ziyaretçi önce neyi görmeli."),
             "lead": "Bir restoranın ziyaretçisi ile bir emlak ofisinin ziyaretçisi aynı şeyi aramaz. Ziyaretçiyi kim gönderirse göndersin, profilinizin ilk sırası işini yapmak zorundadır.",
             "items": [
                 ("Restoran ve kafe", "Yemekler, sonra salon; çalışma saatleri biyografide. Ziyaretçi iki gönderiden sonra ne sipariş edeceğini bilmeli."),
                 ("Kuaför ve berber", "Gerçek müşterilerde bitmiş işler, yakın tarihli, yanında bir randevu bağlantısı. Kesimi beğenen, nerede yaptıracağını merak eder."),
                 ("Emlak ofisi", "Evler ve onları gezdiren kişi. On kısa videodan tanınan bir yüzü aramak, bir logoyu aramaktan kolaydır."),
                 ("Diş hekimi ve klinik", "Ekip, odalar ve hastaların sormaya çekindiği sorulara açık yanıtlar. Kurucumuz diş hekimidir, bunu ona sorun."),
             ]},
            {"kind": "compare", "title": ("Bir işletmenin Instagram için para ödediği üç yol, ", "yan yana."),
             "lead": "Her biri farklı bir sorunu çözer. Birçok işletme birden fazlasını kullanır.",
             "cols": ["", "Aylık ajans sözleşmesi", "Instagram reklamları", "Bizim aylık paketimiz"],
             "rows": [
                 ("Neye para ödersiniz", "Saate: içerik, paylaşım, raporlama", "Açık artırma fiyatıyla reklam alanına", "Profilinize gelen gerçek insanlara"),
                 ("Ne kadar tutar", "Aylık bir ücret; çoğu zaman en az süre şartıyla", "Sizin belirlediğiniz bütçe ve onu yürütme emeği", "Ayda {p_starter} ile {p_pro} arası"),
                 ("Neyi teslim edersiniz", "Çoğunlukla hesaba erişim", "Bir reklam hesabı ve ödeme yöntemi", "Kullanıcı adınız"),
                 ("Size ne kalır", "İçeriği onaylamak", "Reklamları hazırlamak, rakamları izlemek", "Her zamanki gibi paylaşım yapmak"),
                 ("Nasıl ayrılırsınız", "Sözleşme ne diyorsa öyle", "Kampanyayı kapatırsınız", "Panelinizdeki tek düğmeyle"),
             ]},
            {"kind": "plans"},
            {"kind": "list", "title": ("Bir ay nasıl geçer, ", "sizin tarafınızdan."),
             "items": [
                 ("İlk gün", "Paketi seçer, hesabınızı açar, Stripe'ta ödersiniz; kullanıcı adını da orada yazarsınız. Ödeme onaylandığında profiliniz ağa girer."),
                 ("Her gün", "Ziyaretçiler küçük sayılarla gelir ve ilk gördüklerine tepki verir. Siz her zamanki gibi paylaşırsınız."),
                 ("Dilediğiniz an", "Panel, elinizdeki rakamlara önümüzdeki 30 gün için bir tahmin de ekler."),
             ]},
            {"kind": "prose", "title": ("Kimin işine yarar, ", "kim beklemeli."),
             "paras": [
                 "Profili ne sattığını zaten gösteren işletmenin işine yarar: bir yabancı, birkaç saniyede bunun ne olduğunu anlar. İçinde hiçbir şey olmayan hesap aynı ziyaretçiyi geri çevirir. Son gönderiniz bahardan kalmaysa önce iki hafta paylaşım yapın, sonra başlayın.",
                 "Başlamadan önce aşağıdaki grafiğe bakın. Ziyaretçilerimiz birçok ülkeden gelir ve çoğunlukla orada görünen dilleri konuşur. Müşterilerinizin hepsi tek bir şehirdeyse, yerel bir web sitesi ve Google Haritalar size daha çok yarar.",
             ],
             "to": "local", "to_label": "Yerel işletmeler için: web sitesi ve Google Haritalar"},
            {"kind": "audience"},
            {"kind": "callout", "title": "Instagram'dan fazlası mı gerekiyor?",
             "text": "Web sitesi planlarımızda siteyi kurar, reklam ve içerikle ziyaretçi getirir, CRM'i kurar ve işletmenin Google'da, Haritalar'da ve yapay zekâ yanıtlarında bulunmasını sağlarız. İvme planından itibaren organik Instagram büyümesi de buna dahildir.",
             "to": "websites", "to_label": "Web sitesi planlarını görün"},
        ],
        "faqs": [
            ("Sosyal medya danışmanlığı fiyatları neye göre değişir?", "Çoğu yerde saate ya da sözleşmeye göre: kaç toplantı yapılacağı ve içeriği kimin üreteceği fiyatı belirler. Bizde yalnızca paketin büyüklüğü değişir: ayda {p_starter}, {p_rising} ya da {p_pro}. Başlamadan önceki görüşü ayrıca faturalamayız."),
            ("Instagram yönetimi yapıyor, bizim adımıza paylaşıyor musunuz?", "Hayır. Şifre olmadan paylaşım yapamaz, yanıt yazamaz, hiçbir şeyi değiştiremeyiz; şifreyi de hiç istemeyiz. Hesabı siz yönetirsiniz, biz ona insan getiririz."),
            ("Instagram'da reklam veriyor musunuz?", "Bu hizmetin içinde hayır. Google ve Meta reklamları web sitesi planlarımızın parçasıdır; kitlenin yanında telefon ve randevu da isteyen işletmeler içindir."),
            ("Instagram işletme hesabı gerekir mi?", "Gerekmez, kişisel hesapla da başlayabilirsiniz. Yine de geçmenizi öneririz: profile iletişim düğmesi ekler ve İstatistikler'i açar. Bizim için tek şart, hesabın herkese açık kalmasıdır."),
            ("Bir ülke ya da şehir seçebilir miyiz?", "Sipariş olarak hayır. Müşterilerinizin nerede olduğunu söyleyebilirsiniz; oradan başlarız, sonucun sözünü vermeyiz. Diliniz grafikte yoksa ödemeden önce bize yazın."),
        ],
        "related": ["promotion", "websites", "local"],
    },
    # ------------------------------------------------------------------------------------------------
    # For creators: the packages as the step before "influencer işbirliği". Sold for both platforms (the switch in
    # the buy box). "Influencer nasıl olunur" belongs to the guide g_influencer.
    "influencer": {
        "offer": "packages",
        "title": "Influencer İşbirliği: Markalar Yazmadan Önce Gerçek Kitle",
        "description": "Influencer işbirliği kitleyle başlar: Instagram ya da TikTok profilinizi gerçek insanlara gösterir, takip rica ederiz. Ayda {p_starter}, komisyon yok.",
        "eyebrow": "İçerik üreticileri için",
        "h1": ("Influencer işbirliği ", "önce kitleyle başlar."),
        "lede": "Çoğu ajans, kitlesi hazır içerik üreticileriyle sözleşme yapar ve her influencer işbirliği üzerinden pay alır. Biz ondan önceki "
                "adımda, kitlenin kendisinde çalışırız. Anlaşmalara aracılık etmeyiz, komisyon almayız. Aylık bir fiyatla Instagram ya da "
                "TikTok profilinizi gerçek insanlara gösterir, takip etmelerini rica ederiz. Takip edenler, sonraki her anlaşmanın dayandığı kitledir.",
        "points": ["Komisyon yok, sözleşme yok, münhasırlık yok", "Beğenisi ve yorumuyla birlikte gerçek kişiler", "Hesap da, yaptığınız her anlaşma da sizde kalır"],
        "blocks": [
            {"kind": "list", "title": ("Markalarla işbirliği nasıl yapılır: ", "önce şu dört şeye bakılır."),
             "lead": "Takipçi sayısı fark edilmenizi sağlar. Mesajın gönderilip gönderilmeyeceğini bunlar belirler.",
             "items": [
                 ("Takipçiler gerçek mi", "Ani bir sıçrama, hiç gönderisi olmayan takipçiler, emojiden ibaret bir yorum bölümü: ajansların ilk aradığı şeylerdir."),
                 ("Büyüklük değil, tepki", "Beğeni ve yorumun takipçi sayısına oranı. İnsanların yanıt verdiği küçük bir hesap, marka için sessiz büyük bir hesaptan değerlidir."),
                 ("Kitle kim", "Nerede yaşıyorlar, hangi dili konuşuyorlar. Tek bir ülkede satış yapan marka, takipçilerin de orada olmasını ister."),
                 ("Hesabın bir konusu var mı", "Marka, belirli bir grup insanın önünde yer satın alır. Hangi grup olduğunu görebilmesi gerekir."),
             ]},
            {"kind": "prose", "title": ("Bir içerik üreticisi için ne yaparız, ", "neye dokunmayız."),
             "paras": [
                 "Profilinizi kendi ağımızın içinde tanıtırız. İnsanlar görür, takip, beğeni ve yorum rica ederiz, bir kısmı evet der. Büyüme de büyümeye benzer: bir gecede sıçrama olmaz, tepki kitleyle birlikte artar, yorumlar tam cümlelerle yazılır.",
                 "Markalarla pazarlık etmeyiz, hesaba da dokunmayız. Bir marka size yazdığında anlaşma sizindir. Bu sayfadaki grafik ağımızda kimlerin olduğunu dillere göre gösterir; belirli bir ülkedeki markalarla çalışmak istiyorsanız ödemeden önce ona bakın.",
             ]},
            {"kind": "example", "title": ("Yol ne kadar sürer: ", "1.000, 5.000 ve 10.000 takipçi."),
             "lead": "Hiçbir paket bir sayı için söz veremez. Her birinin tipik bir aylık aralığı vardır; aşağı yukarı ne bekleyeceğinizi o söyler.",
             "cols": ["Hedefiniz", "Uygun paket", "Tipik olarak ne kadar sürer"],
             "rows": [
                 ("1.000 takipçi", "Starter Creator", "Çoğunlukla ilk ay içinde"),
                 ("5.000 takipçi", "Rising Influencer", "Tipik bir seyirde bir ila üç ay"),
                 ("10.000 takipçi", "Pro Influencer", "Tipik bir seyirde bir ila üç ay"),
             ],
             "note": "Her paketin tipik aylık aralığından hesaplanmıştır. Aralığının altında biten ödenmiş bir ay bakiye bırakır; bunu sonradan, ek ücret almadan teslim ederiz."},
            {"kind": "plans"},
            {"kind": "list", "title": ("İlk işbirliği ", "nereden gelir."),
             "lead": "Kimse sizin adınıza bir anlaşma sipariş edemez. Ama ilkine evet demeyi kolaylaştırabilirsiniz.",
             "items": [
                 ("Zaten kullandığınız ürünler", "Onları paylaşın ve markayı etiketleyin. Sizinle çalışmanın neye benzediğini, kimse para ödemeden önce gösterir."),
                 ("Kendi yazdığınız bir mesaj", "Influencer işbirliği yapan markalar her zaman büyük değildir; küçüklerin içerik üreticisi arayan bir ekibi olmaz. Konuşmayı açmaya iki gönderiniz ve tek bir fikir yeter."),
                 ("Tek sayfalık rakamlar", "Kitlenizin yaşı, ülkeleri ve dilleri, bir gönderinin ortalama beğenisi ve yorumu. Sorulacağını bilerek hazır tutun."),
             ]},
            {"kind": "audience"},
            {"kind": "callout", "title": "“Influencer olmak istiyorum” diyor, sıfırdan mı başlıyorsunuz?",
             "text": "O zaman ilk iş profilin kendisidir: bir konu, bir biyografi, sürdürebileceğiniz bir tempo. Rehberimiz bunu sırasıyla anlatır; ilk marka yazdığında ne diyeceğiniz de içindedir.",
             "to": "g_influencer", "to_label": "Okuyun: influencer nasıl olunur"},
        ],
        "faqs": [
            ("Influencer işbirliği başvuru formunuz var mı?", "Hayır; çünkü marka anlaşması dağıtmıyoruz. İçerik üreticilerini temsil etmez, onların adına pazarlık yapmayız. Biz kitle üzerinde çalışırız; onunla yaptığınız her anlaşma sizindir."),
            ("Küçük bir hesapla ilk işbirliğimi nasıl alırım?", "Tek bir konuda kalın, zaten kullandığınız ürünleri gösterin ve biyografiye bir e-posta adresi yazın. Küçük hesaplarla çalışan marka yanıt veren takipçi arar; gönderilerinizin altındaki gerçek yorumlar, sessiz büyük bir sayıdan çok işinize yarar."),
            ("TikTok'ta markalarla çalışmak farklı mı?", "Bakılan şeyler aynıdır. TikTok'ta önce videolar konuşur; bir ürünü nasıl anlatacağınızı gösteren üç videoyu sabitleyin. TikTok'un, markaların içerik üreticisi aradığı kendi pazaryeri de vardır; giriş koşullarını kendisi belirler."),
            ("Mikro influencer sayılmak için takipçi sınırı ne?", "Herkesin kullandığı tek bir sınır yok. Konusu net küçük hesaplara, büyümelerinden çok önce ürün ve ücretli paylaşım teklif edilir; kitlesi sessiz büyük hesaplar ise es geçilir."),
            ("Markalar bu takipçileri gerçek görür mü?", "Profilinizi görüp takip etmeyi seçmiş gerçek insanlardır. Bir marka nasıl büyüdüğünüzü sorarsa tam olarak bunu söyleyebilirsiniz: gerçek insanlara yapılan ücretli tanıtım."),
            ("Komisyon alıyor musunuz?", "Hayır. Ne kazanırsanız kazanın, aylık paket fiyatını ödersiniz; başka hiçbir şey ödemezsiniz."),
        ],
        "related": ["promotion", "tiktok", "g_influencer"],
    },
    # ------------------------------------------------------------------------------------------------
    "about": {
        "title": "Sterr Marketing Hakkında: Kim Yönetiyor, Nasıl Doğrulanır",
        "description": "Sterr Marketing'i 2026'da Dt. Ekin Sipahi kurdu; Tallinn'deki Sterr Technologies OÜ işletiyor. Kimiz, nasıl çalışırız, bizi nereden doğrularsınız.",
        "eyebrow": "Hakkımızda",
        "h1": ("Küçük bir ekip, ", "yazabileceğiniz bir kurucu."),
        "lede": "Sterr Marketing iki iş yapar. Yerel işletmelere web sitesi, Google İşletme Profili ve yapay zekâ yanıtlarında anlatılma biçimiyle müşteri getirir; "
                "Instagram ve TikTok hesaplarını da kendi ağımızdaki gerçek insanlara gösterir. "
                "2026'da Dt. Ekin Sipahi tarafından kuruldu; Avrupa Birliği'nde kayıtlı bir şirket olan Sterr Technologies OÜ tarafından işletiliyor.",
        "story_title": ("Sterr ", "nereden geliyor."),
        "story": [
            "Ekin Sipahi diş hekimidir; Sterr de ona en yakın projelerle başladı. Arkasındaki ekip, klinik web sitelerini ve 16 dilde talep alan hasta platformu dentaltourism.tr'yi kurdu ve işletiyor.",
            "Sterr Marketing aynı işi herkese sunar: müşteri getirme çalışmasıyla birlikte gelen web siteleri ve bizzat Dt. Ekin Sipahi'nin yürüttüğü Instagram ve TikTok tarafı.",
            "Tek bir kuralımız var: doğru olan daha küçük bir sayı olsa bile doğruyu söylemek. Bu site bu yüzden ağımızda kimlerin olduğunu yayımlar, beğeniyi ve yorumu yalnızca gerçek büyümenin parçası olarak satar ve başkalarının söz verdiği yerde aralık verir.",
        ],
        "how_title": ("Nasıl çalışırız, ", "dört cümlede."),
        "how": [
            ("Ölçebildiğimizi satarız", "Paneliniz, kendi sistemimizin saydığı takipçileri ve profil ziyaretlerini gün gün, ülke ülke gösterir."),
            ("Hesabınıza hiç dokunmayız", "Şifre yok, giriş yok, sizin adınıza hareket eden yazılım yok."),
            ("Eksik kalanı tamamlarız", "Aralığının altında kalan ödenmiş bir ay bakiye bırakır; sonradan, ek ücret almadan teslim edilir."),
            ("Ayrılmak tek düğme", "Panelinizden iptal edersiniz. Kimse sizi vazgeçirmek için aramaz."),
        ],
        "company_title": "Şirket bilgileri",
        "rows": [
            ("Marka", "Sterr Marketing"),
            ("Ticari unvan", "Sterr Technologies OÜ"),
            ("Sicil", "Estonya Ticaret Sicili · 17591465"),
            ("Kayıtlı adres", "Tornimäe tn 5, 10145 Tallinn, Estonya"),
            ("Kuruluş", "2026"),
            ("Kurucu", "Dt. Ekin Sipahi"),
            ("Ödemeler", "Stripe"),
        ],
        "contact_title": ("Karar vermeden önce ", "bize yazın."),
        "contact_text": "Bir paket, bir web sitesi ya da bu sitedeki herhangi bir şey hakkında sorunuz mu var? WhatsApp'tan ya da e-postayla, isterseniz doğrudan kurucuya Instagram'dan yazın.",
        "related": ["local", "g_maps", "guides"],
    },
    # ------------------------------------------------------------------------------------------------
    # The form for a message. (Those of the account area are in apps/growth.)
    "contact": {
        "title": "Sterr Marketing İletişim: WhatsApp, E-posta ya da Kısa Not",
        "description": "Sterr Marketing ile iletişim: WhatsApp'tan ya da e-postayla yazın, isterseniz buraya üç satır bırakın. Her mesajı bir insan okur.",
        "eyebrow": "İletişim",
        "h1": ("İletişim: bize yazın. ", "Yazdığınızı bir insan okur."),
        "lede": "Bize ulaşmanın en hızlı yolu WhatsApp'tır. Not bırakmayı tercih ederseniz form üç şey sorar; biri isteğe bağlıdır.",
        "form": {"labels": {"name": "Adınız", "contact": "Telefon, WhatsApp ya da e-posta", "message": "Konu nedir?"},
                 "optional": "isteğe bağlı",
                 "contact_help": "Yanıtı hangisinden almak isterseniz.",
                 "message_ph": "Web sitesi için: ne satıyorsunuz, nerede.",
                 "required": "Lütfen burayı doldurun.", "submit": "Gönder", "error": "Lütfen işaretli alanları kontrol edin.",
                 "rate": "Bu bağlantıdan çok fazla mesaj gönderildi. Lütfen bunun yerine WhatsApp'tan yazın.",
                 "again": "Lütfen Gönder'e bir kez daha basın. Her mesajı bota karşı kontrol ediyoruz; bu mesaj çok hızlı geldi."},
        "about_plan": "{name} planı hakkında",
        "other_ways": "Ya da doğrudan ulaşın",
        "done_title": "Teşekkürler. Mesajınız bize ulaştı.",
        "done_text": "Gönderdiklerinizi okuyup belirttiğiniz yerden yanıt vereceğiz.",
        "paid_title": "Ödeme alındı. Hoş geldiniz.",
        "paid_text": "Planınız aktif, makbuz e-postanızda. İlk görüşmeyi ayarlamak için hesabınızın e-postasını ve ödemede verdiğiniz telefonu kullanacağız.",
    },
}
PAGES.update(tr_web.PAGES)
PAGES.update(tr_guides.PAGES)
PAGES.update(tr_salon.PAGES)

LEGAL = {
    "terms": {
        "title": "Koşullar | Sterr Marketing",
        "description": "sterrmarketing.com'un kullanımına, Sterr Technologies OÜ'nün web sitesi planlarına ve aylık Instagram ve TikTok aboneliklerine ilişkin koşullar.",
        "h1": "Koşullar",
        "sections": [
            ("Biz kimiz", ["Bu koşullar, Estonya'da kayıtlı bir limited şirket olan Sterr Technologies OÜ (sicil numarası 17591465), Tornimäe tn 5, 10145 Tallinn, Estonya (“Sterr Marketing”, “biz”) tarafından işletilen sterrmarketing.com'un (“Site”) kullanımını düzenler. Site'yi kullanarak ve Site üzerinden bir ödeme başlatarak bu koşulları kabul etmiş olursunuz."]),
            ("1. Instagram ve TikTok için aylık paketler", [
                "Büyüme yalnızca aylık paketler olarak, üç boyda satılır: ayda {p_starter}, {p_rising} ya da {p_pro}. Paket, iptal edilene kadar her ay yenilenen bir aboneliktir. Ödemeyi Stripe alır.",
                "Bir paketi başlatmak için önce Site'de bir hesap açarsınız: Google ile ya da size gönderdiğimiz bir kodla doğruladığınız bir e-posta adresiyle. Ayrıca Instagram ya da TikTok hesabınızın kullanıcı adına ihtiyaç duyarız; bunu telefon ve ödeme bilgilerinizle birlikte Stripe'ın ödeme sayfasında yazarsınız. Kullanıcı adı okunamazsa panelinizde sorarız; tanıtım, kullanıcı adı verildiğinde başlar. Instagram ya da TikTok hesabınızın şifresini asla istemeyiz.",
                "Her pakette profili kendi ağımızı ziyaret eden gerçek insanlara gösterir; takip etmelerini, beğenmelerini, izlemelerini ve yorum yazmalarını rica ederiz. Her kişi buna kendisi karar verir. Bu nedenle Site'deki aylık takipçi rakamları tipik aralıklardır; taahhüt ettiğimiz sabit sayılar değildir. Beğeni ve yorum takipçilerle birlikte gelir, bunlar için rakam verilmez. Teslimat her 30 günlük döneme yayılır ve paket sürerken hesabın herkese açık kalması gerekir. Beğeni, izlenme ve yorum tek başına satılmaz. Ne ilgi gören gönderiler ne de takipçilerin geldiği ülkeler seçilebilir: kitle, Site'de yayımlandığı üzere, o sırada ağımızda kimlerin bulunduğunu yansıtır.",
                "Her yenilemeden üç gün önce yenileme tarihini, tutarı ve nasıl iptal edeceğinizi içeren bir hatırlatma e-postası göndeririz. Panelinizdeki ya da ödeme sayfasındaki “Aboneliği iptal et” düğmesiyle, arama ya da onay gerekmeden dilediğiniz an iptal edebilirsiniz; iptal derhal e-postayla onaylanır. İptal, bir sonraki ödemeyi durdurur; ödenmiş dönem sonuna kadar sürer ve iptal o tarihten önce geri alınabilir. Hizmet ödemeyle birlikte başladığı için ödenmiş dönemlerin ücretleri iade edilmez.",
            ]),
            ("1.1 Devreden büyüme", [
                "Gerçek insanlara bağlı büyüme aydan aya değişir ve bir ay hedefinin altında bitebilir. Ödenmiş dönemlerin geçerli takipçi hedeflerini, önceki eksikleri kapatan teslimat da dahil olmak üzere, doğrulanmış teslimatla karşılaştırırız. Kalan bakiye, toplam geçerli hedeften doğrulanmış teslimatın çıkarılmasıyla bulunur ve hiçbir zaman sıfırın altına düşmez. Süren bir ay, yalnızca henüz bitmediği için eksik sayılmaz.",
                "Kalan bakiyeyi sonraki aylarda, o ayların normal büyümesine ek olarak ve ek ücret almadan tamamlarız. Aboneliğinizi iptal etmeniz, Stripe üzerinden otomatik ödemeleri durdurmanız ya da kayıtlı ödeme yöntemini kaldırmanız, ödenmiş dönemler için bu yükümlülüğü sona erdirmez: bakiye tamamlanana kadar karşılaştırmayı ve teslimatı sürdürürüz; yeniden abone olmanız ya da yeniden ödeme yapmanız gerekmez. Yalnızca ödeme yöntemini kaldırmak aboneliği iptal etmez; yenilemeleri durdurmak için iptal seçeneğini kullanın.",
                "Tamamlama için profilinizin herkese açık ve erişilebilir kalması gerekir. Bakiye, takipçi cinsinden ölçülen bir hizmet yükümlülüğüdür. Bu politika; emredici tüketici haklarını, geçerli iade haklarını ya da bir ödemeye itiraz etme hakkını sınırlamaz.",
            ]),
            ("2. Web sitesi ve müşteri getirme planları", [
                "Planlar (Kıvılcım {w_spark}, İvme {w_momentum}, Hakimiyet {w_dominance}; aylık, + KDV), Site'de anlatıldığı üzere bir web sitesinin kurulmasını, bir CRM'in kurulumunu, arama sonuçlarında, haritalarda ve yapay zekâ yanıtlarında görünürlük çalışmasını ve aylık reklam ve içerik çalışmasını kapsayan aylık aboneliklerdir. Platformlara ödenen reklam bütçeleri dahil değildir. İnternetten ödenen bir plan da Site'de açılan bir hesapla başlar. Ayrıntılı kapsam, başlamanızın ardından sizinle yazılı olarak kararlaştırılır.",
                "Kurduğumuz sistem ilk 90 gün içinde işletmenize müşteri getirmezse, talebiniz üzerine o dönem için ödediğiniz plan ücretlerini iade ederiz. Bunun dışında pazarlama sonuçları; pazarınız, teklifiniz ve taleplerin nasıl karşılandığı gibi birçok etkene bağlıdır ve Site'de gösterilen geçmiş işler her işletme için aynı sonuç anlamına gelmez.",
            ]),
            ("3. Rehberler", ["Site'deki rehberler genel bilgi niteliğindedir ve üzerlerinde gösterilen tarihte, bildiğimiz kadarıyla yazılmıştır. Instagram ve Google gibi platformlar ürünlerini ve kurallarını değiştirir; bir ayrıntıya göre hareket etmeden önce onların kendi yardım sayfalarına bakın."]),
            ("4. Fikri mülkiyet", ["Site'deki metinler, tasarım ve markalar Sterr Technologies OÜ'ye ya da lisans verenlerine aittir; yazılı izin olmadan kopyalanamaz ve ticari amaçla kullanılamaz. Örnek olarak gösterilen işler müşterinin onayıyla yayımlanır."]),
            ("5. Sorumluluk", ["Site olduğu gibi sunulur. Hukukun izin verdiği en geniş ölçüde, Site'nin kullanımından doğan dolaylı zararlardan ve bağlantı verdiğimiz üçüncü taraf sitelerin içeriğinden sorumlu değiliz."]),
            ("6. Kişisel veriler", ["Kişisel veriler, gizlilik politikasında anlatıldığı şekilde işlenir."]),
            ("7. Uygulanacak hukuk", ["Bu koşullar Estonya hukukuna tabidir. Tüketici sıfatıyla hareket ediyorsanız bu, yaşadığınız ülkenin emredici tüketici koruma kuralları uyarınca sahip olduğunuz hakları ortadan kaldırmaz."]),
            ("8. İletişim", ["{contact}"]),
        ],
    },
    "privacy": {
        "title": "Gizlilik Politikası | Sterr Marketing",
        "description": "Sterr Marketing (Sterr Technologies OÜ), sterrmarketing.com'da kişisel verileri nasıl toplar, kullanır ve korur.",
        "h1": "Gizlilik politikası",
        "sections": [
            ("Sorumlu kim", ["sterrmarketing.com'da işlenen kişisel verilerin veri sorumlusu, Sterr Technologies OÜ'dür (sicil numarası 17591465), Tornimäe tn 5, 10145 Tallinn, Estonya."]),
            ("1. Hangi verileri topluyoruz", [
                "Hesaplar: hesabınızı açtığınız e-posta adresi ve bu adresin doğrulandığı bilgisi. Bir şifre belirlerseniz yalnızca geri döndürülemez bir özetini (hash) saklarız; adresinize gönderdiğimiz kodu da yalnızca özet olarak saklarız. Google ile girişte, Google'ın doğruladığı e-postayı ve adı saklarız. Hesap açmadan önce seçtiğiniz paket ya da plan ve tamamlamadığınız bir kayıt, sunucumuzdaki oturumunuzda bekler; bunlardan hesap ya da sipariş oluşmaz. Instagram ya da TikTok hesabınızın şifresini asla istemeyiz.",
                "Paketler: seçtiğiniz paket ve ödeme sırasında Stripe'a verdiğiniz Instagram ya da TikTok kullanıcı adı ve telefon numarası. Aboneliğinizin durumunu ve dönemlerini, ayrıca panelinizde gösterilen teslimat rakamlarını saklarız.",
                "Ödemeler: Stripe işler. Ödeme sayfasına geçtiğinizde Stripe'a e-posta adresinizi, hesabınızın numarasını ve IP adresinizden üretilen, adresin geri okunamadığı bir işareti veririz. Kart bilgileriniz bize hiç ulaşmaz; yalnızca ödeme ve abonelik tanımlayıcılarını saklarız. Çalıntı kart deneyenleri durdurmak için Stripe'a, hesabınızla kaç ödeme sayfası açıldığını ve kaç kartın ne zaman reddedildiğini sorarız.",
                "Web sitesi planları: hesabınızın e-postası ve ödeme sırasında Stripe'a verdiğiniz ad, telefon ve işletme adı.",
                "Mesajlar: iletişim formuyla gönderdiğiniz ad, telefon numarası ya da e-posta adresi ve mesaj.",
                "Teknik veriler: IP adresi, tarayıcı bilgisi, satın almanın başlatıldığı sayfa ve varsa kampanya parametreleri (UTM, Google Ads tıklama kimliği).",
                "Bot kontrolü: ödeme başlatan, hesap açan, giriş yaptıran ve mesaj gönderen düğmeler ile formlar, bizim tarafımızdan ve Cloudflare Turnstile ile bota karşı kontrol edilir. Turnstile tarayıcınızdan ve bağlantınızdan gelen teknik sinyallere bakar, bazen bir kutuyu işaretlemenizi ister ve reklam çerezi yerleştirmez; Cloudflare bu verileri kontrol için işler.",
                "Analitik: yalnızca bildirim çubuğunda kabul ederseniz Google Analytics çerezlerle kullanım verisi toplar. Onayınız olmadan hiçbir analitik çerezi yerleştirilmez.",
            ]),
            ("2. Neden kullanıyoruz", ["Hesabınızı açmak ve e-posta adresinin size ait olduğunu kontrol etmek; sipariş ettiğiniz paketi ya da planı teslim etmek ve ilerlemesini panelinizde göstermek; bu konuda sizinle iletişim kurmak; mesajlarınızı yanıtlamak; kötüye kullanımı önlemek ve ödeme itirazlarını yönetmek; Site'nin performansını ölçmek; yasal yükümlülükleri yerine getirmek için."]),
            ("3. Hukuki dayanaklar", ["Sizinle yapılan sözleşmenin ifası, meşru menfaatlerimiz (güvenlik, hizmet kalitesi, uyuşmazlıklarda savunma), yasal yükümlülükler ve gerektiğinde açık rızanız (GDPR md. 6 ve KVKK md. 5)."]),
            ("4. Kimlerle paylaşılır", ["Kişisel verileri satmayız. Veriler yalnızca Site'yi ve hizmeti yürütmemize yardım eden sağlayıcılarla ve yalnızca gerektiği kadar paylaşılır: barındırma ve veritabanı, ödemeler (Stripe), e-posta gönderimi, web sitesi güvenliği ve bot kontrolü (Cloudflare), kendi teslimat ağımız (herkese açık kullanıcı adınız ve paketiniz) ve kabul ettiyseniz analitik. Yasanın gerektirdiği durumlarda yetkili makamlara açıklanabilir."]),
            ("5. Aktarımlar", ["Sağlayıcıların bir kısmı Avrupa Birliği'nde, bir kısmı Amerika Birleşik Devletleri'ndedir. AB dışına aktarımlar, standart sözleşme maddeleri gibi GDPR'ın öngördüğü güvencelere dayanır."]),
            ("6. Ne kadar süre saklıyoruz", ["Hesap ve paket verilerini hesabınız var olduğu sürece, sonrasında da muhasebe ve uyuşmazlıklar için yasanın gerektirdiği süreler boyunca saklarız. Sözleşmeye dönüşmeyen mesajları en fazla 24 ay saklarız. Tamamlamadığınız bir kayıt oturumunuzla birlikte, en geç son ziyaretinizden 60 gün sonra sona erer. Ardından veriler silinir ya da anonim hale getirilir."]),
            ("7. Güvenlik", ["Şifreli bağlantılar (HTTPS), kısıtlı erişim ve yetkilendirme."]),
            ("8. Haklarınız", ["Verilerinize erişim, verilerin düzeltilmesi ya da silinmesi, işlemenin kısıtlanması ya da işlemeye itiraz ve veri taşınabilirliği talebinde bulunabilir, onayınızı dilediğiniz an geri çekebilirsiniz. Estonya Veri Koruma Kurumu'na (Andmekaitse Inspektsioon) ya da yaşadığınız yerdeki makama şikâyette bulunabilirsiniz; Türkiye'deyseniz Kişisel Verileri Koruma Kurulu'na da başvurabilirsiniz."]),
            ("9. İletişim", ["{contact}"]),
        ],
    },
}
