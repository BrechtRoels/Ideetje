"""Ten more experts for the consultancy example (a Dutch retail chain entering Belgium), and sample reviews.

All people, figures and quotes are invented for the demo. They are not real advice or real reviews.
"""
from __future__ import annotations

NEW_PACKS = [
    {
        "title": "Setting up a Belgian company and VAT",
        "expert": "Wouter Janssens (fictional)",
        "region": "Belgium",
        "topic": "Company setup",
        "price": 4,
        "credential": "Corporate accountant in Mechelen for 15 years, setting up Belgian subsidiaries for Dutch and German retail groups.",
        "description": "Which legal form to choose, how fast a Belgian company can be set up, and how VAT works for a store chain.",
        "text": """Most foreign chains open their Belgian business as a private limited company, the BV. In this sample the company can be formed within two weeks if a notary and a bank account are arranged at the same time, and the minimum capital is not fixed by law but a notary will ask for a start capital that matches the plan. A Dutch parent company usually holds the shares directly.

A Belgian company needs a registered address and at least one director who can be a foreign resident. In this sample the chain appoints a country manager as director, so decisions and signatures stay in Belgium and the bank and the landlords have a local contact.

VAT registration is separate and takes about three weeks. In this sample the standard rate on most goods is 21 percent, with lower rates for food and some other goods, and returns are monthly for a chain of this size. A Dutch VAT number does not carry over; the Belgian company needs its own.

Common mistakes in this sample: ordering stock for the first stores before the VAT number exists, which blocks the deduction of VAT on the first invoices, and choosing a bank that needs six weeks to open a business account.""",
    },
    {
        "title": "Corporate tax and annual accounts in Belgium",
        "expert": "Marie Colson (fictional)",
        "region": "Belgium",
        "topic": "Tax and accounts",
        "price": 5,
        "credential": "Tax adviser in Brussels for 13 years, preparing Belgian tax returns and accounts for foreign retail subsidiaries.",
        "description": "The yearly tax and accounting duties of a Belgian subsidiary, and what a foreign parent usually overlooks.",
        "text": """A Belgian company files its annual accounts with the national bank within seven months of the year end, and its corporate tax return a little later, with dates that move every year. In this sample, late filing triggers fines that grow with the delay, and a missing filing blocks the company from getting some official documents.

The standard corporate tax rate in this sample is 25 percent, with a lower rate on the first slice of profit for small companies that meet pay and ownership conditions. A foreign group should not assume the lower rate applies: in this sample most chains owned by a larger parent do not qualify.

Payments to the Dutch parent for services, brand use or loans must be priced as between independent parties. In this sample a short written agreement and a yearly benchmark are enough for a small subsidiary, and without them the tax office can adjust the profit and charge interest.

Start-up losses in the first years can be carried forward without a time limit in this sample, but only up to a yearly cap once profits appear. A chain that expects three loss-making years should plan its financing so that the subsidiary can wait for them.""",
    },
    {
        "title": "Distribution centres and logistics in Belgium",
        "expert": "Joris Hermans (fictional)",
        "region": "Flanders, Belgium",
        "topic": "Logistics",
        "price": 4,
        "credential": "Supply-chain consultant in Antwerp for 16 years, designing store deliveries for retailers entering Belgium from the Netherlands.",
        "description": "How a chain supplies its first Belgian stores, when to open a warehouse, and what deliveries cost.",
        "text": """For a first wave of five to eight stores, serving Belgium from the existing Dutch distribution centre usually works. In this sample a daily truck from a Dutch warehouse to stores around Antwerp, Ghent and Mechelen costs 20 to 30 percent less per store than a new Belgian warehouse until the chain passes about 25 stores.

Third-party warehouses near the Antwerp and Ghent ring roads are the usual first step. Contracts in this sample run for one to three years, are priced per pallet position and per order line, and can be scaled with the number of stores. Space near Antwerp fills quickly in autumn, ahead of the end-of-year peak.

Delivery windows in Belgian city centres are tight. Many centres limit large trucks to early morning hours and some have low-emission zones that exclude older trucks. In this sample, chains that planned deliveries at 11:00 as in Dutch retail parks paid fines in the first month.

Returns and shelf refills from the central warehouse need a clear flow. In this sample chains that sent returns back to the Netherlands paid twice for transport and lost two weeks of stock; a small return point at a Belgian warehouse paid for itself within a year.""",
    },
    {
        "title": "Payments and online shopping habits in Belgium",
        "expert": "Yasmine Haddad (fictional)",
        "region": "Belgium",
        "topic": "Payments and e-commerce",
        "price": 3,
        "credential": "Worked 9 years on payments and webshops at a Belgian bank and a payment provider, then advised retailers on checkout and delivery.",
        "description": "How Belgians pay in stores and online, and what a Dutch webshop must change before selling in Belgium.",
        "text": """Belgians pay with a local debit card scheme in stores and online far more than with credit cards. In this sample a checkout that offers only the Dutch bank-transfer method and credit cards loses a visible share of Belgian orders, and adding the Belgian card and mobile app payment methods raises conversion noticeably.

Terminals in stores must accept the local debit card from day one. In this sample the terminal contract with a Belgian provider takes three to four weeks and the fee per transaction is lower for the local card than for international cards, which matters for a store with many small baskets.

Belgian shoppers expect delivery to a pick-up point or the store as well as to the home, and they often return what they order. In this sample the share of orders collected in a store is higher than in the Netherlands, so an online-to-store option brings footfall as well as orders.

Prices and the legal information on a webshop must be in the language of the visitor. In this sample a shop with Dutch texts only, shown to French-speaking visitors in Wallonia, has a bounce rate twice as high as one with French pages.""",
    },
    {
        "title": "Loyalty and marketing in Belgium",
        "expert": "Dries Van Damme (fictional)",
        "region": "Belgium",
        "topic": "Marketing",
        "price": 3,
        "credential": "Marketing director at a Flemish retail chain for 8 years, then advised foreign brands on their Belgian launch campaigns.",
        "description": "What works to win Belgian customers: loyalty cards, folders, local media and regional differences.",
        "text": """Loyalty programmes are the main marketing tool of Belgian retail. In this sample a typical household carries six to ten loyalty cards, and a new chain without a programme in its first year struggles to get repeat visits. A simple stamp-or-points card at launch works better than a large discount campaign.

Printed folders and local door-to-door leaflets still reach a large part of the public, especially outside the big cities. In this sample a chain in Flanders spends about a third of its first-year budget on folders and local press, a third on social media and search, and the rest on in-store material and opening events.

Flanders and Wallonia need different campaigns, not a translation. In this sample humour that works in Dutch falls flat in French, and well-known local figures and regional media matter more than national ads. A launch in Brussels needs both languages from the first poster.

Opening events matter more than advertising: in this sample the first two weekends bring half the first month's customers, and chains that invited local press and neighbours to the opening got a second wave of visitors through word of mouth.""",
    },
    {
        "title": "Store building permits in Flanders",
        "expert": "Karel Mertens (fictional)",
        "region": "Flanders, Belgium",
        "topic": "Building permits",
        "price": 4,
        "credential": "Architect and permit adviser in Ghent for 14 years, handling fit-out and sign permits for retail chains in Flemish towns.",
        "description": "Which permits a store fit-out, sign or change of use needs in Flanders, and how long they take.",
        "text": """A shop that changes tenant often needs no new permit if the use stays the same, but a change in the facade, a new sign or a larger sales surface does. In this sample a fit-out inside an existing shop with the same use needs only a notification to the municipality, while a new shop front needs a full permit.

Permits are requested at the municipality, with the rules set by the region. In this sample a simple permit is decided in about two months and a permit with public notice takes four to six months, so the plan must put the permit application before the lease signature, or the lease must be conditional on the permit.

Signs have their own rules per municipality: size, height, lighting and the number of signs per shop. In this sample the national brand design often has to be adapted for historic city centres, where illuminated boxes are refused and individual letters are accepted.

Fire safety is checked by the local fire service before opening. In this sample the check is a visit of an hour, and the most common reasons for a delay are missing escape signs, a blocked rear door and a stockroom without a fire-resistant door.""",
    },
    {
        "title": "Store building permits in Brussels and Wallonia",
        "expert": "Camille Gérard (fictional)",
        "region": "Brussels and Wallonia, Belgium",
        "topic": "Building permits",
        "price": 4,
        "credential": "Urban-planning lawyer in Brussels and Namur for 12 years, obtaining shop and sign permits for retailers in both regions.",
        "description": "Which permits a store needs in Brussels and Wallonia, where the rules differ from Flanders.",
        "text": """Brussels and Wallonia have their own planning codes and the rules differ from Flanders. In this sample a shop in Brussels needs a permit for almost any change to the facade, and in many protected streets also for the colours and materials used. Applications are in French or Dutch, and the answer follows in the same language.

In Wallonia, a retail surface above a set size needs a commercial establishment permit in addition to the building permit. In this sample the two procedures run at the same time but the commercial permit takes five to seven months, which is longer than the building permit and so decides the opening date.

In Brussels, several municipalities have their own rules on signs, terraces and opening hours on top of the regional code. In this sample two shops in the same street but in different municipalities paid different yearly sign taxes and needed different permits for the same sign.

Appeals against a permit are possible for neighbours and associations. In this sample a store with a long appeal period of 30 days lost two months, which is why chains in these regions plan the opening of the first store with a buffer of at least a quarter.""",
    },
    {
        "title": "Packaging and waste rules for retailers in Belgium",
        "expert": "Eline Verstraeten (fictional)",
        "region": "Belgium",
        "topic": "Sustainability rules",
        "price": 3,
        "credential": "Environmental compliance consultant for 10 years, registering packaging and waste obligations for retailers across the three regions.",
        "description": "What a chain must register and pay for packaging and waste in Belgium, and what to change before stock arrives.",
        "text": """A company that puts packaged goods on the Belgian market must report its packaging and pay a fee for its recycling, through a recognised collective scheme. In this sample a Dutch chain that already pays in the Netherlands still has to register in Belgium, and its own packaging reports cannot be reused.

Rules for shop bags, reusable cups and single-use plastics are set per region and are stricter in some regions than the Dutch rules. In this sample the ban on certain plastic items took effect earlier in Brussels than in other places, and a chain's product range for the first stores had to be checked item by item.

Stores must offer take-back for batteries, small electrical items and lamps if they sell them. In this sample the take-back is organised with a collective scheme and the store only needs a labelled collection box and a pick-up contract, which takes about two weeks to arrange.

Labels on food and goods follow European rules but with Belgian additions on language and sorting symbols. In this sample the sorting instructions on packaging must be in the language of the region where the product is sold, and packaging with only Dutch texts cannot be sold in French-speaking stores.""",
    },
    {
        "title": "Customer data and privacy for retailers",
        "expert": "Mathieu Lambrecht (fictional)",
        "region": "Belgium",
        "topic": "Data protection",
        "price": 4,
        "credential": "Data-protection lawyer in Brussels for 11 years, advising retail chains on loyalty programmes and customer databases.",
        "description": "What a chain may do with customer data in Belgium, loyalty cards, and what the privacy authority looks at.",
        "text": """European data protection rules apply in Belgium as in the Netherlands, but the Belgian authority has its own practice. In this sample the authority looks first at consent texts and at how long data is kept, and a chain that reuses its Dutch privacy notice without Belgian additions is more likely to get a letter than a fine.

A loyalty programme needs a clear legal basis for each use of the data. In this sample sending personal offers by email needs separate consent, while using purchase data to manage the programme itself does not, and mixing the two in one tick box is the most common mistake.

Transferring customer data to the Dutch parent is allowed inside the EU but should be written down. In this sample a short agreement between the Belgian company and the parent, and a note in the privacy notice, are enough, and the Belgian company stays responsible towards customers.

Cameras in stores need a sign at the entrance, a short storage period and a register of the system. In this sample the period is one month unless an incident occurs, and the sign must say who is responsible, which many chains copy wrongly from the Netherlands.""",
    },
    {
        "title": "Closing stores and redundancy in Belgium",
        "expert": "Lieve Wouters (fictional)",
        "region": "Belgium",
        "topic": "Employment exit",
        "price": 5,
        "credential": "Employment lawyer in Antwerp for 18 years, handling store closures and collective dismissals for retail chains.",
        "description": "What it costs and how long it takes to close a store or reduce staff in Belgium, and how it differs from the Netherlands.",
        "text": """Ending employment contracts in Belgium needs a notice period or a payment in place of it, and the length depends on seniority. In this sample a shop employee with five years of service has about three months of notice, and this adds up quickly when a whole store closes, so the closure budget must be made before the lease is signed.

When a company with enough staff closes a store, it may need to inform and consult employee representatives first. In this sample a closure that affects a set share of staff in a short period counts as a collective dismissal, with a fixed procedure of information, consultation and notice that takes two to four months before any contract can end.

The lease is the other half of a closure. In this sample the exit points every three years and the six months' notice mean that closing a store in the middle of a period costs the remaining rent, unless the tenant finds a replacement tenant the landlord accepts.

Dismissing someone during illness, pregnancy or union duties carries extra protection. In this sample a store manager on long-term sick leave cannot be treated like others in a closure, and the extra payment for ignoring this is much higher than the notice cost.""",
    },
]

