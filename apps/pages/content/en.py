"""English pages. Each page is written on its own: its own argument, its own sections, its own questions.
The website pages are in en_web.py and the guides in en_guides.py; this file holds the rest and joins them.

Placeholders filled when the content loads (content/__init__.py): {p_starter} {p_rising} {p_pro} (package
prices), {r_starter} {r_rising} {r_pro} (typical follower ranges), {w_spark} {w_momentum} {w_dominance}
(website plan prices).

House rules, checked by apps/pages/validate.py: numbers are typical ranges; likes, comments and views are
only sold inside packages; nobody chooses which posts get attention or which country followers come from; we
never ask for the password of an Instagram or TikTok account (an account here has its own, so say which one is
meant); the delivery network is "our own network"; no reply-time promise; no customer counts or invented reviews.

A block may carry "id" (an anchor other pages link to) and "to" + "to_label" (a button to another page)."""
from . import en_beauty, en_guides, en_web

CHROME = {
    "nav": {"home": "Home", "promotion": "Instagram", "tiktok": "TikTok", "marketing": "Instagram marketing",
            "influencer": "For creators",
            "websites": "Websites", "local": "Local businesses", "plumbers": "Plumbers", "electricians": "Electricians",
            "salons": "Hair salons and barbers", "beauty": "Beauty salons", "guides": "Guides", "g_followers": "Growing on Instagram",
            "g_influencer": "Become an influencer", "g_maps": "Get on Google Maps", "g_cost": "What a website costs",
            "g_salon": "Opening a beauty salon", "contact": "Contact", "about": "About", "terms": "Terms", "privacy": "Privacy"},
    "skip": "Skip to content",
    "menu": "Menu",
    "close": "Close",
    "theme_to_light": "Switch to light mode",
    "theme_to_dark": "Switch to dark mode",
    "account": "My account",
    "start": "Start",
    "start_from": "Start from {p_starter}",
    "tagline": "Customers for local businesses from Google Maps, websites and AI answers, and real people for Instagram and TikTok.",
    "buybar": "Packages from {p_starter} a month",
    "footer_social": "Instagram & TikTok",
    "footer_websites": "Websites",
    "footer_company": "Company",
    "footer_contact": "Talk to us",
    "footer_legal": "Sterr Marketing is run by Sterr Technologies OÜ, registry code 17591465, Tornimäe tn 5, 10145 Tallinn, Estonia. Payments are taken by Stripe.",
    "google_reviews": "Read our Google reviews",
    "google_profile": "Our Google Business Profile",
    "instagram_founder": "Ekin Sipahi on Instagram",
    "whatsapp": "WhatsApp",
    "write_to_us": "Write to us",
    "faq_title": "Questions people ask first",
    "related_title": "Keep reading",
    "breadcrumb_home": "Home",
    "consent_text": "We'd like to count visits with Google Analytics to see which pages help. Nothing is counted unless you agree.",
    "consent_yes": "Agree",
    "consent_no": "No thanks",
    "not_found_title": "This page isn't here.",
    "not_found_text": "The address may have changed. These are the pages people look for most:",
    "lang_switch": "Türkçe",
    "plans_title": ("One month, ", "three sizes."),
    "plans_lead": "Every package is the same service at a different strength: followers, likes, comments and views together, from the same real people.",
    "audience_section": ("Before you pay: ", "who will actually see you."),
    "audience_section_lead": "Most services hide this. We publish it, because a follower from the wrong audience is worth less to you than no follower at all.",
    "audience_points": ["Taken from the last 30 days of our network.", "Nobody picks a country: this is who arrives.", "If your audience speaks a language that is small here, write to us first."],
    "closing_title": ("Ready when you are. ", "Three steps to start."),
    "closing_text": "Pick a package, open your account with Google or your email, and pay on Stripe, where you also type your Instagram or TikTok username. Cancel in your account, any day.",
    "closing_web_title": ("See the plans, ", "or ask us first."),
    "closing_web_text": "Open your account and start a plan today, or write to us on WhatsApp and tell us about the business. Either way a person reads it.",
    "closing_web_cta": "See the plans, from {w_spark} a month",
    "web_plans_title": ("Three plans. ", "Each starts with your website."),
    "web_plans_lead": "Monthly. Ad spend is separate and goes straight to Google or Meta.",
    "web_start": "Start {name}",
    "web_ask": "Ask about {name}",
    "web_start_note": "First your account, then secure payment on Stripe. Billed monthly, cancel any time.",
    "web_ask_note": "Prices are monthly, plus KDV. Write to us and we'll start with an invoice.",
    "web_canceled": "You left before paying, and nothing was charged.",
    "web_hero_points_title": "What every plan includes",
    "work_title": ("Work you can open ", "before you decide."),
    "work_lead": "These are sites we built and run. Click through them, then read what our clients wrote about us on Google.",
    "founder_eyebrow": "Who is behind this",
    "founder_title": ("Run by a person ", "you can write to."),
    "founder_text": "Sterr Marketing was founded in 2026 by Ekin Sipahi, a dentist. Our team built and runs the clinic sites "
                    "and the patient platform shown on this site, and the Instagram and TikTok growth is run by Ekin personally. If "
                    "something is unclear, write to Ekin on Instagram before you pay anything.",
    "founder_role": "Founder",
    "verify_title": "Check us before you trust us",
    "verify_items": [
        ("Company", "Sterr Technologies OÜ, Tallinn, Estonia (EU). Registry code 17591465."),
        ("Founded", "2026"),
        ("Payments", "Taken by Stripe. We never see your card."),
        ("Your account", "We only need the username. Nobody here will ever ask for your Instagram or TikTok password."),
    ],
    # The way from one platform's package page to the other's (at the end of its buy box).
    "other_platform": {"instagram": "Your account is on TikTok? See the packages there",
                       "tiktok": "Your account is on Instagram? See the packages there"},
    # schema.org serviceType of a package page: one platform, or both (the home page, creators).
    "service_type": {"instagram": "Promotion of Instagram profiles", "tiktok": "Promotion of TikTok profiles", "both": "Promotion of Instagram and TikTok profiles"},
    # Cloudflare's bot check, in its box at the foot of the page (apps/core/turnstile.py).
    "ts_title": "A quick check",
    "ts_wait": "Checking that you're a person. Your press goes through in a moment.",
    "ts_ask": "Tick the box to show you're a person. Your press goes through right after.",
    "ts_error": "The security check couldn't load. Reload the page, or write to us on WhatsApp.",
    # --- guides -------------------------------------------------------------------------------------
    "guide_by": "By",
    "guide_role": "Founder, Sterr Marketing",
    "guide_published": "Published",
    "guide_updated": "Updated",
    "guide_points": "The short version",
    "guide_contents": "In this guide",
    "guide_all": "All guides",
    "guide_read": "Read the guide",
}

