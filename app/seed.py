"""Sample expert packs and example projects so the demo is not empty.

The experts are fictional and the content is invented for the demo. It is not real advice.
"""
from __future__ import annotations

import sqlite3

from . import knowledge, standard

NOTE = "Sample content invented for the demo, not real advice."

PACKS = [
    {
        "title": "Starting a small food business in East Flanders",
        "expert": "Pieter Claeys (fictional)",
        "region": "East Flanders, Belgium",
        "topic": "Business start-up",
        "price": 2,
        "description": "An accountant's view on the plan, the legal form and the first-year numbers of a small food business.",
        "text": """A food truck in this sample needs between 45,000 and 70,000 euro to start: the truck and its fitting take about two thirds, the rest is permits, first stock, insurance and three months of living costs. Banks in this sample ask for a quarter of the amount as own money and want to see a plan with a realistic number of selling days, which for a first year is 90 to 110 days.

Most starters in this sample begin as a sole trader because it is cheap and quick, and move to a company once profit passes roughly 50,000 euro a year. The exception is anyone starting with a partner or with a loan above 50,000 euro: they are better off with a company from day one, because it separates private assets from the business.

The numbers that decide whether the plan works are the average ticket, the customers per hour at peak and the food cost. In this sample a healthy food truck has a food cost under 30 percent, an average ticket of 11 euro and serves 50 customers in a peak hour. A menu with more than six items slows the queue and almost always lowers the turnover.

Test before buying. Renting a truck for three weekends costs about 1,200 euro in this sample and tells more than any plan: whether the menu can be served fast enough, and whether the founder still likes the work after a twelve-hour day.""",
    },
    {
        "title": "Food truck permits in Ghent",
        "expert": "Lotte Vermeiren (fictional)",
        "region": "Ghent, Belgium",
        "topic": "Local permits",
        "price": 2,
        "description": "Which registrations and authorisations a food truck needs in Ghent, in which order, and how long they take.",
        "text": """Before the first sale a food truck operator needs three things in order: a registered business with the right activity codes, a registration with the food safety agency for mobile food preparation, and an itinerant trade authorisation. In this sample the three together take about six weeks, and the itinerant trade authorisation is the slowest of the three.

Apply in the right order. The business registration comes first because the other two ask for its number. The food safety registration can be filed the same week. The itinerant trade authorisation is requested through a business counter and in this sample costs about 150 euro; the card must be visible in the truck during every sale.

A yearly gas inspection certificate and proof of liability insurance must be in the truck at all times; market supervisors and event organisers do ask for both. Anyone who serves alcohol needs a separate declaration to the city, which takes another three weeks in this sample.

Applications sent in January are handled faster because the yearly review of pitches happens in February. The city's counter for traders is only reachable by phone before 10:00, and a visit with a complete file is quicker than email.""",
    },
    {
        "title": "Buying and fitting a food truck",
        "expert": "Jonas Maes (fictional)",
        "region": "Flanders, Belgium",
        "topic": "Vehicle and equipment",
        "price": 3,
        "description": "A builder of food trucks on weight, gas, power and cold storage, and on what to check in a second-hand truck.",
        "text": """Weight is the first thing to check. A truck that weighs more than 3,500 kg when loaded cannot be driven on a normal car licence. In this sample, half of the converted vans offered second-hand are over that limit once water, gas bottles and stock are on board. Ask for a weighing ticket of the loaded truck, not the figure in the papers.

The gas installation must be built and certified by a recognised fitter. Fitting it yourself and having it checked afterwards rarely works: in this sample two out of three self-built installations failed the first inspection, and rebuilding cost more than a professional fit. Budget 2,500 to 4,000 euro.

Power decides what can be cooked. Fryers and ovens on electricity need a 32 amp connection, which many markets and events do not offer. Trucks that cook on gas and use electricity only for cooling and light can work from a household socket almost anywhere.

Cold storage is needed in two places: in the truck and at home base. The home base must be a room that meets food safety rules, with washable walls and a separate hand basin; a garage with a fridge is refused in this sample. Renting space in a shared professional kitchen is the usual solution in the first year.""",
    },
    {
        "title": "Markets and events around Ghent",
        "expert": "Amira El Idrissi (fictional)",
        "region": "Ghent, Belgium",
        "topic": "Pitches and events",
        "price": 2,
        "description": "How pitches at markets are really handed out and how to get onto festivals and private events.",
        "text": """Pitches at the weekly markets are split into fixed pitches and day pitches. Fixed pitches go by waiting list and in this sample the wait for a food pitch is about fourteen months. Day pitches are handed out on the morning itself by the market supervisor, at 7:15, in order of arrival. New operators do best to start with day pitches on the smaller neighbourhood markets, where the supervisor gets to know them.

Private events are where most starting food trucks earn their margin. Festivals ask a pitch fee of 10 to 20 percent of turnover or a fixed fee. Always ask for the electricity supply in writing: in this sample a third of the complaints from new operators are about a promised 32 amp connection that turned out to be a household socket.

Festival line-ups for the summer are decided between November and January. Organisers choose from a short list of trucks they know, so a new truck gets in by offering to cover a small autumn or winter event first. Photos of the truck serving a queue matter more than the menu.

Operators who join the local traders' association hear about freed-up fixed pitches before they are published. Company events on weekdays pay a fixed fee per head, in this sample 12 to 16 euro, and fill the days when markets earn little.""",
    },
    {
        "title": "Heat pumps in old houses",
        "expert": "Marc Delvaux (fictional)",
        "region": "Wallonia, Belgium",
        "topic": "Energy renovation",
        "price": 3,
        "description": "An installer with twenty years of renovation work on the order of works, stone walls and radiators in houses built before 1980.",
        "text": """The order of works decides whether a heat pump performs in an old house. Roof insulation first, then windows and airtightness, then the heat pump. In this sample, houses that installed the heat pump before insulating the roof used about 40 percent more electricity than predicted, and half of them needed a larger unit than a properly insulated house would have.

For thick stone walls, interior insulation needs care: a vapour-open system and a check of the beam ends, or moisture problems appear after two or three winters. Many owners in this sample are better off with a hybrid heat pump that keeps the existing boiler for the coldest days, and move to a full heat pump once the walls are done.

Radiators sized for 70 degree water rarely give enough heat at the 45 degrees a heat pump prefers. The low-cost fix is to replace only the radiators in the living room and bathroom with larger low-temperature models, and to leave the bedrooms as they are. Budget about a day of work.

The outdoor unit needs a place where its noise does not reach a neighbour's bedroom window; in this sample that means at least four metres, or a wall in between. Decide the place before the works start, because it fixes where the pipes run through the house.""",
    },
    {
        "title": "Renovation grants and loans in Wallonia",
        "expert": "Claire Lambert (fictional)",
        "region": "Wallonia, Belgium",
        "topic": "Grants and financing",
        "price": 3,
        "description": "A former grant file handler on audits, deadlines and the reasons applications are refused.",
        "text": """A grant application in this sample needs an energy audit made before any work starts. Invoices dated before the audit report are refused, and this is the most common reason an application fails. The second most common reason is an installer without the required certification on the date of the invoice. Ask for the certificate number before signing.

The audit lists the works in a recommended order. Grants in this sample are only paid for works done in that order, or with a written reason from the auditor for changing it. Owners who want to start with the heat pump need that written reason in the file.

The grant file must be submitted within four months of the final invoice, and payment takes five to eight months in this sample. Owners who need the money sooner use a zero-interest renovation loan to bridge the gap, which has to be requested before the works start.

Keep three things per invoice: the invoice itself with the installer's certification number, proof of payment from a bank account in the owner's name, and photos of the works before they are covered up. Missing photos of insulation are the usual cause of a reduced grant.""",
    },
    {
        "title": "Selling craft beer in Japan",
        "expert": "Hana Ishikawa-Claes (fictional)",
        "region": "Japan / Belgium",
        "topic": "Export",
        "price": 4,
        "description": "A decade of bringing small Belgian breweries to Japanese importers: finding a partner, labels, pricing and how business is really done.",
        "text": """Small breweries do not sell to Japan, they sell to one importer who sells to Japan. The importer holds the liquor licence, clears customs and owns the relationships with bars and shops. In this sample a first order is one mixed pallet, and the importer decides after two or three shipments whether to continue. Exclusive rights are normally asked for; give them per region or for a limited period of two years.

Approach an importer through an introduction where you can. Cold emails are rarely answered. The trade fairs in spring are where first meetings happen, and a follow-up within a week with a price list in yen and the technical sheets matters more than the meeting itself. Decisions are slow and made by the group; a silence of three weeks is normal and is not a no.

The back label is in Japanese and is the importer's job, but the brewery must supply an exact ingredient list, alcohol by volume, volume and the production process. In this sample, beers with fruit, spices or added sugar fall into a different tax and product category from plain beer, which changes the retail price noticeably. Tell the importer about every ingredient before quoting.

Pricing: as a rule of thumb in this sample, the shelf price in Japan is three to four times the ex-brewery price. Breweries that price too low at the start cannot raise prices later without losing the importer. Best-before dates matter more than in Europe: shops refuse stock with less than a third of its shelf life left.""",
    },
    {
        "title": "Refrigerated shipping from Antwerp",
        "expert": "Tom Verbruggen (fictional)",
        "region": "Antwerp, Belgium",
        "topic": "Logistics",
        "price": 2,
        "description": "A freight forwarder on shipping small volumes of food and drink overseas without losing quality.",
        "text": """Ship beer refrigerated. Unrefrigerated containers crossing the equator reach temperatures that ruin hop-forward beers, and importers test on arrival. A refrigerated container shared with other producers is the normal route for small volumes; in this sample a consolidator in Antwerp fills one for East Asia about every six weeks.

Count ten to twelve weeks from the producer's door to the buyer's warehouse in this sample: one to two weeks waiting for the container to fill, five to six weeks at sea, and the rest for customs and inland transport. Book the slot before bottling, so the beer does not lose shelf life waiting in a warehouse.

A shared refrigerated pallet to East Asia costs 450 to 650 euro in this sample, which is 0.25 to 0.40 euro per bottle. Pallets must be heat-treated and marked, wrapped, and no higher than 1.60 metres; pallets that do not meet this are repacked at the shipper's cost.

Agree in writing who pays for what and from which point. In this sample small producers sell 'free carrier Antwerp': the producer delivers to the consolidator, and the importer pays and insures everything from there. It keeps the producer out of customs and risk at sea.""",
    },
    {
        "title": "Cross-border workers Belgium and the Netherlands",
        "expert": "Sanne de Wit (fictional)",
        "region": "Belgium / Netherlands border",
        "topic": "Working abroad",
        "price": 3,
        "description": "Practical guidance for people who live in one country and work in the other: paperwork, home working and what employers forget.",
        "text": """The first month decides most of the paperwork. In this sample a new cross-border worker arranges four things: a tax number in the work country, a health insurance registration in both countries (insured where you work, registered for care where you live), a statement of which country's social security applies, and a bank account that the employer's payroll accepts.

Home working is the question that causes most trouble. Social security follows the work country as long as home working stays under a threshold of the working time; in this sample that threshold is just under half. Above it, social security moves to the country of residence, with a different contribution level for both the worker and the employer. Tax follows the days physically worked in each country, so a day at home is taxed at home.

Keep a day calendar. In this sample, workers who could show a simple calendar of where they worked each day settled their tax returns without discussion, and those who could not were assessed on an estimate that was rarely in their favour. Employers are asked for the same calendar in an audit.

What employers forget: a company car registered in the work country and driven privately in the home country needs a declaration kept in the car. Pension built up in one country is taxed under different rules when paid out in the other. Child benefit is paid by the work country first, with a top-up from the home country that has to be applied for separately.""",
    },
]

