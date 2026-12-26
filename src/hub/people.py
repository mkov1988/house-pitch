"""Step lists for the four per-person pages. Plain HTML strings; build_hub.py lays them out."""


def step(id, title, meta, body, say=None, done=None):
    return dict(id=id, title=title, meta=meta, body=body, say=say, done=done)


RULES_LOAN = """
<div class="warn">
<b>One favor until you have the keys:</b> no new credit cards, no car loan, no co-signing for anyone,
no big cash deposits, and no job change without calling the loan officer first.
The bank checks everything again in the last week, and any one of these can sink the loan.
</div>
"""


def loan_trio(key, pays, has_lease):
    """Steps for Mom, Brother and Sister. They share most of them."""
    s = []

    s.append(step(
        'agree', 'Sit down with the family agreement', 'About an hour · Everyone together',
        """<p>Before anyone calls a bank or an agent, all of you answer the questions on
        <a href="agreement.html">the family agreement page</a>: whose names go on the house, who pays what,
        and what happens if someone moves out.</p>
        <p>At the same sitting, pick your <b>point person</b>: the one who takes the agent's and the loan
        officer's calls and keeps the dates. It works best when it is someone who will live in the house.</p>
        <p>This is step one because every later step gets easier once these are settled.</p>""",
        done='Every question has an answer or says “ask the attorney”, and you know who the point person is.'))

    s.append(step(
        'credit', 'Check your credit reports', 'About 30 minutes · On your own',
        """<p>This one sounds scarier than it is. Go to <a href="https://www.annualcreditreport.com/">annualcreditreport.com</a>. It is the official
        free site, so don't pay anyone for this. Pull your report from all three companies:
        Equifax, Experian and TransUnion.</p>
        <ul>
        <li>Look for accounts that aren't yours and late payments you didn't make. Each report says how to dispute a mistake.</li>
        <li>If you ever froze your credit, find out how to unfreeze it. The bank can't check a frozen report.</li>
        </ul>""",
        done='You have read all three reports and written down anything that looks wrong.'))

    landlord_line = ("<li>Your landlord's name and phone number. The bank may check that you pay rent on time.</li>"
                     if has_lease else
                     "<li>You don't pay rent today, so the bank may ask for a short signed note from Mom saying you live with her rent-free.</li>")
    s.append(step(
        'folder', 'Build your loan folder', 'About an hour · On your own',
        f"""<p>The bank will ask for all of this. Having it ready makes you look organized, and banks love organized.</p>
        <ul>
        <li>Your W-2 forms for the last two years (and full tax returns if you have side income or work for yourself)</li>
        <li>Your pay stubs for the last 30 days</li>
        <li>Your bank statements for the last two months: every page, every account</li>
        <li>A photo of your driver's license</li>
        <li>Your employer's name, address and phone number, and the date you started</li>
        {landlord_line}
        </ul>
        <p>A paper folder or a folder of photos on your phone both work. The loan officer will ask for more later.
        Answer within a day every time.</p>""",
        done='Everything on the list is in one place.'))

    if has_lease:
        s.append(step(
            'lease', 'Find your lease and read three things', 'About 20 minutes · On your own',
            """<p>Can't find it? Ask the rental office for a copy. Then find and write down:</p>
            <ol>
            <li><b>The end date.</b></li>
            <li><b>The notice rule:</b> how many days ahead you must say you're leaving, and how (letter, email, a form).</li>
            <li><b>The cost to leave early,</b> and whether the lease turns month-to-month when it ends.</li>
            </ol>
            <p>If you are already month-to-month, Ohio law lets you end it with written notice at least
            30 days before your rent due date.</p>""",
            done='Those three answers are written on the family dates sheet.'))

        s.append(step(
            'landlord', 'Call your landlord to ask, not to give notice', 'About 10 minutes · On your own',
            """<p>You are only collecting facts. Do <b>not</b> give notice on this call.
            Afterwards, ask them to confirm what they said by email, so you have it in writing.</p>""",
            say="""Hi, this is [your name] in [your unit]. I'm not giving notice today. I may be buying a house
            in the next few months and I'm planning ahead. Three questions. When my lease ends, can I go
            month-to-month, and what would the rent be? If I had to leave before the lease ends, what would
            that cost me? And how do you want notice: a letter, an email or a form?""",
            done='You have the answers in writing. An email from the landlord counts.'))

    s.append(step(
        'preapproval', 'Get pre-approved, the three of you together', 'One to two weeks · Mom, Brother and Sister',
        """<p>A <b>pre-approval</b> is a letter from a lender saying how much it will lend you, after it has checked
        your income and your credit. Sellers won't take an offer seriously without one.</p>
        <ul>
        <li>Contact two or three lenders in the same two weeks. Try a local bank or credit union plus one mortgage company.
        Credit checks for a mortgage that happen close together count as one on your score.</li>
        <li>Ask each one for a pre-approval letter and a written estimate of the rate, the fees and the cash you need at closing.</li>
        <li>Pick the one that explains things clearly at a fair price. The person who handles your loan there is your
        <b>loan officer</b>.</li>
        </ul>""",
        say="""Hi. Three of us want to buy a house together and all live in it: a parent and two adult children.
        All three of us would be on the loan. More than half the price is coming from a family member selling
        their house, and they will live there too. We're looking at houses around $500,000. What do you need
        from us for a pre-approval, and how do you want the money from that house sale documented?""",
        done='You hold a pre-approval letter and have picked your loan officer.'))

    s.append(step(
        'agent', 'Help pick the agent', 'One week · Everyone',
        """<p>Use <a href="agent.html">the Pick an agent page</a>. My pick and a runner-up are at the top, and the choice is yours:
        three agents, the same ten questions, one scorecard.
        One agent should handle both the sale of Grandma and Grandpa's house and the purchase of the new one.</p>
        <p>Your agent will ask you to sign a <b>buyer agreement</b> before touring homes. It says what the agent
        gets paid and for how long you are tied to them. Read the length and how to cancel before you sign.</p>""",
        done='The family has picked one agent and signed with them.'))

    s.append(step(
        'tour', 'Tour houses with the must-have list', 'A few weekends · Everyone who can come',
        """<p>This is the fun part. Kitchens are charming and they know it, so check these first, every time:</p>
        <ul>
        <li>A bedroom and a full bathroom on the first floor, for Grandma and Grandpa</li>
        <li>A second bathroom on the first floor for everyone else (a half bathroom is fine)</li>
        <li>Three bedrooms upstairs</li>
        <li>Two full bathrooms upstairs</li>
        <li>A way into the house without stairs, or a spot where a ramp could go</li>
        <li>A price that fits. <a href="slides/#15">The calculator</a> tells you the ceiling.</li>
        </ul>
        <p>Take a video in every house. After three tours they blur together.</p>""",
        done='The family agrees on one house.'))

    s.append(step(
        'offer', 'Make the offer', 'A day or two · All three of you sign',
        """<p>Your agent writes it. Know these three things before you sign:</p>
        <ul>
        <li><b>Earnest money:</b> a deposit that shows you are serious. It counts toward the price.
        You can lose it if you back out for a reason the contract doesn't allow.</li>
        <li><b>Contingencies:</b> the allowed reasons to back out. Yours should include the inspection,
        the loan, and the sale of Grandma and Grandpa's house if that hasn't closed yet.</li>
        <li><b>The dates:</b> the closing date and the day you get the keys. They are not always the same day.</li>
        </ul>""",
        done='The seller has signed too. You are “under contract”.'))

    s.append(step(
        'contract', 'Get through the contract weeks', 'About 30 to 45 days · Everyone',
        """<ul>
        <li><b>Inspection:</b> you hire an inspector to look for problems. Go to it. Ask questions.</li>
        <li><b>Appraisal:</b> the bank sends someone to confirm the house is worth the price.</li>
        <li><b>Paperwork:</b> the loan officer will ask for more documents. Answer the same day.</li>
        <li><b>Insurance:</b> get two or three quotes for homeowner's insurance. The bank needs proof before closing.</li>
        </ul>
        <p>You are waiting for three words from the lender: <b>clear to close</b>. That means the loan is fully approved.</p>
        <p>These weeks feel slow. That is normal. Slow means the paperwork is working.</p>""",
        done='The lender says “clear to close”.'))

    if has_lease:
        s.append(step(
            'notice', 'Give your landlord notice at the right moment', '10 minutes · On your own',
            """<p>Timing matters more than anything else on this page.</p>
            <ul>
            <li><b>Safest:</b> give notice after “clear to close”. You may pay an extra month of rent. That is the price of
            never being stuck without a home.</li>
            <li><b>Cheaper, a little riskier:</b> give notice once the inspection and the appraisal are both done.</li>
            <li><b>Never:</b> before there is a signed contract on the new house.</li>
            </ul>
            <p>Give it in writing, the way your lease says, and keep proof: a photo, the sent email or a mail receipt.
            Put your new address in it. Ohio gives the landlord 30 days after you move out and hand back the keys
            to return your deposit or list what was taken out, and they need your new address in writing to send it.</p>""",
            say="""[Today's date]. To [landlord's name]: This is my written notice that I will move out of
            [your address and unit] on [move-out date]. Please send my security deposit, and a list of any
            deductions, to my new address: [new address]. Thank you. [Your name, signature and phone number]""",
            done='The notice is delivered and you have proof.'))

    s.append(step(
        'closing', 'Closing day', 'About an hour · All three of you',
        """<p><b>Closing</b> is when you sign the loan and the house becomes yours. You will sign your name more times than seems reasonable. That is normal too.</p>
        <ul>
        <li>Walk through the house one last time before you sign. Make sure it is how you agreed.</li>
        <li>Bring your driver's license.</li>
        <li>The <b>title company</b> is the neutral office that handles the paperwork and the money. It tells you the
        exact amount to bring and how.</li>
        </ul>
        <div class="warn"><b>Wire fraud is real.</b> If an email or text gives you instructions for sending money, or
        changes them, stop. Call the title company at a phone number you looked up yourself and confirm before
        sending a dollar.</div>""",
        done='You have keys.'))

    if has_lease:
        s.append(step(
            'moveout', 'Move out clean and get your deposit back', 'A weekend · On your own, with help',
            """<ul>
            <li>Clean the apartment, then take a video of every room.</li>
            <li>Hand back every key and ask for a receipt.</li>
            <li>Make sure the landlord has your new address in writing.</li>
            </ul>""",
            done='Your deposit, or a written list of deductions, has arrived.'))

    s.append(step(
        'after', 'Set up your monthly payment', '15 minutes · On your own',
        f"""<p>Set an automatic transfer of <b>{pays} a month</b> into the house account, on the day the family
        agreed. Automatic means nobody has to chase anybody.</p>
        <p>Then change your address: the post office, your job, your bank, the BMV, your insurance and your
        voter registration.</p>""",
        done='Your first automatic transfer has gone through.'))
    return s