# Sample reviews per pack title: (stars, comment, author). Invented for the demo.
REVIEWS = {
    "The Belgian retail market for foreign chains": [
        (5, "Changed our whole entry plan. Starting in one region saved us a year.", "Partner, strategy consultancy"),
        (4, "Very sharp on Flanders, a bit lighter on Wallonia.", "Manager, advisory firm"),
    ],
    "Shopping streets and store locations in Flanders": [
        (4, "Gave us a realistic rent range per street before we visited a single unit.", "Consultant, retail advisory"),
        (3, "Great on prime streets, thinner on smaller towns.", "Project lead, strategy firm"),
    ],
    "Store leases in Flanders": [
        (5, "Spotted the renewal-window trap in our draft lease on day one.", "Manager, advisory firm"),
        (5, "Clear, practical and fast. Worth every credit.", "Consultant, retail advisory"),
    ],
    "Store leases in Brussels": [
        (5, "Knew exactly which municipal taxes would hit our Brussels unit.", "Partner, strategy consultancy"),
        (4, "Useful, but expensive for a quick question.", "Consultant, retail advisory"),
    ],
    "Store leases in Wallonia": [
        (5, "Honest about weaker city centres and helped us push for a turnover-linked rent.", "Project lead, strategy firm"),
        (4, "Good on retail parks, quick answer.", "Manager, advisory firm"),
    ],
    "Hiring store staff in Belgium": [
        (5, "Our staff budget was 20 percent too low. She told us why in two minutes.", "Manager, advisory firm"),
        (4, "Precise on committees and indexation.", "Consultant, retail advisory"),
    ],
    "Language rules for companies in Belgium": [
        (5, "Saved us from a contract in the wrong language in Brussels.", "Project lead, strategy firm"),
        (4, "Short and to the point.", "Consultant, retail advisory"),
    ],
    "Opening hours and sales periods in Belgium": [
        (4, "Helped us rebuild our promotion calendar for the two sales periods.", "Manager, advisory firm"),
        (5, "Knows exactly what inspectors check.", "Partner, strategy consultancy"),
    ],
    "Setting up a Belgian company and VAT": [
        (5, "Clear order of steps: notary, bank, VAT. Nothing got stuck.", "Project lead, strategy firm"),
        (4, "Practical, a little light on subsidiaries with several shareholders.", "Manager, advisory firm"),
    ],
    "Corporate tax and annual accounts in Belgium": [
        (5, "Explained the transfer-pricing paperwork in plain words.", "Partner, strategy consultancy"),
        (4, "Very reliable on deadlines and fines.", "Consultant, retail advisory"),
    ],
    "Distribution centres and logistics in Belgium": [
        (5, "Convinced the client to keep the Dutch warehouse for the first 25 stores.", "Manager, advisory firm"),
        (4, "Strong on Antwerp and Ghent, less on Wallonia.", "Project lead, strategy firm"),
    ],
    "Payments and online shopping habits in Belgium": [
        (5, "The local card point alone changed our checkout plan.", "Consultant, retail advisory"),
        (4, "Useful and quick.", "Manager, advisory firm"),
    ],
    "Loyalty and marketing in Belgium": [
        (4, "Good feel for what works in Flanders versus Wallonia.", "Partner, strategy consultancy"),
        (4, "The opening-weekend advice was spot on.", "Project lead, strategy firm"),
    ],
    "Store building permits in Flanders": [
        (5, "Told us to make the lease conditional on the permit. It paid off.", "Manager, advisory firm"),
        (4, "Knows the Flemish town councils well.", "Consultant, retail advisory"),
    ],
    "Store building permits in Brussels and Wallonia": [
        (5, "Explained why the commercial permit, not the building permit, decides the date.", "Project lead, strategy firm"),
        (4, "Good, but the answer was long for a simple question.", "Manager, advisory firm"),
    ],
    "Packaging and waste rules for retailers in Belgium": [
        (4, "Caught three items in our range that could not be sold in Brussels.", "Consultant, retail advisory"),
        (4, "Clear and practical on take-back.", "Manager, advisory firm"),
    ],
    "Customer data and privacy for retailers": [
        (5, "Fixed our loyalty consent text in one session.", "Partner, strategy consultancy"),
        (4, "Pragmatic, not alarmist.", "Project lead, strategy firm"),
    ],
    "Closing stores and redundancy in Belgium": [
        (5, "Gave us the real cost of closing one store before we signed the lease.", "Manager, advisory firm"),
        (5, "The collective-dismissal timeline was exactly what the client needed to see.", "Partner, strategy consultancy"),
    ],
    "Starting a small food business in East Flanders": [
        (5, "Realistic numbers, no fluff.", "Food truck owner"),
        (4, "Helped me choose between sole trader and company.", "Starter, catering"),
    ],
    "Food truck permits in Ghent": [
        (5, "Knew the order of the three registrations. Saved me weeks.", "Food truck owner"),
        (4, "Very practical on what to keep in the truck.", "Starter, catering"),
    ],
    "Buying and fitting a food truck": [
        (5, "Stopped me buying a truck that was over the weight limit.", "Starter, catering"),
        (4, "Honest and technical.", "Food truck owner"),
    ],
    "Markets and events around Ghent": [
        (4, "The tip about day pitches at 7:15 worked.", "Food truck owner"),
        (4, "Good on festivals and fees.", "Starter, catering"),
    ],
    "Heat pumps in old houses": [
        (5, "Insulation first, heat pump second. He was right.", "Homeowner, Namur"),
        (4, "Clear on radiators and noise.", "Homeowner, Liège"),
    ],
    "Renovation grants and loans in Wallonia": [
        (5, "Our file would have been refused without the audit date tip.", "Homeowner, Liège"),
        (4, "Very good on documents and deadlines.", "Homeowner, Namur"),
    ],
    "Selling craft beer in Japan": [
        (5, "Understood how importers think. Priced our beer correctly.", "Brewer, Flanders"),
        (4, "Great insight, slow topics need patience.", "Brewer, Wallonia"),
    ],
    "Refrigerated shipping from Antwerp": [
        (4, "Clear costs per pallet and lead times.", "Brewer, Flanders"),
        (5, "Booked the slot before bottling as advised. No problems.", "Brewer, Wallonia"),
    ],
    "Cross-border workers Belgium and the Netherlands": [
        (5, "The day calendar tip made our tax return easy.", "Employee, Antwerp"),
        (4, "Helpful on social security and home working.", "HR manager, Eindhoven"),
    ],
}