# Why each sample expert knows the subject and the region. Shown to buyers next to an answer.
CREDENTIALS = {
    "Starting a small food business in East Flanders": "Accountant in Ghent for 14 years, with about 60 starting food businesses in East Flanders as clients.",
    "Food truck permits in Ghent": "Ran her own food truck in Ghent for 8 years and now handles permit files for other traders.",
    "Buying and fitting a food truck": "Has built and converted more than 120 food trucks in his workshop near Aalst since 2012.",
    "Markets and events around Ghent": "Booked food stands for festivals and company events around Ghent for 10 years.",
    "Heat pumps in old houses": "Heating installer in the province of Liège for 20 years, mostly in stone houses built before 1980.",
    "Renovation grants and loans in Wallonia": "Handled renovation grant files at a Walloon energy desk for 9 years before advising owners.",
    "Selling craft beer in Japan": "Lived in Tokyo for 11 years and has placed 30 small Belgian breweries with Japanese importers.",
    "Refrigerated shipping from Antwerp": "Freight forwarder at the port of Antwerp for 16 years, specialised in chilled food and drink.",
    "Cross-border workers Belgium and the Netherlands": "Advised cross-border workers at a border information point in Limburg for 12 years.",
}

# Consultancy: experts a consultant calls on during a market-entry engagement in Belgium.
CONSULTING_PACKS = [
    {
        "title": "Store leases in Brussels",
        "expert": "Sophie Dumont (fictional)",
        "region": "Brussels, Belgium",
        "topic": "Lease law",
        "price": 5,
        "credential": "Lawyer in Brussels for 14 years, acting for retailers on the Rue Neuve, Avenue Louise and in the shopping centres.",
        "description": "How store leases work in Brussels, where the rules and the market differ from Flanders.",
        "text": """Lease law is set per region, and Brussels has its own rules. In this sample a store lease in Brussels runs for at least nine years with an exit for the tenant every three years, as in Flanders, but the short-term lease works differently: it can run up to one year and its rules on notice differ from the Flemish ones. A lease written for a store in Antwerp cannot be copied for a store in Brussels.

Leases in Brussels in this sample are written in French or Dutch at the choice of the parties, and most owners propose French. A tenant may ask for a Dutch version, and should do so before signing, because the signed version is the one a judge reads.

Rents on the Rue Neuve in this sample run from 1,600 to 1,900 euro per square metre a year, the highest in the country. Owners there are often institutional investors with fixed lease models and little room on the wording, but real room on the rent-free period: six to nine months is achievable for a new chain.

Brussels has 19 municipalities, each with its own rules and taxes on signs, terraces and shop fronts. In this sample the yearly local taxes for the same store differ by a factor of three between municipalities, and they are the tenant's cost unless the lease says otherwise.""",
    },
    {
        "title": "Store leases in Wallonia",
        "expert": "Julien Renard (fictional)",
        "region": "Wallonia, Belgium",
        "topic": "Lease law",
        "price": 4,
        "credential": "Notary's lawyer turned retail adviser in Liège and Namur for 11 years, handling leases in city centres and retail parks.",
        "description": "How store leases work in Wallonia, and what is different about its city centres and retail parks.",
        "text": """Wallonia has its own lease rules. In this sample the nine-year store lease with an exit every three years applies as elsewhere, and Wallonia also has a short-term lease of up to one year, with its own conditions. Leases are in French, and so is every notice: a renewal request sent in Dutch to a Walloon landlord is open to challenge.

City-centre retail in this sample is weaker than in Flanders, and owners are more willing to deal. Rents on the main streets of Liège and Namur run from 400 to 900 euro per square metre a year, and a rent linked partly to turnover is accepted far more often than in Flanders.

Retail parks and shopping centres carry more of the trade than in Flanders. Their leases in this sample add service charges of 40 to 80 euro per square metre, a duty to open during all centre hours and a marketing contribution. Read these three clauses before the rent.

A store above a certain sales surface needs a commercial establishment permit from the region, which in this sample takes five to seven months. Sign the lease on condition that the permit is granted, or the rent runs while the store may not open.""",
    },
    {
        "title": "The Belgian retail market for foreign chains",
        "expert": "Katrien Smets (fictional)",
        "region": "Belgium",
        "topic": "Market entry",
        "price": 4,
        "credential": "Spent 18 years guiding foreign chains into Belgium, first at a retail federation in Brussels and then on her own.",
        "description": "How the Belgian retail market differs from its neighbours, and where foreign chains misjudge it.",
        "text": """Belgium is three retail markets, not one. In this sample, chains that treated Flanders, Brussels and Wallonia as one market needed two years longer to reach break-even than chains that started in one region. Dutch chains do best starting in Flanders, and French chains in Wallonia and Brussels, because the language, the media and the shopping habits follow the neighbour.

Belgian shoppers in this sample spend more per visit and visit less often than Dutch shoppers, and they are slower to switch to a new name. A Dutch formula that relies on low prices and high footfall has to plan for a first year at 60 to 70 percent of the Dutch turnover per store. Loyalty cards and local folders work better than national advertising.

A sound market case for a first wave in this sample has five to eight stores in one region within eighteen months. Fewer stores do not carry the cost of a Belgian head office and logistics; more stores spread the team too thin. The usual first cities are Antwerp, Ghent, Mechelen, Leuven and Hasselt.

The mistakes seen most in this sample: copying the Dutch assortment without checking Belgian brands, pricing in round Dutch price points, and running Belgium from the Dutch head office without a country manager who knows the market. Each of the three shows up in the figures within six months.""",
    },
    {
        "title": "Shopping streets and store locations in Flanders",
        "expert": "Bram Willems (fictional)",
        "region": "Flanders, Belgium",
        "topic": "Store locations",
        "price": 3,
        "credential": "Retail property broker in Antwerp and Ghent for 15 years, with over 200 store deals on the main shopping streets.",
        "description": "Where to open, what a location costs and how to read a Flemish shopping street.",
        "text": """Prime rents in this sample: the Meir in Antwerp at 1,500 to 1,800 euro per square metre a year, the Veldstraat in Ghent at 1,100 to 1,400, and the main streets of Mechelen, Leuven and Hasselt at 500 to 800. One street back from the main street, rents drop by half and footfall by two thirds.

Footfall counts are published per street and per month. Ask for Saturday counts and for the side of the street: in this sample the sunny side of a Flemish shopping street has 20 to 30 percent more passers-by than the shady side, and rents do not always reflect it.

Retail parks on the edge of cities are the cheaper route for stores above 800 square metres, at 110 to 160 euro per square metre in this sample. They need a socio-economic permit for larger surfaces, which takes four to six months and should be in the plan before a lease is signed.

A new chain rarely gets the best unit in its first deal. Owners in this sample give the best units to tenants they know, so the practical route is a good second-best unit, a first year of paying on time, and then a move or a second store on the main stretch.""",
    },
    {
        "title": "Store leases in Flanders",
        "expert": "Els Peeters (fictional)",
        "region": "Flanders, Belgium",
        "topic": "Lease law",
        "price": 5,
        "credential": "Real-estate lawyer at the Antwerp bar for 17 years, negotiating store leases in Antwerp, Ghent and Leuven for chains entering Belgium.",
        "description": "What a retail tenant signs up to in Flanders, and what can be negotiated.",
        "text": """A commercial lease in this sample runs for at least nine years. The tenant can leave at the end of every three-year period with six months' notice; the landlord can only do so in limited cases written into the lease. Foreign chains used to five-year leases should read the nine years as three options to leave, not as a nine-year commitment.

The tenant has a right to renew the lease up to three times, and must ask for renewal in a fixed window, in this sample between 18 and 15 months before the end, by registered letter and with fixed wording. A request sent a week late or in the wrong form loses the right, and this is the costliest mistake foreign tenants make.

For testing a city, the short-term lease of up to one year that exists in Flanders is the better tool. It can be ended by the tenant with one month's notice and carries no renewal right. In this sample chains use it for a pop-up of six to twelve months before signing a long lease.

Points that can be negotiated in this sample: a rent-free period of three to six months for fitting out, a cap on the yearly indexation of the rent, the right to hand the lease to a sister company, and who pays property tax. A bank guarantee of three to six months' rent is standard.""",
    },
    {
        "title": "Hiring store staff in Belgium",
        "expert": "Nadia Benali (fictional)",
        "region": "Belgium",
        "topic": "Employment",
        "price": 4,
        "credential": "Ran payroll and HR for retail chains at a Belgian payroll provider for 13 years, including four Dutch entrants.",
        "description": "Pay, contracts and working hours for store staff, and how they differ from the Netherlands.",
        "text": """Every employer falls under a sector committee that sets minimum pay, bonuses and working hours. Which retail committee applies depends on the number of staff and the kind of goods, and it changes when a chain grows past a threshold. In this sample, Dutch chains that started under the committee for small retailers moved to the one for large chains at around 50 staff, with a pay rise of 4 to 6 percent for existing staff.

Wages follow automatic indexation: when prices rise, pay rises by the same percentage, in most retail committees once a year in January. A Dutch budget that assumes negotiated increases is too low; in this sample the cost per store employee is 15 to 25 percent above the Dutch level for the same gross pay, because of employer contributions, the end-of-year bonus and double holiday pay.

Flexible contracts are narrower than in the Netherlands. Zero-hour contracts do not exist; part-time contracts must state the hours and the schedule, and schedules must be given to staff a fixed number of days ahead. Student workers are the flexible layer: they can work a set number of hours a year at reduced contributions.

A company with 50 staff must hold elections for a committee on safety, and with 100 staff for a works council. The elections happen every four years on fixed dates for the whole country, and a new entrant in this sample should check whether its growth crosses a threshold before the next election date.""",
    },
    {
        "title": "Language rules for companies in Belgium",
        "expert": "Thomas Lefèvre (fictional)",
        "region": "Flanders, Brussels and Wallonia",
        "topic": "Language law",
        "price": 3,
        "credential": "Bilingual employment lawyer in Brussels for 12 years, advising companies working across the three regions.",
        "description": "Which language a company must use with staff, customers and authorities in each region.",
        "text": """The language of employment follows the place of work. In this sample, contracts, pay slips, work rules and instructions for staff in Flanders must be in Dutch, in Wallonia in French, and in Brussels in Dutch or French according to the employee's language. A document in the wrong language is treated as if it does not exist, and an employee can rely on that years later.

A Dutch chain can reuse its Dutch contracts in Flanders for language, but not for content, because they refer to Dutch law. For stores in Brussels and Wallonia everything needs a French version made by someone who knows Belgian employment terms; translations made in France use different words for pay and notice.

For customers the rules are lighter but real. Labels, safety information and warranty terms must be in the language of the region where the product is sold, and in both languages in Brussels. Advertising is free, but in this sample chains that advertised in Dutch only in Brussels lost a visible share of French-speaking customers.

Communities near the language border and around Brussels have special arrangements for residents who speak the other language. A store there is not obliged to serve in both languages, but staff who can are worth more than the best location in this sample.""",
    },
    {
        "title": "Opening hours and sales periods in Belgium",
        "expert": "Ilse Goossens (fictional)",
        "region": "Belgium",
        "topic": "Trade rules",
        "price": 3,
        "credential": "Worked 10 years as an inspector of trade practices before advising retailers on opening hours and promotions.",
        "description": "When a store may open and when it may discount, and what inspectors look at.",
        "text": """Stores in this sample must close for one full day a week, by default Sunday, and may not open before 5:00 or after 20:00, with 21:00 on Fridays. Tourist centres and some city centres are exempt, and cities grant a number of extra open Sundays a year. A chain should check the status per city before planning Sunday staff.

The sales periods are fixed: January and July. In the month before each, clothing, shoes and leather goods may not be advertised with price reductions. Dutch chains running a rolling mid-season promotion across both countries break this rule in Belgium every year, and inspectors look for it.

A price reduction must refer to the lowest price asked in the 30 days before. 'From' prices and crossed-out recommended prices are where most fines come from in this sample. Loyalty discounts for cardholders fall outside the rule if they are personal.

Opening promotions are allowed, but a liquidation or closing-down sale has its own conditions and a maximum duration. For a new store, the safe formula in this sample is an opening offer limited to the first two weeks and announced as such.""",
    },
]