PAGES = {
    # ------------------------------------------------------------------------------------------------
    "home": {
        # Local businesses first.
        "title": "Local Business Marketing That Gets Calls | Sterr Marketing",
        "description": "Marketing for local businesses: a website built for calls, a Google Business Profile that gets found, real reviews and AI answers. From {w_spark} a month.",
        "eyebrow": "Marketing for local businesses",
        "h1": ("Local business marketing ", "you can count in calls."),
        "lede": "Someone nearby needs what you do. They look at a map, a profile, a website and, more and more often, an AI answer, "
                "and they call one name. We build and run all four for you so that the name can be yours, and every call and "
                "message they send lands in one list you can check.",
        "points": ["Your website, built start to finish and kept up", "Your Google Business Profile set up properly",
                   "Reviews from real customers, asked for the right way", "No customers in 90 days? Your money back."],
        "steps_title": ("From your first message ", "to your first new customer."),
        "steps": [
            ("You tell us about the business", "What you do, where you work and which jobs you want more of. On WhatsApp, by email or with the short note on our contact page."),
            ("We build the site and fix the profile", "Your website on your own domain, and a Google Business Profile with the right category, services, photos and hours."),
            ("People nearby start to find you", "Ads bring the people searching today, while the profile, the reviews and the site keep building for the months ahead."),
            ("You see what came in", "Every call, message and enquiry in one list, and a report each month: what it cost, what worked and what we change next."),
        ],
        "doors_title": ("Start with what you need. ", "We do the rest."),
        "doors": [
            {"key": "local", "label": "For a local business", "title": "A website built for calls",
             "text": "The site, the Google Business Profile, the reviews and the AI answers around it, set up and run for you every month.",
             "price": "from {w_spark} a month", "cta": "See the plans"},
            {"key": "websites", "label": "For any small business", "title": "A pay monthly website",
             "text": "We design and write it, bring visitors to it with ads and content, and put every enquiry where you can count it.",
             "price": "from {w_spark} a month", "cta": "See what the price pays for"},
            {"key": "g_maps", "label": "Do it yourself", "title": "Get on Google Maps",
             "text": "How to set up and look after a Google Business Profile, step by step, the way we would explain it to a friend.",
             "price": "A guide by Ekin Sipahi", "cta": "Read the guide"},
            {"key": "promotion", "label": "For your Instagram", "title": "Increase followers on Instagram",
             "text": "One monthly price to show your account to the visitors of our own network and ask them to follow, like and comment.",
             "price": "from {p_starter} a month", "cta": "See how it works"},
            {"key": "tiktok", "label": "For your TikTok", "title": "A TikTok growth service",
             "text": "For a month, visitors of our network meet your profile and your newest video. Each one decides whether to stay.",
             "price": "from {p_starter} a month", "cta": "See what a month brings"},
            {"key": "guides", "label": "Before you spend anything", "title": "Plain guides",
             "text": "Four long answers by somebody who does this work: the map, the price of a site, an account that grows and a first deal with a brand.",
             "price": "Written by the founder", "cta": "Read the guides"},
        ],
        "honest_title": ("What we won't promise you, ", "because nobody can deliver it."),
        "honest": [
            ("“First place on Google Maps”", "Nobody can buy or order a position on the map. Google says it ranks local results on relevance, distance and prominence; we work on the parts you can change."),
            ("“Hundreds of five-star reviews”", "We never write reviews, buy them or offer anything in exchange for one. We make it easy for your real customers to leave one, and we help you answer them."),
            ("“Leads by Monday”", "Ads can bring calls quickly. A profile and a site that keep bringing them take months of steady work. Each month we tell you which is which."),
        ],
        "faqs": [
            ("What does Sterr Marketing do for a local business?", "We build your website and run what brings customers to it: your Google Business Profile, your reviews, ads on Google or Meta, and the way AI assistants describe you. Every call and message lands in one list, and you get a report every month."),
            ("How much does it cost?", "Plans start at {w_spark} a month and cover the website, the profile work, the CRM set-up and the monthly work. Ad spend is separate and goes straight to Google or Meta."),
            ("What if it brings no customers?", "If the system doesn't bring your business customers in the first 90 days, we refund what you paid."),
            ("How do I start?", "Pick a plan on the local business page, open your account with Google or your email, and pay on Stripe. Or write to us first on WhatsApp. There is no brief to fill in before you start; we arrange the rest with you afterwards."),
            ("Do you also work on Instagram and TikTok?", "Yes. For a fixed monthly price we show your account to the real people who visit our own network and ask them to follow you. Each one decides. We never ask for your Instagram or TikTok password."),
        ],
    },
    # ------------------------------------------------------------------------------------------------
    # The one Instagram page: what a package is, and each thing inside it (followers, likes, comments, engagement)
    # as a section with its own anchor. There is no page per metric. It is written for somebody who wants to
    # increase followers on Instagram and is ready to pay for it; the guide g_followers is for those who are not.
    "promotion": {
        "offer": "packages",
        "title": "Increase Followers on Instagram with a Monthly Package",
        "description": "Increase followers on Instagram with people who chose to follow you: one monthly package, likes and comments included, without your Instagram password.",
        "eyebrow": "Monthly promotion for Instagram profiles",
        "h1": ("Increase followers on Instagram ", "with people who chose to follow."),
        "lede": "To increase followers on Instagram you need two things: people who see the profile, and a profile worth staying for. The "
                "second is your work. The first is what we sell. For a month we show your account to the people who use our own "
                "network and ask them to follow, to like your latest post and to leave a comment. Each one decides.",
        "points": ["Real people only: no bots, no software", "Likes and comments from the people who follow", "One price a month; cancel any day"],
        "blocks": [
            {"kind": "compare", "id": "followers", "title": ("Real followers on Instagram, ", "next to the kind sold in bulk."),
             "lead": "Ten thousand followers in ten minutes are on sale everywhere. This is what you are left with, beside followers who decided for themselves.",
             "cols": ["", "Instant follower packs", "Followers from our packages"],
             "rows": [
                 ("Who they are", "Software accounts and empty profiles", "People who looked at your profile first"),
                 ("When they arrive", "Minutes after payment", "Day by day across the month"),
                 ("What they do afterwards", "Nothing", "Some like, some comment, some watch"),
                 ("What you are asked for", "Often your password", "Your username"),
             ]},
            {"kind": "prose", "id": "package", "title": ("Followers, likes and comments ", "in one package."),
             "paras": [
                 "Somebody who follows you because a post caught their eye is the same person who likes two more and, now and then, writes something. That is one decision by one human, so we don't sell the pieces. Likes, comments and views are inside every package and never sold on their own.",
                 "The numbers on the cards are ranges from typical months, because no two months are the same.",
             ]},
            {"kind": "plans"},
            {"kind": "list", "id": "where", "title": ("Before you order followers on Instagram: ", "four questions for any seller."),
             "lead": "Shops that sell followers look alike. The answers don't, so put these to us as well.",
             "items": [
                 ("Where do the followers come from?", "A vague answer usually means software. Ours is a place: our own sites and tools, where people see your profile before they decide."),
                 ("Do you sell likes on their own?", "If so, those likes come without a visit and without a follow, and anybody who compares the numbers can see it."),
                 ("Can I see the audience before I pay?", "A seller whose followers are people can tell you who they are. Ours stand on this page by language, for the last 30 days."),
                 ("What happens if fewer come?", "Software always hits the exact number. People have weak months. We record the difference and deliver it later at no extra charge, even if you have cancelled by then."),
             ]},
            {"kind": "example", "id": "likes", "title": ("Likes: ", "two or three for every new follower."),
             "lead": "Four thousand likes on an account with 600 followers don't add up, and people notice. Ours arrive with a visit and usually a follow.",
             "cols": ["Package", "Typical new followers", "Typical likes"],
             "rows": "likes_table",
             "note": "You can't pick the post: we ask for a like on your latest one. To show visitors your best, pin it."},
            {"kind": "prose", "id": "comments", "title": ("Comments ", "written by whoever leaves them."),
             "paras": [
                 "Bought comments are easy to recognise: “Nice pic 🔥”, ten times, under a post about tax law. We sell no comments from a list and write none for anyone. Roughly one new follower in ten has something to say: a question about the product in the photo, or a word in their own language.",
             ]},
            {"kind": "prose", "id": "views", "title": ("Views on Reels and stories: ", "not for sale here."),
             "paras": [
                 "Bought views are a counter going up on a video nobody watched. Ours are part of the visit: somebody opens a Reel, watches as long as it holds them and leaves. We give no number for that and no promise about Explore or the Reels tab. Nobody outside Instagram can.",
             ]},
            {"kind": "example", "id": "engagement", "title": ("If you want to buy Instagram engagement, ", "do this sum first."),
             "lead": "Engagement rate is likes plus comments on a post, divided by followers. The numbers are round ones to show the arithmetic, not a measurement.",
             "cols": ["", "Followers", "Likes + comments per post", "Engagement rate"],
             "rows": [
                 ("Before", "2,000", "100", "5.0%"),
                 ("After 5,000 bot followers", "7,000", "100", "1.4%"),
                 ("After 5,000 followers who behave like the first 2,000", "7,000", "350", "5.0%"),
             ],
             "note": "The middle row is a follower pack: a bigger number and a rate cut by more than two thirds. Buying Instagram engagement makes sense only when it comes attached to the people who follow, as in the last row."},
            {"kind": "compare", "id": "boost", "title": ("Boost a post, ", "or show the whole profile?"),
             "lead": "Instagram's Boost button and our packages buy different things.",
             "cols": ["", "Instagram's Boost", "Our monthly package"],
             "rows": [
                 ("What you pay for", "Ad space for one post, at auction", "A month of promotion at a fixed price"),
                 ("What you set up", "A post, an audience, a budget and a number of days", "Your username"),
                 ("Where people see you", "In feeds and Reels, marked “Sponsored”", "Inside our own network, as a profile worth a visit"),
                 ("What you can check", "Reach and clicks, in Instagram's own figures", "New followers and visits per day, and where the visits came from"),
             ]},
            {"kind": "prose", "title": ("Where your profile is shown, ", "and to whom."),
             "paras": [
                 "We run a network of our own sites and tools with 15,000 visitors a month and more, from over 180 countries (measured in November 2026). Everyone we promote shares it. Where a visitor can be shown a recommendation, we recommend a profile. The visitor looks at it and decides; no software acts for anybody.",
             ]},
            {"kind": "audience"},
            {"kind": "callout", "title": "Need more followers on Instagram without paying?",
             "text": "Start with our guide: the bio, the nine posts a visitor looks at first, Reels and being findable, in that order. It takes time and no money.",
             "to": "g_followers", "to_label": "Read: growing on Instagram, step by step"},
        ],
        "faqs": [
            ("What does it cost to gain followers on Instagram with you?", "{p_starter}, {p_rising} or {p_pro} a month, depending on the size. Nothing is added on top, and there is no ad budget to pay to anyone else."),
            ("Are they real and active people?", "They are visitors of our own network who saw your profile, were asked to follow and decided to. How active they are later depends on what you post, as with any audience."),
            ("Can I choose the post, or the country?", "No. We ask for a like and a comment on your latest post, and our visitors live where they live. If you are hoping for a certain city or country, say so: we start there, without promising it."),
            ("Is it safe for my account?", "We never sign in to it and nothing automated touches it. People visit a public profile and follow it. It has to stay public while the package runs; business, creator or personal makes no difference."),
            ("Can I pay with Apple Pay or Google Pay?", "Yes. Stripe takes the payment: card, Apple Pay or Google Pay. You open your account here first, with Google or your email, and type your Instagram username on the payment page."),
        ],
        "related": ["marketing", "g_followers", "influencer"],
    },
    # ------------------------------------------------------------------------------------------------
    # The one TikTok page, for somebody who types "tiktok growth service": what happens after the payment, what a
    # month brings, how it differs from TikTok's own Promote button, and who should keep the money. The product is
    # the one on the Instagram page, the text is not: NoTemplatedPages measures what the two have in common.
    # Likes, comments and views are sections with their own anchors; there is no page per metric.
    "tiktok": {
        "offer": "packages",
        "title": "TikTok Growth Service: What a Month Brings and Costs",
        "description": "A TikTok growth service run on real people: for a month we show your profile to our network and ask for a follow, a like and a comment. From {p_starter}.",
        "eyebrow": "TikTok growth service",
        "h1": ("TikTok growth service: ", "a month of introductions."),
        "lede": "An account grows when strangers open it and some of them stay. Our TikTok growth service brings the strangers: for a "
                "month we show your profile to visitors of our own network and ask for a follow, and for a like and a comment on your "
                "latest video. Each of them says yes or no.",
        "points": ["One monthly price, likes and comments included", "Your username is enough, never your TikTok password",
                   "Stop any day; the paid month runs to its end"],
        "blocks": [
            {"kind": "list", "title": ("The first days ", "after you pay."),
             "lead": "No call and no brief to fill in.",
             "items": [
                 ("You give us a username", "Nothing else about the account. It has to be public: a locked profile can't be shown to anyone."),
                 ("People come by", "A few at a time, spread over the month. Your dashboard counts new followers and profile visits, and the first numbers appear after a few days."),
                 ("You keep filming", "We ask every visitor for your newest video, so the one you post tonight is the one tomorrow's visitors are asked to watch."),
             ]},
            {"kind": "prose", "id": "package", "title": ("You pay for a month ", "of being introduced."),
             "paras": [
                 "You can pay for followers on TikTok in two ways. One buys accounts: a script follows you a thousand times before you have closed the tab, and none of those accounts ever opens a video. The other pays for an introduction and leaves the decision to the person who meets you.",
                 "We sell the second. That is why a package carries a range and not an exact number, and why likes and comments are never sold without the follows: they come from the same visitor.",
             ]},
            {"kind": "plans"},
            {"kind": "example", "id": "comments", "title": ("The comments ", "are part of the video."),
             "lead": "A TikTok video loops while people read what others wrote under it. A real question holds them for another round. Ten copies of “So true 😂” tell them that the crowd was paid for. Expect roughly one comment for every ten new followers.",
             "cols": ["Package", "New followers in a month", "Comments among them"],
             "rows": "comments_table",
             "note": "Typical months. You make it easier by ending a video on a question that takes four words to answer."},
            {"kind": "prose", "id": "likes", "title": ("Likes come with the follow: ", "two or three per person."),
             "paras": [
                 "A visitor who decides to stay usually likes the video that convinced them and one or two more, often the ones you pinned. A thousand new followers leave something like 2,000 to 3,000 likes behind.",
             ]},
            {"kind": "prose", "id": "views", "title": ("Views and the For You feed: ", "no number from us."),
             "paras": [
                 "Every visitor who opens a video is also a view. We neither count those nor sell them. What stands in the For You feed is decided by TikTok alone, and a seller who offers you a place there is offering something that isn't theirs.",
             ]},
            {"kind": "list", "id": "followers", "title": ("How to get followers on TikTok ", "who have a reason to stay."),
             "lead": "Bringing the visitor is our part. What the visitor finds is yours.",
             "items": [
                 ("Three pinned videos", "The ones a stranger understands without knowing you."),
                 ("Covers you can read", "On the profile your videos are small pictures, three to a row. Four large words say more than a blurred frame."),
                 ("One subject", "Somebody who came for a bread recipe and finds football clips underneath doesn't know what to follow."),
                 ("A video every few days", "People who arrive in the second week should find something the first week's visitors haven't seen."),
             ]},
            {"kind": "compare", "id": "promote", "title": ("Is TikTok Promote worth it ", "next to a growth service?"),
             "lead": "How does TikTok Promote work? You pick a video, a goal and a budget, and TikTok shows the video as an ad until the money is spent. We do a different job, and the two can run side by side.",
             "cols": ["", "TikTok Promote", "Our growth service"],
             "rows": [
                 ("What gets shown", "One video", "Your profile, latest video first"),
                 ("What you decide", "Video, goal, audience and budget, each time", "Nothing after the username"),
                 ("When it ends", "When the budget is used up", "When you cancel; until then it renews monthly"),
                 ("Worth it when", "One video already works and leads somewhere", "You post steadily and want more people to see the account"),
             ]},
            {"kind": "prose", "id": "where", "title": ("Where the people ", "come from."),
             "paras": [
                 "From our own sites and tools. More than 15,000 people from over 180 countries visit them in a month (measured in November 2026). That is the whole network, and no single profile gets all of it. Where we can recommend something, we recommend a profile, and yours is among them while the package runs.",
                 "A country can't be ordered. If you hope for viewers from a certain place, tell us: we try there first, and we promise nothing.",
             ]},
            {"kind": "audience"},
            {"kind": "list", "title": ("Who should ", "keep their money."),
             "items": [
                 ("Accounts without videos", "An empty profile turns visitors away at the same price as a full one. Put up ten videos first."),
                 ("Anyone with a deadline", "Followers arrive over a month, at their own pace. For a certain number by Friday we are the wrong address."),
                 ("Shops with customers in one town", "Our visitors live in many countries. A map entry and a website reach the people of the next street better."),
             ],
             "to": "local", "to_label": "For a local shop: a website and Google Maps"},
            {"kind": "callout", "title": "Not sure whether the account is ready?",
             "text": "Write to us before you pay and say which account it is. We look at it the way a visitor would and tell you what to fix first, even if the answer is to wait a month.",
             "to": "influencer", "to_label": "What brands look at on a small account"},
        ],
        "faqs": [
            ("How do I get followers on TikTok without paying?", "Post about one subject several times a week, and let the first two seconds show what the video is about. Answer the comments. Use Duet or Stitch with accounts your viewers already watch. We sell additional visitors for an account that already does this."),
            ("Can I go LIVE once I have 1,000 followers?", "TikTok decides that by follower count and age, and it has changed the rule over time and from country to country. Read the current one in the app before you plan a date."),
            ("Which TikTok growth plan should a new account start with?", "The smallest. Starter typically brings {r_starter} new followers in a month, and that is enough to see which of your videos they like."),
            ("Do the followers stay?", "They are people, so some will unfollow one day, as followers of any account do. What keeps them is the next video."),
            ("What happens if I stop after one month?", "The month you paid for runs to its end and nothing more is charged. If it ended below its range, the missing followers are still delivered, at no extra charge."),
            ("Can I pay with Apple Pay or Google Pay?", "Yes. Stripe takes the payment: card, Apple Pay or Google Pay. You open your account here first, with Google or your email, and type your TikTok username on the payment page."),
        ],
        "related": ["influencer", "g_influencer", "about"],
    },
    # ------------------------------------------------------------------------------------------------
    # For businesses: the packages as an Instagram marketing service, next to the other ways to pay for Instagram.
    "marketing": {
        "offer": "packages",
        "title": "Instagram Marketing Service for Small Businesses, Monthly",
        "description": "An Instagram marketing service for small businesses: people from our own network visit your profile and are asked to follow. From {p_starter} a month.",
        "eyebrow": "Instagram marketing service",
        "h1": ("An Instagram marketing service ", "you can check every morning."),
        "lede": "Most Instagram marketing is sold by the hour: a content calendar, a strategy call, a PDF at the end of the month. This "
                "Instagram marketing service is one piece of work at one price. Day after day we bring people from our own network to "
                "your business profile and ask for a follow, a like and a comment. The answer is theirs.",
        "points": ["One monthly price, no contract and no ad budget", "You keep the account: nobody asks for the password", "Followers and profile visits, counted day by day"],
        "blocks": [
            {"kind": "list", "title": ("What this service is, ", "and what it isn't."),
             "lead": "Better to know before you pay than to find out in month two.",
             "items": [
                 ("It is audience", "We show your profile in our own network, where people decide whether a business like yours belongs in their feed."),
                 ("It isn't account management", "We don't post, write captions or answer messages. Nobody here can sign in to your account, because nobody has the password."),
                 ("It isn't ad management", "Nothing runs through Ads Manager. If you advertise as well, the two don't touch each other."),
                 ("It is measured", "Your dashboard counts new followers and profile visits for each day, and names the countries the visits came from."),
             ]},
            {"kind": "list", "title": ("Instagram marketing for small businesses: ", "what a visitor should see first."),
             "lead": "Instagram marketing for restaurants and Instagram marketing for real estate start from different pictures. Whoever sends the visitors, the top row of your profile has to do its job.",
             "items": [
                 ("Restaurants and cafés", "The dishes, then the room, with the opening hours in the bio. After two posts a visitor should know what they would order."),
                 ("Salons and barbers", "Finished work on real customers, recent, and a booking link. Whoever likes the cut wants to know where to get it."),
                 ("Estate agents", "The homes, and the person who shows them. A face people know from ten short videos is easier to call than a logo."),
                 ("Dentists and clinics", "The team, the rooms, and plain answers to the questions patients are shy about. Our founder is a dentist, so this is the one to ask us about."),
             ]},
            {"kind": "compare", "title": ("Three ways a business pays for Instagram, ", "side by side."),
             "lead": "They solve different problems. Many businesses use more than one.",
             "cols": ["", "An agency retainer", "Instagram ads", "Our monthly package"],
             "rows": [
                 ("What you pay for", "Hours: content, posting, reporting", "Ad space, at an auction price", "Real people arriving at your profile"),
                 ("What it costs", "A monthly fee, often with a minimum term", "A budget you set, plus the work of running it", "From {p_starter} to {p_pro} a month"),
                 ("What you hand over", "Usually access to the account", "An ad account and a payment method", "Your username"),
                 ("What you still do yourself", "Approve the content", "Make the ads, watch the numbers", "Post, as you already do"),
                 ("How you leave", "As the contract says", "Switch the campaign off", "One button in your dashboard"),
             ]},
            {"kind": "plans"},
            {"kind": "list", "title": ("How a month runs, ", "from your side."),
             "items": [
                 ("Day one", "You pick a package, open your account and pay on Stripe, where you type the username. Your profile enters the network when the payment is confirmed."),
                 ("Every day", "Visitors come in small numbers and react to what they see first. You go on posting as usual."),
                 ("Any time", "The dashboard adds an estimate for the next 30 days to the numbers you already have."),
             ]},
            {"kind": "prose", "title": ("Who it works for, ", "and who should wait."),
             "paras": [
                 "It works for a business whose profile already shows what it sells, so that a stranger understands in a few seconds what this is. An account with nothing on it sends the same visitors away. If the last post is from the spring, post for two weeks and start then.",
                 "Look at the chart below before you start. Our visitors come from many countries and mostly speak the languages it shows. If all your customers live in one town, a local website and Google Maps will do more for you.",
             ],
             "to": "local", "to_label": "For a local business: websites and Google Maps"},
            {"kind": "audience"},
            {"kind": "callout", "title": "Need more than Instagram?",
             "text": "Our website plans build the site, bring visitors with ads and content, set up a CRM and get the business found on Google, on Maps and in AI answers. From the Momentum plan up, organic Instagram growth is part of it.",
             "to": "websites", "to_label": "See the website plans"},
        ],
        "faqs": [
            ("Are you an Instagram marketing company or an agency?", "A small company with one Instagram service. We show business profiles to the visitors of our own network at a fixed monthly price, so there are no hours to bill and no retainer."),
            ("Do you post for us or manage the account?", "No. Without the password we can't post, reply or change anything, and we never ask for it. You run the account; we bring people to it."),
            ("Do you run ads on Instagram?", "Not in this service. Advertising on Google and Meta belongs to our website plans, for businesses that want calls and bookings as well as an audience."),
            ("Is there a contract or a minimum term?", "No. The package renews every month until you cancel it in the dashboard, and what you have already paid for is delivered."),
            ("Can we choose a country or a city?", "Not as an order. You can tell us where your customers are, and we begin there without promising the result. If your language is missing from the chart, write to us before you pay."),
        ],
        "related": ["promotion", "websites", "local"],
    },
    # ------------------------------------------------------------------------------------------------
    # For creators: the packages as the step before brand deals. Sold for both platforms (the switch in the buy box).
    "influencer": {
        "offer": "packages",
        "title": "Content Creator Agency for the Step Before Brand Deals",
        "description": "A content creator agency for the step before brand deals: an audience of real people on Instagram or TikTok. From {p_starter} a month, no commission.",
        "eyebrow": "For content creators",
        "h1": ("A content creator agency ", "for the part before the brand deals."),
        "lede": "Most agencies sign creators who already have an audience and take a share of their deals. This content creator agency works "
                "on the step before that, the audience itself. We don't broker deals and we take no commission. For a monthly price we "
                "show your Instagram or TikTok profile to real people and ask them to follow. Those who do are the audience every later "
                "deal rests on.",
        "points": ["No commission, no contract, no exclusivity", "Followers who are people, with their likes and comments", "You keep the account and every deal you make"],
        "blocks": [
            {"kind": "list", "title": ("How to get brand deals: ", "what is checked before anyone writes."),
             "lead": "The follower count gets you noticed. These four decide whether the message is sent.",
             "items": [
                 ("Whether the followers are real", "A sudden jump, followers without posts, a comment section made of emojis: these are the first things an agency looks for."),
                 ("Reaction, not size", "Likes and comments compared with followers. A small account people answer is worth more to a brand than a large silent one."),
                 ("Who the audience is", "Where they live and what language they speak. A brand that sells in one country wants followers there."),
                 ("Whether the account has a subject", "A brand buys a place in front of a certain group of people. It has to be able to see which one."),
             ]},
            {"kind": "prose", "title": ("What we do for a creator, ", "and what we leave alone."),
             "paras": [
                 "We promote your profile inside our own network. People see it, we ask for a follow, a like and a comment, and some of them say yes. The growth looks like growth because it is: no jump overnight, reactions that rise with the audience, comments in whole sentences.",
                 "We don't negotiate with brands and we don't touch the account. When a brand writes, the deal is yours. The chart on this page shows who is in our network by language, so read it before you pay if you want to work with brands in one particular country.",
             ]},
            {"kind": "example", "title": ("How long the road is: ", "1,000, 5,000 and 10,000 followers."),
             "lead": "No package can promise a number. Each has a typical monthly range, and that tells you roughly what to expect.",
             "cols": ["If your goal is", "The package that fits", "How long it typically takes"],
             "rows": [
                 ("1,000 followers", "Starter Creator", "Usually inside the first month"),
                 ("5,000 followers", "Rising Influencer", "One to three months in a typical run"),
                 ("10,000 followers", "Pro Influencer", "One to three months in a typical run"),
             ],
             "note": "Worked out from each package's typical monthly range. A paid month that ends below its range leaves a balance we deliver later at no extra charge."},
            {"kind": "plans"},
            {"kind": "list", "title": ("Brand deals for small influencers: ", "where the first ones come from."),
             "lead": "Nobody can order a deal for you. You can make the first one easier to say yes to.",
             "items": [
                 ("Products you already use", "Post about them and tag the brand. It shows what working with you would look like before anybody has paid for it."),
                 ("A message you write yourself", "Small brands have no team that searches for creators. Two of your posts and one idea are enough to open the conversation."),
                 ("One page of numbers", "The age, countries and languages of your audience, and the average likes and comments on a post. Expect to be asked for them."),
             ]},
            {"kind": "audience"},
            {"kind": "callout", "title": "Starting from zero?",
             "text": "Then the first job is the profile: a subject, a bio, a rhythm you can keep. Our guide goes through it in order, up to what to say when the first brand writes.",
             "to": "g_influencer", "to_label": "Read: how to become an influencer"},
        ],
        "faqs": [
            ("Are you a content creator management agency?", "No. We don't represent creators, negotiate for them or sign anything in their name. We work on the audience. What you do with it is yours, and so is every deal."),
            ("How do I get sponsored on Instagram with a small account?", "Keep to one subject, show products you already use and put an email address in the bio. Brands that work with small accounts want followers who answer, so real comments under your posts help you more than a large silent number."),
            ("How to get brand deals on TikTok: is it different there?", "The checks are the same. On TikTok the videos speak first, so pin the three that show how you would present a product. TikTok also runs a marketplace of its own where brands look for creators, with its own entry rules."),
            ("At what follower count do brands start to pay?", "There is no fixed number. Small accounts with a clear subject are offered products and paid posts long before they are large, and large accounts with a silent audience are passed over."),
            ("Will brands see these followers as real?", "They are real people who saw your profile and chose to follow. If a brand asks how you grew, you can say exactly that: paid promotion to real people."),
            ("Do you take a commission?", "No. You pay the monthly package price and nothing else, whatever you earn."),
        ],
        "related": ["promotion", "tiktok", "g_influencer"],
    },
    # ------------------------------------------------------------------------------------------------
    "about": {
        "title": "About Sterr Marketing: Who Runs It and How to Check",
        "description": "Sterr Marketing was founded in 2026 by Ekin Sipahi and is run by Sterr Technologies OÜ in Tallinn. Who we are, how we work and where to verify us.",
        "eyebrow": "About",
        "h1": ("A small team, ", "a founder you can write to."),
        "lede": "Sterr Marketing does two things. It brings local businesses customers, with a website, a Google Business Profile and the way AI answers describe them, "
                "and it shows Instagram and TikTok accounts to the real people in our own network. "
                "It was founded in 2026 by Ekin Sipahi and is run by Sterr Technologies OÜ, a company registered in the European Union.",
        "story_title": ("Where Sterr ", "comes from."),
        "story": [
            "Ekin Sipahi is a dentist, and Sterr began with the projects closest to home. The team behind it built and runs clinic websites and dentaltourism.tr, a patient platform that takes enquiries in 16 languages.",
            "Sterr Marketing offers the same work to everyone else: websites that come with the work of bringing customers to them, and the Instagram and TikTok side, which Ekin Sipahi runs personally.",
            "We keep one rule: say what is true, even when the truth is a smaller number. That is why this site publishes who is in our network, sells likes and comments only as part of real growth, and gives ranges where others give promises.",
        ],
        "how_title": ("How we work, ", "in four sentences."),
        "how": [
            ("We sell what we can measure", "Your dashboard shows followers and profile visits counted by our own system, by day and by country."),
            ("We never touch your account", "No password, no login, no software acting in your name."),
            ("We make up what falls short", "A paid month below its range leaves a balance, delivered later at no extra charge."),
            ("Leaving is one button", "Cancel in your dashboard. Nobody calls to talk you out of it."),
        ],
        "company_title": "Company details",
        "rows": [
            ("Brand", "Sterr Marketing"),
            ("Legal name", "Sterr Technologies OÜ"),
            ("Registry", "Estonian Business Register · 17591465"),
            ("Registered address", "Tornimäe tn 5, 10145 Tallinn, Estonia"),
            ("Founded", "2026"),
            ("Founder", "Ekin Sipahi"),
            ("Payments", "Stripe"),
        ],
        "contact_title": ("Write to us ", "before you decide."),
        "contact_text": "Questions about a package, a website or anything on this site: write on WhatsApp or by email, or to the founder directly on Instagram.",
        "related": ["local", "g_maps", "guides"],
    },
    # ------------------------------------------------------------------------------------------------
    # The form for a message. (Those of the account area are in apps/growth.)
    "contact": {
        "title": "Contact Sterr Marketing: WhatsApp, Email or a Short Note",
        "description": "Write to Sterr Marketing on WhatsApp or by email, or leave three lines here. A person reads every message.",
        "eyebrow": "Contact",
        "h1": ("Write to us. ", "A person reads it."),
        "lede": "WhatsApp is the quickest way to reach us. If you'd rather leave a note, the form asks for three things, and one of them is optional.",
        "form": {"labels": {"name": "Your name", "contact": "Phone, WhatsApp or email", "message": "What is it about?"},
                 "optional": "optional",
                 "contact_help": "Whichever you'd like the answer on.",
                 "message_ph": "For a website: what you sell, and where.",
                 "required": "Please fill this in.", "submit": "Send", "error": "Please check the marked fields.",
                 "rate": "Too many messages from this connection. Please write to us on WhatsApp instead.",
                 "again": "Please press Send once more. We check every message for bots, and this one came very quickly."},
        "about_plan": "About the {name} plan",
        "other_ways": "Or reach us directly",
        "done_title": "Thanks. We have it.",
        "done_text": "We'll read what you sent and answer where you asked us to.",
        "paid_title": "Payment received. Welcome.",
        "paid_text": "Your plan is active and the receipt is in your email. We'll use the email of your account and the phone number from the payment to arrange the first call.",
    },
}
PAGES.update(en_web.PAGES)
PAGES.update(en_beauty.PAGES)
PAGES.update(en_guides.PAGES)

