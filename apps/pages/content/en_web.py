"""English: the website pages. One page for the offer (websites), one for local businesses, and one each for the
trades with real search demand (plumbers, electricians, hair; beauty salons are in en_beauty.py). The trade pages
exist in English only: nobody searches for them in Turkish.

Each trade page is written from how that trade's customers look for it. No results are claimed for a trade we
have not worked in: the work shown is the work we did."""

PAGES = {
    # ------------------------------------------------------------------------------------------------
    # The offer: a website paid by the month, with the work that brings customers. "Pay monthly website" is what
    # people type for it. The plan cards ("plans") and the work are shown on the local and trade pages too.
    "websites": {
        "offer": "webplans",
        "title": "Pay Monthly Website Design with Customers Included",
        "description": "A pay monthly website for small businesses: designed and written for you, with ads, a CRM and a monthly report. No customers in 90 days? Your money back.",
        "eyebrow": "Small business web design service",
        "hero_cta": "See the plans, from {w_spark} a month",
        "h1": ("A pay monthly website, ", "with the customers included."),
        "lede": "A pay monthly website is usually a template with a small fee for as long as you keep it. Ours is a small business web design "
                "service that goes on after launch. We design and write the site, bring people to it with ads and content, and put every "
                "enquiry in a CRM where you can count them. One monthly price, and no large first invoice.",
        "points": ["Designed, written and built by us", "Ads and content that bring enquiries", "No customers in 90 days? Your money back."],
        "what_title": ("What the monthly price pays for, ", "in the order it happens."),
        "what": [
            ("The website", "We write the words, design the pages and put the call and WhatsApp buttons where a thumb finds them, on your own domain. You read it and tell us what is wrong."),
            ("A list that forgets nobody", "We set up a CRM in which every call and message lands in one place, with who asked, what for and when."),
            ("Visitors", "Ads and content for the people who search for what you sell. The money for the ads never passes through us: it goes to Google or Meta."),
            ("A place where people ask", "Google, Maps and assistants such as ChatGPT get the same clear facts about your business, so that they can name it when somebody asks."),
            ("A report each month", "How many enquiries came, what each one cost, what worked and what we change next. It is written to be read."),
        ],
        "ai_title": ("People have started asking AI ", "who to call."),
        "ai_text": "“Who is a good family dentist near me?” used to be typed into Google. Now people also ask ChatGPT, Gemini and the answer "
                   "box at the top of Google. Those answers are put together from what the web says about you: your site, your Google "
                   "Business Profile, your reviews and the places that mention you. We bring these into line, so that an assistant finds "
                   "one clear story about your business.",
        "human_title": ("A done for you website, ", "and somebody to write to afterwards."),
        "human_text": "An AI tool gives you a page in five minutes. It won't work out who your customer is, and it won't tell you that the "
                      "call button has stopped working on a phone or that enquiries have dipped. We use such tools too. But people plan the "
                      "site, build it and watch it once it is live, and they read what you write.",
        "refund_title": ("No customers in 90 days? ", "Your money back."),
        "refund_text": "The site and the system around it exist to bring your business customers. If they don't in the first 90 days, we refund what you paid.",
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
        "trades": ["local", "beauty", "salons", "plumbers", "electricians"],
        "faqs": [
            ("What do the monthly website payments cover?", "The website, the CRM set-up and the monthly work: ads, content and a report. Plans start at {w_spark} a month. What you spend on the ads themselves is separate and goes straight to Google or Meta."),
            ("Is a pay monthly website cheaper than paying once?", "Not if you count only the pages: over several years a one-off build can cost less. The monthly price also pays for the upkeep and for the work that brings visitors, which a one-off build leaves to you."),
            ("Is it a done for you website, or do I write the text?", "We write it. You tell us about the business, read the draft and say what is wrong."),
            ("What does “found in AI answers” mean in practice?", "The facts about who you are, what you do and where are the same on your site and in your business listings, and written so that assistants can read them. Nobody can order a place in those answers. We make you easy to recommend."),
            ("What if no customers come?", "If the system doesn't bring your business customers in the first 90 days, we refund what you paid."),
            ("Who owns the site and the data?", "You do. The domain, the ad accounts and the CRM data are yours and stay yours."),
            ("Is this web design for small business owners in any field?", "Yes. The examples are clinics because that is where we started. The same system fits any business that lives on enquiries. If you aren't sure yours does, ask us first."),
            ("Do I have to fill in a brief before I can start?", "No. After “Start” you open an account and pay on Stripe, and we arrange everything else with you afterwards by email and WhatsApp. If you'd rather talk first, write to us."),
        ],
        "related": ["local", "g_cost", "marketing"],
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
             "lead": "The details change with the trade. A [beauty salon](beauty) lives on the second visit, a [hair salon](salons) on the stylist people ask for, a plumber on the first call.",
             "keys": ["beauty", "salons", "plumbers", "electricians"]},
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
            ("Which local businesses do you work with?", "Any business that lives on enquiries from its own area: trades, salons, clinics, repair shops, studios, restaurants. The pages for beauty salons, hair, plumbers and electricians go into detail; the same system fits the others."),
            ("I already have a Google Business Profile. Is that enough?", "It is the start. A profile brings the people who find you on the map; the website convinces the ones who check before they call, and it is what ads and AI answers point to."),
            ("Can you get me to the top of Google Maps?", "Nobody can promise a position. Google says local results depend on relevance, distance and prominence. We work on the two you can change: how well your profile and site match what people search for, and how well known your business is online."),
            ("Do you write or buy reviews?", "Never. We set up a simple way to ask your real customers, and we help you answer the reviews you get."),
            ("Do I need a site if I get work from Instagram or word of mouth?", "Those keep working. A site and a profile add the people who don't know you yet and are searching right now."),
            ("What does it cost?", "Plans start at {w_spark} a month, covering the site, the profile work, the CRM set-up and the monthly work that brings customers. Ad spend is separate and goes to the platforms."),
        ],
        "related": ["websites", "g_maps", "g_cost"],
    },
    # ------------------------------------------------------------------------------------------------
    # Main search "plumbing marketing agency". Written from how a plumber's customers look for one. We have not
    # worked for plumbers yet, and the first question says so.
    "plumbers": {
        "offer": "webplans", "parent": "local",
        "title": "Plumbing Marketing Agency: Websites and Ads for More Calls",
        "description": "A plumbing marketing agency for firms that want more calls: a site with tap-to-call, Google Maps, reviews and ads for the jobs you want. From {w_spark}.",
        "eyebrow": "Plumber marketing",
        "h1": ("A plumbing marketing agency ", "that starts with the emergency call."),
        "lede": "Somebody with water coming through the ceiling does not compare websites. They search on their phone, call the first plumber "
                "who looks real and nearby, and stop looking when someone answers. Our plumbing marketing is built for that moment: the "
                "site, the Google profile and the ads, and after it the bigger planned jobs that pay better.",
        "points": ["A call button on every screen", "Found on Google Maps in the areas you cover", "No customers in 90 days? Your money back."],
        "blocks": [
            {"kind": "prose", "title": ("Plumbing website design ", "for two kinds of customer."),
             "paras": [
                 "The emergency customer is on a phone and in a hurry. They need three things in the first screen: that you do this job, that you come to their area, and a number they can tap. Everything else can wait further down the page.",
                 "The planned customer is fitting a bathroom or replacing a boiler. They have time, they read, and they compare two or three firms. For them the site has to show the work: photos of finished jobs, what is included, who will turn up, and what happens after they ask for a quote.",
                 "Many sites in the trade are built for neither. They open with a paragraph about the company and hide the phone number in the footer.",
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
            {"kind": "list", "title": ("Plumbing leads from Google Maps, ", "where most emergency calls start."),
             "items": [
                 ("The right category and services", "“Plumber” as the primary category, with heating, drainage and the rest listed as services."),
                 ("A service area, not just an address", "If you travel to customers, the profile should say where, town by town."),
                 ("Reviews that mention the job", "“Fixed our boiler the same evening” does more than five stars with no words. We set up the link; you ask every customer."),
             ]},
            {"kind": "webplans"},
            {"kind": "callout", "title": "Plumber advertising: which jobs do you want more of?",
             "text": "Ads and pages can be pointed at the work that pays: boiler installations rather than dripping taps, or the other way round if you want the phone busy. Tell us when you start and the monthly work follows it."},
            {"kind": "work"},
        ],
        "faqs": [
            ("Are you a plumbing marketing company with plumbers as clients?", "Not yet. The sites we show are the ones we built: clinics and a patient platform. The system is the same for any business that lives on local enquiries, and this page describes what we change for plumbing."),
            ("What do your plumbing marketing services include?", "The website, your Google Business Profile, a way to ask for reviews, ads in the areas you cover, a CRM and a monthly report. Plans start at {w_spark} a month. Ad spend is separate and paid straight to Google or Meta."),
            ("Do you sell plumber leads?", "No. Leads that are for sale usually go to several firms at once. Calls from your own site and your own profile come to you alone."),
            ("Do I need a website if I'm on Google Maps already?", "The profile gets the emergency calls. The website wins the planned jobs, where people compare, and it is where ads send people."),
            ("How do I know it is working?", "Every call, message and quote request is counted and listed in the CRM, and the monthly report shows what each one cost."),
        ],
        "related": ["local", "electricians", "g_maps"],
    },
    # ------------------------------------------------------------------------------------------------
    # Main search "marketing for electricians". Written from how an electrician's customers look for one. We have
    # not worked for electricians yet, and the first question says so.
    "electricians": {
        "offer": "webplans", "parent": "local",
        "title": "Marketing for Electricians: a Website That Wins Better Jobs",
        "description": "Marketing for electricians: a website with a page for each job, your registration up front, Google Maps and ads in your area. From {w_spark} a month.",
        "eyebrow": "Electrician marketing",
        "h1": ("Marketing for electricians ", "that wins the jobs worth having."),
        "lede": "An electrician is let into someone's home to work on something that can burn it down. Before a customer calls, they want to "
                "know two things: that you are qualified, and that you do exactly the job they need. Our marketing for electricians answers "
                "both in the first screen, on your website and on Google.",
        "points": ["Your registration and insurance where people look first", "A page for every job, from fuse boards to EV chargers", "No customers in 90 days? Your money back."],
        "blocks": [
            {"kind": "prose", "title": ("Electrician web design ", "starts with trust."),
             "paras": [
                 "With most trades a customer worries about the price. With electrics they worry about safety, and then about the price. A site that shows your registration body and number, your insurance and your name answers the first worry before it is asked.",
                 "The second question is whether you do their job. “Electrician” covers a socket that stopped working, a full rewire, an inspection report for a landlord and a car charger on the drive. Customers search for the job by name, and they call the firm whose page was about that job.",
             ]},
            {"kind": "list", "title": ("What a website for electricians needs, ", "in order of importance."),
             "items": [
                 ("Registration, up front", "The scheme you belong to and your number (NICEIC or NAPIT in the UK, your state licence in the US), next to the phone number, on every page."),
                 ("A page for each job", "Rewiring, fuse board or panel upgrades, inspection and testing, EV charger installation, lighting, fault finding. One search, one page, one clear answer."),
                 ("Domestic and commercial, separated", "A landlord, a homeowner and a shop fitter are three different customers. Each should land on a page written for them."),
                 ("Emergency contact that works at night", "If you take call-outs, say so and put the number where a thumb can reach it. If you don't, say that too."),
                 ("Photos of finished work", "A tidy fuse board tells a customer more about how you work than any paragraph."),
                 ("A quote request that takes a photo", "Most quotes start with a picture of the board. The site sends it to your phone and files it in the CRM."),
             ]},
            {"kind": "list", "title": ("Electrician leads worth having: ", "the newer jobs."),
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
            ("Are you an electrician marketing agency with electricians as clients?", "Not yet. The sites we show are clinics and a patient platform, because those are the ones we have built. What stays the same is the system for local enquiries; what changes for electrical work is on this page."),
            ("I get enough work by word of mouth. Why would I need this?", "Word of mouth brings the jobs people happen to mention. A site and ads let you choose: more EV chargers, more commercial work, fewer small call-outs."),
            ("Can electrician advertising run only for certain jobs?", "Yes. Each job has its own page, and ads can point at the ones you want more of, in the areas you choose."),
            ("Does this work as electrical contractor marketing too?", "Yes, with other pages. A contractor is chosen on finished projects, sectors and capacity, so those come first, and the quote request takes drawings instead of a photo of the fuse board."),
            ("What does it cost?", "Plans start at {w_spark} a month. Ad spend is separate and paid straight to Google or Meta."),
        ],
        "related": ["local", "plumbers", "g_maps"],
    },
    # ------------------------------------------------------------------------------------------------
    # Hair: "hair salon marketing" and "barber website". One idea: people follow a pair of hands, so the work is for the
    # second chair, the one that still has room. Nails, lashes, brows and skin have a page of their own (en_beauty.py).
    "salons": {
        "offer": "webplans", "parent": "local",
        "title": "Hair Salon Marketing and Barber Website Design That Books",
        "description": "Hair salon marketing for every chair: a page for each stylist, prices by length, a barber website on one screen, Google Maps, Instagram. From {w_spark}.",
        "eyebrow": "For hairdressers and barbers",
        "h1": ("Hair salon marketing ", "for every chair in the room."),
        "lede": "People do not follow a salon, they follow a pair of hands. So one stylist is booked out until the end of the month while "
                "the next chair has room on Saturday. Our salon marketing gives each of your people a page, pictures and a booking button "
                "of their own, and sends whoever searches for a cut, a colour or a fade to the chair that has time.",
        "points": ["A page and a booking button for each chair", "Pictures of your own cuts and colours", "No customers in 90 days? Your money back."],
        "blocks": [
            {"kind": "drawn", "draw": "partials/_chairs.html", "id": "chairs", "title": ("A hair salon marketing strategy ", "for the chair that has room."),
             "paras": [
                 "Read your book by chair, not by day. The owner is full, the senior stylist is full, and whoever joined in spring has room at ten, at noon and at half past four. Advertising the salon makes the first two fuller and changes nothing for the third.",
                 "So the strategy is made of names. Who does curls, who does blondes, who cuts a short grey crop so that it still sits after six weeks? Each of them gets their own work, their own prices and their own days on the site. When the first choice has nothing left before the wedding, the page shows who does.",
                 "It also makes you less nervous about losing one person, because the salon is known for more than one.",
             ],
             # An example day from nine to six in quarters of an hour: (words, quarters, kind). "room" shows the time that is open.
             "day": {
                 "picture": "An example Saturday in a salon with three chairs, nine to six. The owner and the senior stylist are booked all day. The third chair has room at ten, at noon and from half past four.",
                 "hours": ["9 am", "10", "11", "12", "1 pm", "2", "3", "4", "5"],
                 "chairs": [
                     ("The owner", "full", [("Cut", 4, ""), ("Colour", 6, ""), ("", 2, "slot--wait"), ("Dry", 4, ""), ("", 2, "slot--off"), ("Balayage", 8, ""), ("", 2, "slot--wait"), ("Dry", 4, ""), ("Cut", 4, "")]),
                     ("Senior stylist", "full", [("Curls", 5, ""), ("Cut", 4, ""), ("Blonde", 7, ""), ("", 2, "slot--wait"), ("Dry", 4, ""), ("", 2, "slot--off"), ("Cut", 4, ""), ("Curls", 5, ""), ("Cut", 3, "")]),
                     ("Joined in spring", "3½ hours of room", [("Cut", 4, ""), ("10", 4, "is-empty"), ("Cut", 4, ""), ("12", 4, "is-empty"), ("", 2, "slot--off"), ("Colour", 6, ""), ("", 2, "slot--wait"), ("Dry", 4, ""), ("4:30", 6, "is-empty")]),
                 ],
                 "legend": [("", "taken"), ("slot--wait", "a colour develops"), ("is-empty", "room")],
                 "say": "An example Saturday. An ad for the salon brings people who ask for the first two chairs. An ad with a name in it brings them to the third.",
             }},
            {"kind": "list", "title": ("Hair salon website design, ", "chair by chair."),
             "lead": "Most salon website design starts with the room: the mirrors, the lamps, the logo. Your clients start with somebody's hair.",
             "items": [
                 ("A page for each stylist", "Ten pictures of their own work, what they are known for, and the days they are in. This is the page a client sends to a friend."),
                 ("Prices by length and by hands", "Short, shoulder, long. Junior, senior, owner. And whether the blow-dry is included. “From” is fine if the page says what moves the price."),
                 ("Colour starts with two photos", "The hair as it is and the hair they want, sent before anybody blocks four hours for a correction. The page asks for both."),
                 ("Hair like theirs", "Curls, coils, fine hair, grey hair. People look for somebody who has cut hair like their own, so the gallery is sorted that way and not by date."),
                 ("A button with a name on it", "“Book with Sam”, not “Book now”. It opens the right diary in the system you already use, or a message to your phone."),
                 ("The late evening and the closed day", "Opening hours, the evening you stay longer, where to park. The same on Google, down to the minute."),
             ]},
            {"kind": "drawn", "draw": "partials/_phone.html", "id": "barber", "title": ("A barber website ", "fits on one screen."),
             "lead": "Somebody stands outside with half an hour to spare. This is the screen that gets them into a chair, drawn for an invented shop.",
             "phone": {
                 "picture": "A phone with the first screen of an invented barbershop's website: which barbers are in today and who has time next, three prices with their minutes, when walking in works, the way there and a booking button.",
                 "name": "Your Shop", "line": "Barbers, open today until 7 pm",
                 "lines": [
                     ("cap", "Today", "", "", "1"),
                     ("in", "Sam", "walk in until 1 pm", "", ""),
                     ("in", "Jo", "next at 3:15 pm", "", ""),
                     ("in", "Ali", "back on Friday", "", ""),
                     ("cap", "Prices", "", "", "2"),
                     ("row", "Cut", "30 min", "$35", ""),
                     ("row", "Skin fade", "45 min", "$42", ""),
                     ("row", "Beard", "15 min", "$18", ""),
                     ("box", "Walk in before 1 pm, book after.", "", "", "3"),
                     ("small", "Your street, side door. Parking behind the shop.", "", "", "4"),
                     ("press", "Book Jo, 3:15 pm", "", "", "5"),
                 ],
             },
             "notes": [
                 ("Who is in today", "Names, faces and days. A regular wants to know that before crossing town for a fade."),
                 ("Cut, fade, beard", "Three lines with the price and the minutes. In a barbershop most questions end there."),
                 ("Walk in or book", "Say which. If it is both, say when: “before 1 pm” helps, “subject to availability” does not."),
                 ("The way there", "The street, the door, the parking. One tap opens the map."),
                 ("The next open chair", "The button offers whoever has time next. Nobody with half an hour wants to compare three diaries."),
             ],
             "after": "Barber shop website design can stop here for a while. A skin fade, a beard or a child's first haircut can have a page of its own later, because people search for each of them."},
            {"kind": "list", "title": ("Hair salon marketing ideas ", "for a quiet chair."),
             "items": [
                 ("The second name on the phone", "When the first choice is full, don't say “nothing until March”. Say who has Thursday, and which cut on your page is theirs."),
                 ("Your followers, their work", "If people follow the salon because of you, let every third picture be a colleague's, with the name under it."),
                 ("One evening with five models", "A new stylist needs pictures of the cut nobody has asked them for yet. One evening gives them something to show."),
                 ("The half hour inside a colour", "While a colour develops, a chair and two hands wait. A fringe trim or a dry cut fits in. Give it a name and put it on the price list."),
                 ("The bride and her bridesmaids", "She wants the owner. The bridesmaids need every other chair on the same morning. Offer that morning on a page of its own, as one booking."),
                 ("Room today, with a name", "“Mia has four thirty”, on the window, in the story and on your Google profile. A name and a time can be answered. “We have availability” cannot."),
             ]},
            {"kind": "list", "title": ("On Google Maps, ", "hair has words of its own."),
             "items": [
                 ("Hair salon or barber shop", "Two categories and two searches. Take the one most of your clients would say, and add the other only if you do both."),
                 ("The name of the cut", "“Skin fade”, “copper balayage”, “curly bob”. People type it, so it belongs under the photo on your site and among your services on Google."),
                 ("The review comes a day later", "A haircut is judged the next morning, after the first wash at home. That is when the link should arrive, not at the till."),
             ]},
            {"kind": "callout", "title": "Nails, lashes, brows or skin under the same roof?",
             "text": "They fill in another way: the same client is due again every few weeks, and what stays empty is the morning, not the chair. There is a page for that, with a plan for twelve weeks and a calculator for the empty hours.",
             "to": "beauty", "to_label": "Beauty salon marketing plan"},
            {"kind": "webplans"},
            {"kind": "callout", "title": "Instagram is half of a hair salon's marketing",
             "text": "From the Momentum plan up, organic Instagram growth for your area is included. If you only want the Instagram part, our monthly promotion packages start at {p_starter}; read first who is in our network, because it is international and a salon's customers are local.",
             "to": "promotion", "to_label": "How the Instagram part works"},
            {"kind": "work"},
        ],
        "faqs": [
            ("Are you a salon marketing agency with hair salons as clients?", "Not yet. The work on this page is ours, clinics and a patient platform, and none of it is a salon. What changes for hair is written above, so you can judge it before you pay."),
            ("What is in your salon marketing services?", "The site with a page for each chair, the Google profile, ads for the chairs that have room, a list of every call and message, and a report each month. Plans start at {w_spark} a month. Ad spend is separate and paid straight to Google or Meta."),
            ("What happens to the page when a stylist leaves?", "It comes down, and its address leads to whoever takes over the chair. Some clients will follow the stylist. The ones who search for the cut still find your salon."),
            ("We already take bookings through an app. Do we have to change?", "No. The site sends people to the booking system you already use. We only make the way there shorter."),
            ("Is barbershop marketing any different?", "It is about today. A fade grows out in weeks, the decision takes a minute, and many people walk in. So who is in, the next open time and the way there come first, and the gallery comes second. Barber marketing that shows a mood and hides the opening hours has it the wrong way round."),
            ("Is a barber website worth it for a single chair?", "If your book is full, probably not yet. If it has holes, start with a complete Google profile and one page with the prices, your face and a button."),
            ("Can you run our Instagram for us?", "We don't post for you: nobody takes pictures of your work better than you do. We bring people to the account and tell you what to fix on the profile."),
        ],
        "related": ["beauty", "local", "g_maps"],
    },
}