# The same five phases for every project.
PHASES = [
    ("Initiate", "Define what you want to achieve and whether it is worth doing."),
    ("Plan", "Work out the steps, the budget and who you need."),
    ("Execute", "Do the work and solve what comes up."),
    ("Monitor", "Check progress, cost and risks, and adjust."),
    ("Close", "Hand over, wrap up and note what you learned."),
]

# Example projects: what the project is and who is on the team.
EXAMPLES = [
    {
        "title": "Help a Dutch retail chain open stores in Belgium",
        "team": "Anna: partner, retail strategy and market entry in the Netherlands\n"
                "Ben: manager, project management and business cases\n"
                "Chloé: consultant, market research and data analysis",
    },
    {
        "title": "Open a food truck in Ghent",
        "team": "Me: cook with 10 years in restaurant kitchens\n"
                "My sister: bookkeeping for a small shop",
    },
]

from .seed_extra import NEW_PACKS, REVIEWS  # noqa: E402

PACKS.extend(CONSULTING_PACKS)
PACKS.extend(NEW_PACKS)


def run(con: sqlite3.Connection) -> None:
    """Add the sample packs that are not there yet (by title), and fill in missing backgrounds."""
    for p in PACKS:
        credential = p.get("credential") or CREDENTIALS.get(p["title"], "")
        row = con.execute("SELECT id FROM packs WHERE title = ?", (p["title"],)).fetchone()
        if row:
            con.execute("UPDATE packs SET credential = ? WHERE id = ? AND credential = ''", (credential, row["id"]))
            continue
        cur = con.execute(
            "INSERT INTO packs (title, expert, region, topic, description, price, credential, published) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, 1)",
            (p["title"], p["expert"], p["region"], p["topic"], f"{p['description']} {NOTE}", p["price"], credential),
        )
        knowledge.add_text(con, cur.lastrowid, "Expert notes", p["text"])
    # Every pack in the pack standard (EXPERT.md, cv.md, knowledge/, cases/), built once from the notes and CV.
    cvs = standard.load_cvs()
    for row in con.execute("SELECT * FROM packs WHERE id NOT IN (SELECT DISTINCT pack_id FROM pack_files)").fetchall():
        standard.seed_files(con, dict(row), cvs.get(row["title"]))
    for title, reviews in REVIEWS.items():
        row = con.execute("SELECT id FROM packs WHERE title = ?", (title,)).fetchone()
        if row and not con.execute("SELECT 1 FROM reviews WHERE pack_id = ? AND seeded = 1", (row["id"],)).fetchone():
            con.executemany(
                "INSERT INTO reviews (pack_id, rating, comment, author, seeded) VALUES (?, ?, ?, ?, 1)",
                [(row["id"], stars, comment, author) for stars, comment, author in reviews],
            )