LEGAL = {
    "terms": {
        "title": "Terms | Sterr Marketing",
        "description": "The terms for using sterrmarketing.com, for the website plans and for the monthly Instagram and TikTok subscriptions of Sterr Technologies OÜ.",
        "h1": "Terms",
        "sections": [
            ("Who we are", ["These terms govern the use of sterrmarketing.com (the “Site”), run by Sterr Technologies OÜ, a private limited company registered in Estonia (registry code 17591465), Tornimäe tn 5, 10145 Tallinn, Estonia (“Sterr Marketing”, “we”). By using the Site, and by starting a payment from it, you accept them."]),
            ("1. Monthly packages for Instagram and TikTok", [
                "Growth is sold only as monthly packages, in three sizes: {p_starter}, {p_rising} or {p_pro} a month. A package is a subscription that renews every month until it is canceled. Payment is taken by Stripe.",
                "To start a package you first open an account on the Site, with Google or with an email address that you confirm with a code we send to it. We also need the username of your Instagram or TikTok account, which you type on Stripe's payment page together with your phone and payment details. If the username cannot be read, we ask for it in your dashboard, and the promotion starts once it is given. We never ask for the password of your Instagram or TikTok account.",
                "In every package, we show the profile to real people who visit our own network and ask them to follow, like, watch and comment; each person decides whether to do so. For that reason the monthly follower, like and comment figures on the Site are typical ranges, not fixed counts we commit to. Delivery is spread over each 30-day period, and the account must stay public while the package runs. Likes, views and comments are not sold on their own. Neither the posts that receive attention nor the countries followers come from can be selected: the audience reflects who is in our network at the time, as published on the Site.",
                "Three days before each renewal we email a reminder with the renewal date, the amount and how to cancel. You can cancel at any time with the “Cancel subscription” button in your dashboard or on the billing page, with no call or approval; the cancellation is confirmed by email at once. Canceling stops the next payment; the paid period runs to its end, and the cancellation can be taken back before then. Because the service starts with the payment, fees for paid periods are not refunded.",
            ]),
            ("1.1 Growth carried forward", [
                "Growth that depends on real people varies from month to month, and a month may end below its target. We reconcile the applicable follower targets of paid periods against verified delivery, including delivery that makes up earlier shortfalls. The outstanding balance is the total applicable target minus verified delivery, and is never less than zero. A month in progress is not a shortfall merely because it has not ended.",
                "We complete the outstanding balance in later months, in addition to those months' normal growth, at no extra charge. Canceling your subscription, stopping automatic payments through Stripe or removing a saved payment method does not end this obligation for paid periods: we keep reconciling and delivering until the balance is complete, and you do not need to subscribe again or pay again. Removing a payment method alone does not cancel a subscription; use the cancel option to stop renewals.",
                "Your profile must stay public and reachable for completion. The balance is a service obligation measured in followers. This policy does not limit mandatory consumer rights, applicable refund rights or the right to dispute a payment.",
            ]),
            ("2. Website + customer acquisition plans", [
                "The plans (Spark {w_spark}, Momentum {w_momentum}, Dominance {w_dominance} a month) are monthly subscriptions covering the building of a website, the set-up of a CRM, visibility work for search, maps and AI answers, and monthly advertising and content work as described on the Site. Advertising budgets paid to platforms are not included. A plan that is paid online also starts with an account on the Site. The detailed scope is agreed with you in writing after you start.",
                "If the system we build does not bring your business customers within the first 90 days, we refund the plan fees you paid for that period on request. Marketing results otherwise depend on many factors, including your market, your offer and how enquiries are handled, and past work shown on the Site does not mean the same result for every business.",
            ]),
            ("3. Guides", ["The guides on the Site are general information, written to the best of our knowledge on the date shown. Platforms such as Instagram and Google change their products and rules; check their own help pages before acting on a detail."]),
            ("4. Intellectual property", ["The text, design and marks on the Site belong to Sterr Technologies OÜ or its licensors and may not be copied or used commercially without written permission. Work shown as examples is published with the client's consent."]),
            ("5. Liability", ["The Site is provided as it is. To the fullest extent the law allows, we are not liable for indirect loss arising from its use, or for the content of third-party sites we link to."]),
            ("6. Personal data", ["Personal data is handled as described in the privacy policy."]),
            ("7. Governing law", ["These terms are governed by Estonian law. If you act as a consumer, this does not take away rights you have under the mandatory consumer protection rules of the country where you live."]),
            ("8. Contact", ["{contact}"]),
        ],
    },
    "privacy": {
        "title": "Privacy Policy | Sterr Marketing",
        "description": "How Sterr Marketing (Sterr Technologies OÜ) collects, uses and protects personal data on sterrmarketing.com.",
        "h1": "Privacy policy",
        "sections": [
            ("Who is responsible", ["Sterr Technologies OÜ (registry code 17591465), Tornimäe tn 5, 10145 Tallinn, Estonia, is the controller of the personal data handled on sterrmarketing.com."]),
            ("1. What we collect", [
                "Accounts: the email address you open your account with and that it is confirmed. If you choose a password we keep only an irreversible hash of it, and the code we send to your address is kept only as a hash too; with Google sign-in, the email and name Google has verified. What you chose before opening the account, and a sign-up you have not finished, wait in your session on our server and are not turned into an account or an order. We never ask for the password of your Instagram or TikTok account.",
                "Packages: the package you chose, and the Instagram or TikTok username and phone number you give to Stripe at checkout. We keep your subscription's status and periods and the delivery numbers shown in your dashboard.",
                "Payments: Stripe processes them. When you go to the payment page we give Stripe your email address, the number of your account and a mark made from your IP address, from which the address cannot be read. Your card details never reach us; we keep only payment and subscription identifiers. To stop people who try out stolen cards, we ask Stripe how many payment pages your account has opened and how many cards were refused, and when.",
                "Website plans: the email of your account, and the name, phone and business name you give to Stripe at checkout.",
                "Messages: the name, the phone number or email address and the message you send through the contact form.",
                "Technical data: IP address, browser information, the page a purchase was started from and campaign parameters (UTM, Google Ads click id) if present.",
                "Bot check: the buttons and forms that start a payment, open an account, sign in or send a message are checked for bots, by us and by Cloudflare Turnstile. Turnstile looks at technical signals from your browser and connection, sometimes asks you to tick a box, and sets no advertising cookies; Cloudflare processes that data for the check.",
                "Analytics: only if you agree in the banner, Google Analytics collects usage data with cookies. Without your agreement no analytics cookie is set.",
            ]),
            ("2. Why we use it", ["To open your account and check that the email address is yours; to deliver the package or plan you ordered and show its progress in your dashboard; to contact you about it; to answer your messages; to prevent abuse and handle payment disputes; to measure how the Site performs; and to meet legal obligations."]),
            ("3. Legal bases", ["Performance of a contract with you, our legitimate interests (security, service quality, defending disputes), legal obligations, and your consent where required (GDPR Article 6)."]),
            ("4. Who receives it", ["We do not sell personal data. It is shared only with providers that help us run the Site and the service, and only as far as needed: hosting and database, payments (Stripe), email delivery, website security and the bot check (Cloudflare), our own delivery network (your public username and package), and analytics if you agreed. It may be disclosed to authorities where the law requires."]),
            ("5. Transfers", ["Some providers are in the European Union and some in the United States. Transfers outside the EU rely on the safeguards the GDPR provides, such as standard contractual clauses."]),
            ("6. How long we keep it", ["Account and package data for as long as your account exists, and afterwards for the periods the law requires for accounting and disputes. Messages that do not become a contract for up to 24 months. A sign-up you do not finish ends with your session, at the latest 60 days after your last visit. Then the data is deleted or anonymised."]),
            ("7. Security", ["Encrypted connections (HTTPS), restricted access and authorisation."]),
            ("8. Your rights", ["You may ask for access to your data, its correction or deletion, restriction of or objection to processing, and data portability, and you may withdraw consent at any time. You may complain to the Estonian Data Protection Inspectorate (Andmekaitse Inspektsioon) or to the authority where you live."]),
            ("9. Contact", ["{contact}"]),
        ],
    },
}