GRANDPARENTS = [
    step('attorney', 'See an elder-law attorney', 'One visit, about an hour · Bring someone from the family',
         """<p>An <b>elder-law attorney</b> is a lawyer who works on money, housing and care questions for older people.
         This visit comes first, before the house is listed and before any money moves. It is there to protect the two of you.</p>
         <p><b>Why:</b> the money from your house is going into a house you will share. How that is written down decides
         who owns what. It can also decide whether Medicaid, the government program that helps pay for nursing-home
         care, would help you later. Medicaid looks back five years at gifts.</p>
         <p><b>Bring:</b> your photo IDs, your deed or last property tax bill, a list of what you own and what comes in
         each month, and your wills and powers of attorney if you have them.</p>
         <p><b>Ask:</b></p>
         <ul>
         <li>Should our names be on the deed of the new house? In what form?</li>
         <li>Is our money buying a share of the house, or is it a gift, or a loan? Which is best for us?</li>
         <li>What happens to our share if one of us moves to a care home, or dies?</li>
         <li>Do our wills and powers of attorney need to change?</li>
         <li>Will we owe any tax on selling our house?</li>
         <li>Can you write up the agreement between all of us for the new house?</li>
         </ul>
         <p><b>Find one:</b> the <a href="https://www.naela.org/">National Academy of Elder Law Attorneys</a> has a search.
         <a href="https://proseniors.org/">Pro Seniors</a> gives free legal help to Ohioans 60 and older.</p>""",
         say="""Hello. We plan to sell our house and put the money into a house we will share with our family.
         We would like a meeting to set that up the right way. What does a first meeting cost,
         and what should we bring?""",
         done='The attorney has told you how the new house should be owned, and what papers you need.'),

    step('papers', 'Put your house papers in one folder', 'An afternoon · With help',
         """<ul>
         <li>Your deed. Can't find it? The county recorder's office has a copy.</li>
         <li>Your latest property tax bill</li>
         <li>A statement for any loan on the house, if you still owe anything</li>
         <li>Your homeowner's insurance page</li>
         <li>A list of the big things you replaced and the year: roof, furnace, air conditioner, water heater, windows</li>
         <li>Spare keys and garage door openers</li>
         </ul>""",
         done='The folder exists, and someone else in the family knows where it is.'),

    step('agents', 'Meet three agents at your house', 'Three visits, about an hour each · The family runs them',
         """<p>The family asks the questions from <a href="agent.html">the Pick an agent page</a>, where I have suggested who to invite first. Your part is easy:
         walk each agent through the house, tell them what you have fixed, and listen to the price they suggest.</p>
         <div class="warn"><b>Don't sign anything at a first visit.</b> A good agent will wait a few days.</div>""",
         done='The family has picked one agent.'),

    step('listing', 'Sign with the agent and fill out the state form', 'About an hour · With your agent',
         """<p>The <b>listing agreement</b> is the contract that hires the agent to sell your house. Before you sign, check:</p>
         <ul>
         <li>the asking price</li>
         <li>how many months the contract lasts, and how to end it early</li>
         <li>what the agent is paid</li>
         </ul>
         <p>Ohio also asks sellers to fill out a <b>disclosure form</b>: a list of anything you know is wrong with the house.
         Answer honestly. Your agent gives you the form.</p>""",
         done='The contract is signed and you know the day the sign goes up.'),

    step('ready', 'Get the house ready for photos', 'Two to four weeks · The family does the lifting',
         """<p>The family does the lifting. Your job is to point. Your agent will give you a short list, and it usually comes down to this:</p>
         <ul>
         <li>Clear the counters, the closets and the garage</li>
         <li>Fix the small things: drips, loose handles, burnt-out bulbs</li>
         <li>Clean everything, and open the curtains</li>
         </ul>
         <p>Start packing what you won't need for two months. It makes the house look bigger, and it is the first
         part of moving. Your new home is a bedroom, a bathroom and shared rooms, so now is the time to decide
         what comes with you.</p>""",
         done='Your agent says the house is ready for photos.'),

    step('needs', 'Tell the family what your new rooms need', '30 minutes · With whoever is touring houses',
         """<p>The family is looking for a house with a bedroom and a full bathroom for you on the first floor.
         Tell them what matters to you, so they check it in every house:</p>
         <ul>
         <li>A way in without stairs, or a place where a ramp could go</li>
         <li>Doorways wide enough for a walker</li>
         <li>A shower you can walk into, with room for a seat and grab bars</li>
         <li>Good light, and laundry on the first floor</li>
         </ul>
         <p>Pick which of these must be done before moving day. Anything else can be added later.</p>""",
         done='The family has your list in writing.'),

    step('showings', 'Showings', 'A few weeks · You and your agent',
         """<p>Buyers will come to see the house. Your agent schedules every visit and tells you ahead of time.</p>
         <ul>
         <li>Leave for an hour during each one. Have a standing coffee plan.</li>
         <li>Lock away medicine, jewelry and any paper with an account number on it.</li>
         </ul>""",
         done='A buyer has made an offer.'),

    step('offer', 'Say yes to an offer', 'A few days · With your agent',
         """<p>Your agent explains each offer: the price, how the buyer is paying, the closing date,
         and anything they want fixed.</p>
         <p><b>Ask about a rent-back.</b> That means you sell the house and then stay in it for a few weeks as the
         buyer's tenant. It lets you move once, straight into the new house.</p>
         <p>After you say yes, the buyer's inspector visits and their bank sends an appraiser.
         You may be asked to fix something or take a little off the price. Your agent will advise you.</p>""",
         done='Both sides have signed and you have a closing date.'),

    step('closing', 'Closing day', 'About an hour · Bring someone from the family',
         """<p><b>Closing</b> is the meeting where you sign the house over and get paid. Bring your photo IDs.</p>
         <p>The <b>title company</b> is the neutral office that handles the paperwork and the money. It pays off
         anything you still owe on the house, pays the agents, and sends the rest toward the new house,
         the way your attorney set it up.</p>
         <div class="warn"><b>Never send money or change payment instructions because of an email or a text.</b>
         Call the title company at a phone number you looked up yourself.</div>""",
         done='The papers are signed.'),

    step('move', 'Moving day', 'One day · The family and the movers',
         """<p>Your rooms get set up first: the bed, your chair, the TV, your bathroom things and your medicine.
         Put night lights in the bedroom, the bathroom and the hall between them.</p>
         <p>Then sit down. You sold a house. You have earned the chair.</p>""",
         done='You have slept in your new bedroom.'),

    step('after', 'The week after', 'A few phone calls · With help',
         """<p>Change your address with:</p>
         <ul>
         <li>Social Security, at <a href="https://www.ssa.gov/">ssa.gov</a> or 1-800-772-1213. This updates Medicare too.</li>
         <li>Your pharmacy and your doctors</li>
         <li>Your bank and your insurance</li>
         <li>The post office, the BMV and your voter registration</li>
         </ul>
         <p>Ask your attorney two last things: whether your wills need updating, and whether you can get the
         <b>homestead exemption</b>, a property-tax discount for homeowners 65 and older with lower incomes.</p>""",
         done='Your mail is arriving at the new house.'),
]
