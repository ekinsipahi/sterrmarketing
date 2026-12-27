"""English: the website pages. One page for the offer (websites), one for local businesses, and one each for the
trades with real search demand (plumbers, electricians, salons and barbers). The trade pages exist in English
only: nobody searches for them in Turkish.

Each trade page is written from how that trade's customers look for it. No results are claimed for a trade we
have not worked in: the work shown is the work we did."""

PAGES = {
    # ------------------------------------------------------------------------------------------------
    "websites": {
        "offer": "webplans",
        "title": "Small Business Website Design That Brings Customers",
        "description": "Small business website design, built for you start to finish, with the ads, CRM and Google and AI visibility that bring customers. From {w_spark} a month.",
        "eyebrow": "Websites + customer acquisition",
        "hero_cta": "See the plans, from {w_spark} a month",
        "h1": ("Small business website design, ", "with the customers included."),
        "lede": "Most small business websites look fine and bring nobody. We build yours from the first line to launch, send the right people to "
                "it every month, catch every enquiry in a CRM and get you found where people now ask: Google, Maps and AI answers like ChatGPT.",
        "points": ["Built for you, start to finish", "Ads and content that bring enquiries", "No customers in 90 days? Your money back."],
        "what_title": ("What you get, ", "in the order it happens."),
        "what": [
            ("Your website, written and built", "Design, words, pages, WhatsApp and call buttons, on your own domain. You review it; you don't write a line."),
            ("A CRM set up for you", "Every call, message and enquiry lands in one list: who asked, what for and when. Nobody is forgotten."),
            ("Visitors, every month", "Ads and content aimed at the people who are looking for what you sell. Ad spend is paid directly to the platforms."),
            ("Found on Google, Maps and in AI answers", "Your business set up so that Google, Google Maps and assistants like ChatGPT can find it, understand it and recommend it."),
            ("A report you can read", "Enquiries, cost per enquiry, what worked, what we change next. Every month."),
        ],
        "ai_title": ("People have started asking AI ", "who to call."),
        "ai_text": "“Who is a good family dentist near me?” used to be typed into Google. Now it is also asked of ChatGPT, Gemini and "
                   "the answer box at the top of Google itself. Those answers are built from what the web says about you: your site, "
                   "your Google Business Profile, your reviews, the places that mention you. We set all of it up so the answer can be you.",
        "human_title": ("Not an AI site builder. ", "People who answer for the result."),
        "human_text": "An AI tool will give you a page in five minutes. It won't work out who your customer is, run your ads, notice "
                      "that the call button on your phone layout is broken, or call you when enquiries dip. We use AI as a tool. People plan, "
                      "build and run your system, and people answer for it.",
        "refund_title": ("No customers? ", "You get your money back."),
        "refund_text": "The site and the system around it exist to bring your business customers. If they don't in the first 90 days, we refund what you paid. We would rather return the money than keep a client we can't help.",
        "plans": {
            "spark": {"name": "Spark", "for": "A steady flow of enquiries from one or two channels",
                      "items": ["Your website, built start to finish", "CRM set-up", "Google, Maps and AI visibility set-up", "Ads on Google or Meta", "Monthly content", "Monthly results report"]},
            "momentum": {"name": "Momentum", "for": "Growing on several channels at once",
                         "items": ["Everything in Spark", "Ads on Google and Meta", "AI-assisted content distribution", "Organic Instagram growth for your area"]},
            "dominance": {"name": "Dominance", "for": "Leading your market across countries and languages",
                          "items": ["Everything in Momentum", "A dedicated content team", "Weekly reporting and calls"]},
        },
        "work": [
            ("dentaltourism.tr", "https://dentaltourism.tr/", "img/dentaltourism.webp", "A patient platform that takes enquiries in 16 languages."),
            ("drdevrim.com", "https://drdevrim.com/", "img/drdevrim.webp", "A multilingual dental clinic site with booking and WhatsApp."),
            ("devrimbirikensipahi.com.tr", "https://devrimbirikensipahi.com.tr/", "img/devrimbirikensipahi.webp", "A clinic site built for local patients."),
        ],
        "trades_title": ("Written for your trade, ", "not for “businesses”."),
        "trades_lead": "A plumber's customer and a salon's customer search in different ways and need different things from the page. These go through it trade by trade.",
        "trades": ["local", "plumbers", "electricians", "salons"],
        "faqs": [
            ("How much does a small business website cost with you?", "Plans start at {w_spark} a month. That covers the website, the CRM set-up and the monthly work that brings customers. Ad spend is separate and paid to the platforms."),
            ("Do you only build the site, or also bring customers?", "Both. The site is the start. The monthly system of ads, content and follow-up is what turns it into enquiries."),
            ("What does “found in AI answers” mean in practice?", "We structure your site and your business listings so assistants like ChatGPT and Google's AI answers can read who you are, what you do and where. Nobody can order a place in those answers; we make you the easy one to recommend."),
            ("What if I don't get customers?", "If the system doesn't bring your business customers in the first 90 days, we refund what you paid."),
            ("Who owns the site and the data?", "You do. The site is on your domain, and your ad accounts and CRM data stay yours."),
            ("Is this only for clinics?", "No. The examples are clinics because that is where we started. The same system works for any local or service business that lives on enquiries."),
            ("Do I have to fill in a brief before I can start?", "No. After “Start” you open an account and pay on Stripe, and we arrange everything else with you afterwards by email and WhatsApp. If you'd rather talk first, write to us."),
        ],
        "related": ["local", "g_cost", "about"],
    },
    # ------------------------------------------------------------------------------------------------
    "local": {
        "offer": "webplans",
        "title": "Local Business Website Design + Google Maps Visibility",
        "description": "Local business website design with the part that makes the phone ring: Google Business Profile, Maps, reviews and AI answers. From {w_spark} a month.",
        "eyebrow": "Websites for local businesses",
        "h1": ("Local business website design ", "that makes the phone ring."),
        "lede": "A local customer doesn't browse. They search “near me”, look at three names on a map, read a couple of reviews and call one. "
                "We build your website and set up everything around it, your Google Business Profile, your reviews, the way AI assistants "
                "read you, so that the one they call is you.",
        "points": ["A site built for calls, messages and bookings", "Google Business Profile set up and kept up", "No customers in 90 days? Your money back."],
        "blocks": [
            {"kind": "list", "title": ("A local customer decides ", "in four places."),
             "lead": "Most local businesses look after one of these. The customer checks all four in under a minute.",
             "items": [
                 ("The map", "The few businesses Google shows on the map are the ones most people choose between. Google says it ranks them on relevance, distance and prominence."),
                 ("Your Google Business Profile", "Hours, photos, services, reviews and the call button. For many customers this is your whole shop window."),
                 ("Your website", "Where the careful ones go to check: do you do this job, do you come to my area, what does it cost, how do I reach you now."),
                 ("An AI answer", "“Who is a good electrician in my area?” is now asked of assistants too. They answer from your site, your profile and your reviews."),
             ]},
            {"kind": "list", "title": ("What we set up, ", "and keep running."),
             "items": [
                 ("The website", "A page for each service and each area you cover, a call button and a WhatsApp button on every screen, and a clear way to ask for a quote or a booking."),
                 ("Google Business Profile optimization", "The right primary category, every service listed, real photos, correct hours, the areas you serve, and regular updates."),
                 ("Reviews, asked for properly", "A short link and a simple habit: ask every happy customer. We never write reviews and never offer anything in exchange for one."),
                 ("Readable by AI", "The same facts, in the same words, on your site and your listings, marked up so assistants can tell who you are, what you do and where."),
             ]},
            {"kind": "links", "title": ("Trade by trade: ", "what your customers look for."),
             "lead": "The details change with the trade. Salons and barbers live on bookings, photos and reviews; this page goes through them.",
             "keys": ["plumbers", "electricians", "salons"]},
            {"kind": "webplans"},
            {"kind": "callout", "title": "No customers? You get your money back.",
             "text": "The site and the system around it exist to bring your business customers. If they don't in the first 90 days, we refund what you paid."},
            {"kind": "work"},
            {"kind": "prose", "title": ("What nobody can sell you, ", "whatever they say."),
             "paras": [
                 "Nobody can buy the first place on Google Maps, and nobody can order a mention in an AI answer. Anyone who promises a position is selling something else. What can be done is the work those systems reward: a complete and accurate profile, a site that answers the customer's question, real reviews that keep arriving, and the same details everywhere your business is listed.",
                 "That work is not exciting, and it is most of the job. The rest is advertising: paying to be seen today by people searching today, while the slower work builds.",
             ],
             "to": "g_maps", "to_label": "Read: how to get your business on Google Maps"},
        ],
        "faqs": [
            ("Which local businesses do you work with?", "Any business that lives on enquiries from its own area: trades, salons, clinics, repair shops, studios, restaurants. The pages for plumbers, electricians and salons go into detail; the same system fits the others."),
            ("I already have a Google Business Profile. Is that enough?", "It is the start. A profile brings the people who find you on the map; the website convinces the ones who check before they call, and it is what ads and AI answers point to."),
            ("Can you get me to the top of Google Maps?", "Nobody can promise a position. Google says local results depend on relevance, distance and prominence. We work on the two you can change: how well your profile and site match what people search for, and how well known your business is online."),
            ("Do you write or buy reviews?", "Never. We set up a simple way to ask your real customers, and we help you answer the reviews you get."),
            ("Do I need a site if I get work from Instagram or word of mouth?", "Those keep working. A site and a profile add the people who don't know you yet and are searching right now."),
            ("What does it cost?", "Plans start at {w_spark} a month, covering the site, the profile work, the CRM set-up and the monthly work that brings customers. Ad spend is separate and goes to the platforms."),
        ],
        "related": ["websites", "g_maps", "g_cost"],
    },
    # ------------------------------------------------------------------------------------------------
    "plumbers": {
        "offer": "webplans", "parent": "local",
        "title": "Plumber Website Design and Marketing That Gets Calls",
        "description": "Plumber website design and marketing built for the emergency call: tap-to-call, Google Maps, reviews and ads for the jobs you want. From {w_spark} a month.",
        "eyebrow": "Websites for plumbers",
        "h1": ("Plumber website design ", "built for the emergency call."),
        "lede": "Somebody with water coming through the ceiling does not compare websites. They search on their phone, call the first plumber "
                "who looks real and nearby, and stop looking when someone answers. We build your site and your Google presence for that "
                "moment, and for the bigger planned jobs that pay better.",
        "points": ["A call button on every screen", "Found on Google Maps in the areas you cover", "No customers in 90 days? Your money back."],
        "blocks": [
            {"kind": "prose", "title": ("Two kinds of plumbing customer, ", "two kinds of page."),
             "paras": [
                 "The emergency customer is on a phone and in a hurry. They need three things in the first screen: that you do this job, that you come to their area, and a number they can tap. Everything else can wait further down the page.",
                 "The planned customer is fitting a bathroom or replacing a boiler. They have time, they read, and they compare two or three firms. For them the site has to show the work: photos of finished jobs, what is included, who will turn up, and what happens after they ask for a quote.",
                 "Most plumbers' websites are built for neither. They open with a paragraph about the company and hide the phone number in the footer.",
             ]},
            {"kind": "list", "title": ("What a plumber's site needs, ", "in order of importance."),
             "items": [
                 ("Tap-to-call and WhatsApp, always visible", "At the top of every page and fixed to the bottom of the phone screen. An emergency customer should never have to scroll for the number."),
                 ("A page for each job you want", "Leaks, blocked drains, boiler repair, boiler installation, bathrooms. People search for the job, not for “plumber”, and each page answers one search."),
                 ("The areas you cover, by name", "Towns and districts written out. It tells the customer you'll come, and tells Google where you are relevant."),
                 ("Proof you are who you say", "Your licence or registration number where people can see it (Gas Safe in the UK), insurance, real photos of you, the van and the work."),
                 ("Hours and call-out terms, plainly", "Whether you take calls at night, and how a call-out is charged. People call the firm that told them."),
                 ("A quote request for planned work", "A message with a photo is enough. The site passes it to your phone and into the CRM, so no job is lost in a missed call."),
             ]},
            {"kind": "list", "title": ("And on Google Maps, ", "where most emergency calls start."),
             "items": [
                 ("The right category and services", "“Plumber” as the primary category, with heating, drainage and the rest listed as services."),
                 ("A service area, not just an address", "If you travel to customers, the profile should say where, town by town."),
                 ("Reviews that mention the job", "“Fixed our boiler the same evening” does more than five stars with no words. We set up the link; you ask every customer."),
             ]},
            {"kind": "webplans"},
            {"kind": "callout", "title": "Which jobs do you want more of?",
             "text": "Ads and pages can be pointed at the work that pays: boiler installations rather than dripping taps, or the other way round if you want the phone busy. Tell us when you start and the monthly work follows it."},
            {"kind": "work"},
        ],
        "faqs": [
            ("Have you built websites for plumbers before?", "The sites we show are the ones we built: clinics and a patient platform. The system is the same for any business that lives on local enquiries, and this page describes what we change for plumbing."),
            ("Do I need a website if I'm on Google Maps already?", "The profile gets the emergency calls. The website wins the planned jobs, where people compare, and it is where ads send people."),
            ("Will I get calls from outside my area?", "The site and the profile name the areas you cover, and ads run only in those areas."),
            ("How do I know it is working?", "Every call, message and quote request is counted and listed in the CRM, and the monthly report shows what each one cost."),
            ("What does it cost?", "Plans start at {w_spark} a month. Ad spend is separate and paid straight to Google or Meta."),
        ],
        "related": ["local", "electricians", "g_maps"],
    },
    # ------------------------------------------------------------------------------------------------
    "electricians": {
        "offer": "webplans", "parent": "local",
        "title": "Electrician Website Design and Marketing for More Jobs",
        "description": "Electrician website design and marketing: a page for each job, your registration up front, Google Maps and ads in your area. From {w_spark} a month.",
        "eyebrow": "Websites for electricians",
        "h1": ("Electrician website design ", "that wins the jobs worth having."),
        "lede": "An electrician is let into someone's home to work on something that can burn it down. Before a customer calls, they want to "
                "know two things: that you are qualified, and that you do exactly the job they need. We build a site and a Google presence "
                "that answer both in the first screen.",
        "points": ["Your registration and insurance where people look first", "A page for every job, from fuse boards to EV chargers", "No customers in 90 days? Your money back."],
        "blocks": [
            {"kind": "prose", "title": ("Trust comes first ", "in this trade."),
             "paras": [
                 "With most trades a customer worries about the price. With electrics they worry about safety, and then about the price. A site that shows your registration body and number, your insurance and your name answers the first worry before it is asked.",
                 "The second question is whether you do their job. “Electrician” covers a socket that stopped working, a full rewire, an inspection report for a landlord and a car charger on the drive. Customers search for the job by name, and they call the firm whose page was about that job.",
             ]},
            {"kind": "list", "title": ("What an electrician's site needs, ", "in order of importance."),
             "items": [
                 ("Registration, up front", "The scheme you belong to and your number (NICEIC or NAPIT in the UK, your state licence in the US), next to the phone number, on every page."),
                 ("A page for each job", "Rewiring, fuse board or panel upgrades, inspection and testing, EV charger installation, lighting, fault finding. One search, one page, one clear answer."),
                 ("Domestic and commercial, separated", "A landlord, a homeowner and a shop fitter are three different customers. Each should land on a page written for them."),
                 ("Emergency contact that works at night", "If you take call-outs, say so and put the number where a thumb can reach it. If you don't, say that too."),
                 ("Photos of finished work", "A tidy fuse board tells a customer more about how you work than any paragraph."),
                 ("A quote request that takes a photo", "Most quotes start with a picture of the board. The site sends it to your phone and files it in the CRM."),
             ]},
            {"kind": "list", "title": ("Newer jobs, ", "where the searches are growing."),
             "lead": "These are jobs people research for weeks before they call anyone. The firm with a clear page gets the call.",
             "items": [
                 ("EV charger installation", "What it involves, which chargers you fit, what the customer needs at home, and how the quote works."),
                 ("Inspection reports for landlords", "What the report covers, how long the visit takes and what happens if something fails."),
                 ("Solar and battery work", "If you do it, it needs its own page. If you don't, leave it off: wrong enquiries cost you evenings."),
             ]},
            {"kind": "webplans"},
            {"kind": "callout", "title": "On Google Maps",
             "text": "We set up the profile with “Electrician” as the primary category, every service listed, the areas you cover and a review link your customers can use from their phone. Reviews that name the job, “fitted our charger in a morning”, are the ones that bring the next call."},
            {"kind": "work"},
        ],
        "faqs": [
            ("Have you built websites for electricians before?", "The sites we show are the ones we built: clinics and a patient platform. The system is the same for any business that lives on local enquiries, and this page describes what we change for electrical work."),
            ("I get enough work by word of mouth. Why would I need this?", "Word of mouth brings the jobs people happen to mention. A site and ads let you choose: more EV chargers, more commercial work, fewer small call-outs."),
            ("Can the ads run only for certain jobs?", "Yes. Each job has its own page, and ads can point at the ones you want more of, in the areas you choose."),
            ("How do I know it is working?", "Every call, message and quote request is counted and listed in the CRM, and the monthly report shows what each one cost."),
            ("What does it cost?", "Plans start at {w_spark} a month. Ad spend is separate and paid straight to Google or Meta."),
        ],
        "related": ["local", "plumbers", "g_maps"],
    },
    # ------------------------------------------------------------------------------------------------
    "salons": {
        "offer": "webplans", "parent": "local",
        "title": "Salon and Barber Website Design + Marketing That Books",
        "description": "Salon marketing and barber website design built around the booking: prices, real photos, Google Maps and Instagram working together. From {w_spark} a month.",
        "eyebrow": "Websites for salons and barbers",
        "h1": ("Salon and barber websites ", "built around the booking."),
        "lede": "People choose a hairdresser, a barber or a beauty salon with their eyes. They look at the work on Instagram, check the "
                "price and the opening hours, and book where it takes the fewest taps. We build a site that does those three things, set "
                "up your Google Business Profile, and can grow the Instagram account that fills the chair.",
        "points": ["Booking in two taps, from any page", "Your prices and your own work, not stock photos", "No customers in 90 days? Your money back."],
        "blocks": [
            {"kind": "prose", "title": ("A salon is chosen ", "in three looks."),
             "paras": [
                 "First the work. A new customer wants to see hair, nails, skin or fades done by the people in your chairs, recently. That lives on Instagram and in the photos on your Google profile, and the website should show the same pictures, not a model from a photo library.",
                 "Then the practical part: what does it cost, when are you open, where are you, can I park. A surprising number of salon sites hide the price list. The customer who can't find it books somewhere that showed it.",
                 "Then the booking. Every extra step loses people. The button should be on every screen and open the booking system you already use, or a message to your phone.",
             ]},
            {"kind": "list", "title": ("What a salon or barber site needs, ", "in order of importance."),
             "items": [
                 ("A booking button on every screen", "Linked to the booking system you already use, or to WhatsApp if you book by message. We don't make you change how you work."),
                 ("The price list, complete", "Every service with its price or its starting price. It is the page a new customer looks for first."),
                 ("Your own photos", "Recent work, the room, the team. Taken on a phone is fine; taken somewhere else is not."),
                 ("Who does what", "A short page for each stylist or barber, with their work. Regulars follow people, not logos."),
                 ("Hours, address and a map", "With the late evenings and the closed day stated, and the same on Google."),
                 ("Your Instagram, shown properly", "The latest work on the site, and a clear way from Instagram to the booking."),
             ]},
            {"kind": "list", "title": ("On Google, ", "where “near me” happens."),
             "items": [
                 ("The right categories", "Hair salon, barber shop, nail salon, beauty salon: the primary category decides which searches show you."),
                 ("Photos, added every week", "A profile with fresh pictures of real work looks open and busy. An empty one looks closed."),
                 ("Reviews, asked at the till", "A small card with a code that opens the review page. We set it up; you hand it over."),
             ]},
            {"kind": "webplans"},
            {"kind": "callout", "title": "Instagram is half of a salon's marketing",
             "text": "From the Momentum plan up, organic Instagram growth for your area is included. If you only want the Instagram part, our monthly promotion packages start at {p_starter}; read first who is in our network, because it is international and a salon's customers are local.",
             "to": "promotion", "to_label": "How the Instagram part works"},
            {"kind": "work"},
        ],
        "faqs": [
            ("Have you built websites for salons or barbers before?", "The sites we show are the ones we built: clinics and a patient platform, with booking and WhatsApp. The system is the same for any business that lives on local bookings, and this page describes what we change for salons and barbers."),
            ("We already take bookings through an app. Do we have to change?", "No. The site sends people to the booking system you already use. We only make the way there shorter."),
            ("Is a website worth it for a single barber's chair?", "If your book is full, probably not yet. If you have empty hours, a complete Google profile and a simple site with prices and a booking button are the first things to put right."),
            ("Can you run our Instagram for us?", "We don't post for you: nobody takes pictures of your work better than you do. We bring people to the account and tell you what to fix on the profile."),
            ("What does it cost?", "Plans start at {w_spark} a month. Ad spend is separate and paid straight to Google or Meta."),
        ],
        "related": ["local", "promotion", "g_maps"],
    },
}
