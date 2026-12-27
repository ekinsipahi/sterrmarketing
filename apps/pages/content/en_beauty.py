"""English: the page for beauty salons and one-person studios (nails, lashes, brows, waxing, skin). English only.
One idea runs through it: a beauty client comes back every few weeks, so the work is about the second visit and the
empty hours. Hair has its own page ("salons" in en_web.py), with another idea; no sentence stands on both.

"Your Salon" is an invented name, and every price is an example: the sums are in apps/pages/week.py. We have not
worked for a beauty salon yet, and the page says so. What Google, Meta and the regulators ask for was read on their own
pages on the day given under each part ("sources"); what could not be read there is not on the page.

A block of kind "drawn" brings its own template ("draw", in templates/partials/)."""

READ = "Read on 27 December 2026"

PAGES = {
    # Main search "beauty salon marketing": the agency and the plan in one place.
    "beauty": {
        "offer": "webplans", "parent": "local",
        "title": "Beauty Salon Marketing: a 12-Week Plan, or We Do It for You",
        "description": "Beauty salon marketing that starts with the empty hours: a 12-week plan, three ready ads, a calculator for your own numbers, and an agency if you want one.",
        "eyebrow": "Nails, lashes, brows, skin",
        "h1": ("Beauty salon marketing ", "for the hours that stay empty."),
        "lede": "A plumber needs a new customer every day. A beauty client comes back every few weeks, if somebody asks. So beauty "
                "salon marketing has two jobs: the second visit, and the empty Tuesday morning. Below is a twelve-week plan for both. "
                "Use it yourself, or hand it to us.",
        "hero_link": ("#weeks", "Or do it yourself"),
        "points": ["Twelve weeks, one thing a week, written out", "Or the site, Google and the ads, done by us", "No customers in 90 days? Your money back."],
        # The appointment book beside the promise. A day: (what, hours, turn). "turn" is the order in which gaps open when
        # the visitor adds empty appointments; 0 is always booked, and a block without a name is a break or closed.
        "week": {
            "title": "What are your empty hours worth?",
            "lead": "Example numbers. Press until they are yours.",
            "picture": "An example week in the appointment book, Tuesday to Saturday. The gaps are in the mornings early in the week. Thursday evening, Friday and Saturday are nearly full.",
            "booked": "booked",
            "gap": "empty, and what it would have brought in",
            "hours": ["9 am", "10", "11", "12", "1 pm", "2", "3", "4", "5", "6"],
            "days": [
                ("Tue", [("Gel", 1, 2), ("Infill", 1, 1), ("Brows", 1, 4), ("Wax", 1, 14), ("", 1, 0), ("Gel", 1, 6), ("Facial", 1, 10), ("Infill", 1, 20), ("Full set", 2, 0)]),
                ("Wed", [("Infill", 1, 3), ("Gel", 1, 5), ("Wax", 1, 9), ("Brows", 1, 16), ("", 1, 0), ("Facial", 1, 7), ("Gel", 1, 12), ("Full set", 2, 0), ("Gel", 1, 0)]),
                ("Thu", [("Gel", 1, 8), ("Facial", 1, 13), ("Infill", 1, 18), ("Gel", 1, 0), ("", 1, 0), ("Wax", 1, 15), ("Infill", 1, 0), ("Gel", 1, 0), ("Full set", 2, 0)]),
                ("Fri", [("Brows", 1, 11), ("Gel", 1, 17), ("Full set", 2, 0), ("", 1, 0), ("Infill", 1, 0), ("Gel", 1, 0), ("Facial", 1, 0), ("Gel", 1, 0), ("Infill", 1, 0)]),
                ("Sat", [("Full set", 2, 0), ("Gel", 1, 0), ("Infill", 1, 0), ("", 1, 0), ("Gel", 1, 0), ("Brows", 1, 19), ("", 3, 0)]),
            ],
            "pick": "Treatment",
            "treatments": [("gel", "Gel nails"), ("lash", "Lash infill"), ("brows", "Brows"), ("facial", "Facial"), ("wax", "Waxing")],
            "steps": [
                ("price", "Price of a visit", "Lower the price", "Raise the price"),
                ("weeks", "Weeks between visits", "Fewer weeks between visits", "More weeks between visits"),
                ("empty", "Empty appointments a week", "Fewer empty appointments", "More empty appointments"),
            ],
            "answers": [
                ("month", "a month is what {empty} empty appointments a week are worth at {price}."),
                ("regulars", "regulars, each back every {weeks} weeks, would fill them."),
                ("year", "a year is what one of those regulars is worth to you."),
            ],
            "pays": "Our smallest plan, before ad spend, costs as much as {visits} of these visits. You have about {open} empty a month.",
            "pays_not": "Our smallest plan costs as much as {visits} of these visits, and you have only about {open} empty a month. Take the twelve weeks below and keep the money.",
            "spoken": "{empty} empty appointments a week are worth {month} a month. {regulars} regulars would fill them. One regular is worth {year} a year.",
            "still": "One example, for gel nails. The table under this card has four more.",
            "example": "{name}, {price} every {weeks} weeks",
        },
        "jump_title": "On this page",
        "jump": [("numbers", "The sums"), ("weeks", "The twelve weeks"), ("treatments", "Nails, lashes, brows, skin"), ("screen", "The website"),
                 ("ads", "Three ads"), ("refused", "What Meta refuses"), ("year", "The year"), ("part", "What we do"), ("plans", "Prices")],
        "blocks": [
            {"kind": "example", "id": "numbers", "title": ("A beauty salon marketing strategy ", "starts with the second visit."),
             "lead": "Fill eight empty appointments a week with strangers and you need 416 new people a year. Fill them with regulars who come "
                     "every three weeks and you need 24. Look through your book first: some of those 24 may have been with you once and left without a next date.",
             "cols": ["Example", "8 empty a week, per month", "Regulars who fill them", "One regular, per year"],
             "rows": "regulars_table", "tight": True,
             "note": "The same sums as in the card above, with example prices. A year means a regular who never misses a visit, so read it as the most one person can bring, not as a forecast. In pounds the sums are the same."},
            {"kind": "drawn", "draw": "partials/_twelve.html", "id": "weeks", "title": ("A beauty salon marketing plan ", "for the next twelve weeks."),
             "lead": "Most lists of beauty salon marketing ideas begin with strangers: flyers, a giveaway, a new logo. This one begins with your "
                     "appointment book, goes on to the people who look you up, and spends money on an ad last. One thing a week.",
             "week": "Week", "takes": "Takes", "worked": "It worked if", "done": "Done", "print": "Print the twelve weeks",
             "phases": [
                 ("Weeks 1 to 3", "The clients you already have", [
                     (1, "Count the gaps", "Open the book for the last four weeks and write down every appointment that stayed empty: the day, the hour, and what it would have brought in. The same three or four hours will come up again and again. The rest of this plan is for them.",
                      "One hour", "you can name your three emptiest hours without looking."),
                     (2, "Ask for the next date before the coat", "If you keep one of all the beauty salon marketing tips you have read, keep this one. While the client is still looking at the result, say: “You are due again in three weeks. Tuesday at ten, or Wednesday at two?” Two times to choose from, both in hours that usually stay empty.",
                      "Half a minute a client", "every second client leaves with a date."),
                     (3, "Write to whoever is due", "Every Monday, look up who was with you three to five weeks ago and has no date. Write to each of them by name and offer two times. Only to clients who said yes to messages, and keep that yes in writing: in the United States, commercial texts that a system sends out need written consent.",
                      "Half an hour every Monday", "one gap on your list closes each week."),
                 ]),
                 ("Weeks 4 to 8", "The people who look you up", [
                     (4, "Tell Google what you are", "Open your Business Profile and look at the primary category. “Beauty salon” fits if you do a bit of everything. If most of your book is one thing, say that thing: Nail salon, Eyelash salon, Eyebrow bar, Waxing hair removal service, Facial spa or Skin care clinic. Add one or two more, not one for every service.",
                      "Twenty minutes. Google may ask you to verify the business again", "Maps shows the new word under your name."),
                     (5, "One price list, with the minutes", "Every treatment with its price and its minutes. Infill and full set on two lines, with the week in which one becomes the other. Then the same list, in the same words, on Google, on your site and on Instagram: Maps and AI answers can only repeat what they find. On Google the price has a field of its own; a service with the price in its name is rejected.",
                      "One evening", "a week goes by in which nobody writes “how much?”"),
                     (6, "Photos by the window", "Your own work, in daylight, on a plain towel, without a filter, so that the colour in the picture is the colour on the hand. Ask the client first. Then put the same pictures on Google and on your site, not only on Instagram.",
                      "Two minutes after an appointment", "the newest photo on your Google profile is from this week."),
                     (7, "One booking link, in four places", "On your Google profile, on your site, in your Instagram bio, and saved as the answer you send when somebody asks for a time. Then hand your phone to a friend, ask for a brow tint on Tuesday, and watch without helping.",
                      "One evening", "the friend has an appointment and asked you nothing."),
                     (8, "A card that goes home", "A small card with a code that opens your review page, in the bag with the aftercare. Give it to everyone, not only to the ones who smiled. Google forbids any reward for a review, and it forbids pressing people to write one while they are still in the salon.",
                      "An hour to make, then nothing", "a new review arrives in most weeks."),
                 ]),
                 ("Weeks 9 to 12", "One treatment, one page, one ad", [
                     (9, "Choose one treatment", "One that brings people back, that you like doing, and that fits into your emptiest hours. A brow tint fits a gap of thirty minutes, a full set does not. A nail salon marketing plan can well begin with taking off another salon's gel: whoever asks for that is between two salons.",
                      "One coffee", "it fits on one line: lash infill, Tuesday and Wednesday morning."),
                     (10, "Give it a page of its own", "What it is, how long it takes, what it costs, how long it lasts, what to do the day before, and who does it. Three photos, one button. Nothing about the history of the salon.",
                      "Two evenings, or our job", "price and button are on the first screen of a phone."),
                     (11, "One ad that leads to that page", "A Google search ad for this one treatment, in the few miles around you, running from Sunday to Tuesday, while the week still has gaps. Set a daily limit you can afford to lose. The ads further down are there to be copied.",
                      "One evening, and the daily limit", "you know what one new client cost you."),
                     (12, "Count again", "The same book, the last four weeks, the same list as in week one. Keep what closed a gap, drop the rest, and start again with the next treatment.",
                      "One hour", "the list is shorter. If it is not, look at the prices and the opening hours before you pay for more ads."),
                 ]),
             ],
             "read": READ, "sources": [
                 ("Google: categories", "https://support.google.com/business/answer/7249669"),
                 ("Google: services and prices", "https://support.google.com/business/answer/9455399"),
                 ("Google: booking links", "https://support.google.com/business/answer/6218037"),
                 ("Google: what is not allowed with reviews", "https://support.google.com/contributionpolicy/answer/7400114"),
                 ("FCC: consent for texts", "https://www.fcc.gov/consumers/guides/stop-unwanted-robocalls-and-texts"),
             ]},
            {"kind": "list", "id": "treatments", "title": ("Nails, lashes, brows and skin ", "do not fill the same way."),
             "items": [
                 ("Nail salon marketing", "A set is chosen by eye, so nail salon marketing is mostly photography: one hand, one colour, its name and its price underneath. The nail salon marketing ideas that last are small ones, such as a colour change in thirty minutes for the gap after lunch."),
                 ("Lash business marketing", "The argument nobody wants is about infill or full set. Put the border on the price list: up to which week, and with how many lashes left. Patch tests are short, so give them to Tuesday morning, and offer the full set for a day that suits you both."),
                 ("Brows and waxing", "Short visits seldom fill a day, but they fill the half hours between long ones. Offer them to people who are already in the chair: a brow tint during the pedicure. And name the next date yourself. Few clients know when five weeks are over; your book does."),
                 ("Esthetician marketing", "Skin care is bought from a person, with a plan. The esthetician marketing ideas worth an evening are the questions you answer every day: what happens at a first facial, when to come before a wedding, how many visits it takes. One question, one page, your name under it."),
             ],
             "to": "salons", "to_label": "Hair salon marketing, chair by chair"},
            {"kind": "drawn", "draw": "partials/_phone.html", "id": "screen", "title": ("Beauty salon website design: ", "what the first screen has to say."),
             "lead": "Look at five beauty salon website designs on your phone and time how long it takes to find the price of an infill. Your clients do the same, with less patience. This is the screen they hope for, drawn for an invented salon.",
             "phone": {
                 "picture": "A phone with the first screen of an invented salon's website: five treatments with minutes and prices, the patch test, who does the work, the terms for late changes and a booking button.",
                 "name": "Your Salon", "line": "Lashes, nails, brows",
                 # (kind, words, second, third, number of the note)
                 "lines": [
                     ("cap", "Prices", "", "", "1"),
                     ("row", "Lash full set", "120 min", "$140", ""),
                     ("row", "Infill, up to 3 weeks", "60 min", "$65", "2"),
                     ("row", "Removing other work", "30 min", "$20", "3"),
                     ("row", "Gel nails", "60 min", "$55", ""),
                     ("row", "Brow shape and tint", "30 min", "$30", ""),
                     ("box", "New here? Patch test 48 hours before lashes or tint.", "", "", "4"),
                     ("who", "With [your name]", "Licence 000000", "", "5"),
                     ("small", "Move a visit up to 24 hours before. After that it costs half.", "", "", "6"),
                     ("press", "Book a time", "", "", "7"),
                 ],
             },
             "notes": [
                 ("Prices with their minutes", "The minutes decide whether it fits into a lunch break, the price whether it fits this month."),
                 ("Infill and full set on two lines", "Infill, or fill if that is your word, with the week in which it becomes a full set. Then nobody finds out at the desk."),
                 ("Somebody else's work", "Whether you take it off, how long it takes and what it costs. Whoever looks for this line is changing salons."),
                 ("The patch test, in hours", "For lash glue and for tint. The 48 is an example: write what the maker of your product states. California's licensing board tells clients to ask for the test and to wait 24 hours."),
                 ("Who does it", "A first name, a face and, where your state issues one, the licence number. California's board tells clients to look for the licence at the workstation. They can see it here first."),
                 ("What a late change costs", "One sentence, before the booking and not after it."),
                 ("One button", "It stays where the thumb is and opens the booking system you already use."),
             ],
             "after": "Nail salon website design differs in one point: the photos come before the prices. For the rest, the best beauty salon website is one that a client leaves after a minute, with an appointment.",
             "read": READ, "sources": [("California Board of Barbering and Cosmetology: eyelash extension safety tips", "https://barbercosmo.ca.gov/forms_pubs/eyelash_safetytips.pdf")]},
            {"kind": "drawn", "draw": "partials/_ads.html", "id": "ads", "title": ("Beauty salon advertising examples ", "for three kinds of empty hour."),
             "lead": "Good beauty salon advertising sells an hour, not a salon. The salon in these three is invented. The words are yours to take: change the treatment, the time and the price.",
             "copy": "Copy the words", "copied": "Copied",
             "for": "For which hour", "why": "Why it works",
             "search": {
                 "tag": "Google search ad", "mark": "Sponsored", "name": "Your Salon", "url": "your-salon.example/lash-infill",
                 "heads": ["Lash Infill This Week", "Tue and Wed Mornings", "$65, 60 Minutes"],
                 "lines": ["Up to three weeks after your last set. See the open times and pick one.", "Set from another salon? Ask us first. New clients need a patch test."],
                 "hour": "The gaps you can already see on Sunday evening.",
                 "why": "It names the days, the minutes and the price. Whoever cannot come on a Tuesday morning does not click, and a search ad is paid by the click.",
             },
             "story": {
                 "tag": "Instagram story", "name": "yoursalon", "when": "2 h",
                 "big": "Tomorrow, 10 am", "small": "One gel set, 60 min, $55.", "press": "Take the 10 am",
                 "hour": "The gap that opened today, because somebody cancelled.",
                 "why": "One time, one treatment, one button. It reaches people who follow you already and takes two minutes to make.",
             },
             "text": {
                 "tag": "Text to a client who is due", "name": "Your Salon",
                 "words": "Hi [name], your lashes will be three weeks old on Thursday. I have Tuesday at 10 am or Wednesday at 11 am for your infill. Which one suits you? [your name], Your Salon",
                 "hour": "The gaps of next week.",
                 "why": "It is about the client's lashes, not about your salon. And it asks which time, not whether.",
             },
             "after": "More beauty salon advertising ideas are on your own list from week one. Take the hour that stays empty most often and write an ad for that hour only.",
             "read": READ, "sources": [("Google Ads: 30 characters for a headline, 90 for a description", "https://support.google.com/google-ads/answer/7684791")]},
            {"kind": "compare", "id": "refused", "title": ("What Meta refuses ", "in an ad for a beauty salon."),
             "lead": "Many guides say that before and after pictures are banned on Facebook and Instagram. They are out of date: on 22 July 2026 Meta struck out its ban on side-by-side pictures of wrinkle treatments. What it still refuses is mostly wording.",
             "cols": ["", "Refused", "Fits the rules"],
             "rows": [
                 ("How somebody looks", "“Tired of your thin, patchy brows?” Wording that is negative about a person's appearance is out, also as a question.", "“Brows shaped and tinted. 30 minutes, $30.”"),
                 ("Talking to the reader's body", "“Ready to upgrade your skin to look younger?” is Meta's own example.", "“Our new lotion and creams fight wrinkles like never before” is Meta's too. It talks about the product."),
                 ("A promise with a date", "“Clear skin in 14 days.”", "“A facial for skin that breaks out. 60 minutes, with a plan to take home.”"),
                 ("Before and after pictures", "Shown to people under 18.", "The same pictures, with the ad set to 18 and over."),
                 ("Peels, needling, laser, permanent makeup", "Shown to people under 18.", "The same ad, set to 18 and over."),
             ],
             "note": "Products that lighten the skin for good are refused whatever the wording.",
             "read": READ, "sources": [
                 ("Meta: health and wellness, with its change log", "https://transparency.meta.com/policies/ad-standards/restricted-goods-services/health-wellness/"),
                 ("Meta: personal attributes", "https://transparency.meta.com/policies/ad-standards/objectionable-content/privacy-violations-personal-attributes/"),
             ]},
            {"kind": "drawn", "draw": "partials/_year.html", "id": "year", "title": ("The beauty year, ", "told weeks ahead."),
             "lead": "An ad in the week of the prom is late. By then the book is full, or the client sits in somebody else's chair.",
             "say": "Say it now", "full": "It fills",
             "months": ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"],
             # (what, how, months to say it in, months in which it fills)
             "rows": [
                 ("Courses of facials and waxing", "Offer them to regulars in December, with the first date already in January.", [12], [1, 2, 3]),
                 ("Valentine's Day and Mother's Day", "Vouchers first. Mother's Day is usually in March in the UK and always in May in the US: three weeks before yours is a good day to begin.", [1, 4], [2, 3, 5]),
                 ("Proms and graduations", "American proms start in April, British ones in June. Book the patch test together with the set.", [3], [4, 5, 6, 7]),
                 ("Weddings", "A trial comes first, so say it in winter, while the date is new.", [1, 2, 3], [5, 6, 7, 8, 9]),
                 ("Holidays", "Waxing, pedicures, lashes before the flight. Say which week before departure is the last good one.", [5], [6, 7, 8]),
                 ("Back to the routine", "Regulars lose their rhythm over the summer. Write to everybody without a date in the last week of August.", [8], [9, 10]),
                 ("Party season and gift vouchers", "Open the December book to regulars in October, before anybody else sees it.", [10, 11], [12]),
             ],
             "after": "This is the year in Britain and America. Yours may turn on a university term, a festival or the tourists. Last year's book knows."},
            {"kind": "compare", "id": "part", "title": ("If you would rather do nails ", "than marketing."),
             "lead": "Then the part at the chair stays with you, and the part at the desk is ours. We have not worked for a beauty salon yet: the sites you can open below are clinics and a patient platform, with booking. What we would do for a salon is written on this page.",
             "cols": ["", "Stays with you", "We do"],
             "rows": [
                 ("Pictures", "Two minutes by the window after a set", "Choose them, crop them, put them on the site, on Google and into the ads"),
                 ("The next date", "One sentence before the coat goes on", "One list of everybody who wrote or called, so that nobody is forgotten"),
                 ("Prices and terms", "What it costs, how long it takes, what a missed visit costs", "The pages: your salon on one screen, and a page for each treatment worth an ad"),
                 ("Google", "Telling us when the opening hours change", "Category, services, photos, the review card, and the same facts for Maps and for AI answers"),
                 ("Ads", "Which hours stay empty this month", "An ad for those hours. The money for the clicks goes from you straight to Google or Meta"),
                 ("Counting", "The gaps, once a month", "A report every month: who wrote, called or booked, and what each of them cost"),
             ]},
            {"kind": "webplans"},
            {"kind": "work"},
        ],
        "faqs": [
            ("How to get more salon clients when there is no money for ads?", "With the first three weeks of the plan. Asking for the next date and writing to whoever is due cost time and no money, and they reach people who already trust your hands."),
            ("Which beauty salon marketing tools do I need?", "Three, and you may have two of them: a booking system that shows who is due, a Google Business Profile, and a page of your own with prices. Leave the rest until week twelve."),
            ("Should I lower my prices on quiet days?", "Of all nail salon marketing strategies, and lash and brow ones too, a lower price is the quickest to start and the hardest to stop, because regulars move to the cheap day. Offer a smaller treatment for the quiet hour, at its full price."),
            ("Is a beauty marketing agency worth it for one chair?", "Do the sum at the top of this page first. Our smallest plan is {w_spark} a month before ad spend. If that is more visits than you have empty, run the twelve weeks yourself and come back when there are two of you."),
            ("Is Instagram enough, or do I need a beauty salon website?", "Instagram shows your work to people who have found you. The site answers whoever types “lash infill near me” tonight: price, minutes, patch test, open times. If you collect beauty salon website ideas, start with the phone drawn above and leave out what it leaves out."),
            ("What do your plans cost, and what is in them?", "They start at {w_spark} a month: the site, your Google profile, ads, the list of everybody who asks, and a monthly report. What you spend on ads comes on top and is paid to Google or Meta, not to us."),
        ],
        "related": ["salons", "g_maps", "local"],
    },
}
