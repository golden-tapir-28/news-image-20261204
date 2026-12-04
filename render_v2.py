#!/usr/bin/env python3
"""Render THE WORLD newspaper front page for Friday 4 December 2026.

Fresh revision edition for make.fun news-image-20261204.
Local render only: reads nothing at runtime, writes entry.png (1024x1024).
Deterministic: fixed fonts, fixed layout, no timestamps, no randomness.
"""
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "entry.png")

W, H = 1024, 1024
MARGIN = 34
GUTTER = 18
COL_W = (W - 2 * MARGIN - GUTTER) // 2
LEFT_X = MARGIN
RIGHT_X = MARGIN + COL_W + GUTTER

BLACK = (0, 0, 0)
RED = (178, 34, 34)
GREY = (90, 90, 90)
RULE = (0, 0, 0)

SERIF_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, int(round(size)))


def wrap(draw, text, fnt, width, max_lines):
    """Wrap text to width, at most max_lines; truncate last line with ellipsis."""
    words = text.split()
    lines = []
    cur = ""
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
            if len(lines) == max_lines:
                break
    if len(lines) < max_lines and cur:
        lines.append(cur)
    if len(lines) > max_lines:
        lines = lines[:max_lines]
    if len(lines) == max_lines:
        # check whether more text remains beyond what fit
        joined = " ".join(lines)
        if len(joined) < len(text):
            last = lines[-1]
            while last and draw.textlength(last + "…", font=fnt) > width:
                last = last.rsplit(" ", 1)[0] if " " in last else last[:-1]
            lines[-1] = last + "…"
    return lines


LEAD = {
    "kicker": "LEAD  —  LATIN AMERICA",
    "headline": "Exiled leader returns as Venezuela eyes vote",
    "body": (
        "Edmundo González Urrutia, 77, returned to Venezuela after 27 months "
        "in Spanish exile, greeted by Nobel laureate María Corina Machado "
        "and crowds chanting “elections now”. The US and EU recognised him as winner "
        "of the 2024 vote; the opposition seeks elections in July 2027."
    ),
}

REGIONS = [
    ("NORTH AMERICA", [
        ("Tech giants warn AI could crack encryption",
         "OpenAI, Anthropic, Google, Microsoft, Apple and Cloudflare jointly urged faster upgrades to encryption, warning AI advances threaten today's systems. The White House, the NSA and CISA issued the same warning."),
        ("Bitcoin slides to two-year low",
         "Bitcoin fell as much as 14% to about $52,859, its lowest since August 2024, as about $200bn was wiped off crypto markets and liquidations topped $2.6bn. Ether fell to about $1,520."),
        ("Senate grills Nvidia chief over China chips",
         "Nvidia CEO Jensen Huang faced Senate Banking Committee questions over suspected espionage and whether advanced chips were diverted to China. He told senators AI chips were smuggled into China."),
        ("Senate passes Epstein files bill",
         "The Republican-controlled Senate unanimously passed a bill forcing the Justice Department to release more Jeffrey Epstein records. It now goes to President Trump."),
        ("Carney drops 2030 climate target",
         "Canadian Prime Minister Mark Carney abandoned the 2030 climate target as his major projects bill advanced, a major shift in Canada's climate policy."),
    ]),
    ("LATIN AMERICA", [
        ("Brazil, Venezuela open talks on $2bn debt",
         "Foreign ministers Mauro Vieira and Oliver Blanco signed a declaration opening talks on nearly $2bn of debt tied to BNDES loans, alongside wider energy and trade cooperation."),
        ("Mexico charges ex-prosecutor with treason",
         "Mexican prosecutors charged a former prosecutor with treason for letting US agents join a raid on a suspected drugs lab in April without authorisation, the BBC reported."),
        ("Mercosur leaders meet in Montevideo",
         "Javier Milei assumes Mercosur's presidency at the Montevideo summit, the first regional meeting with Lula since relations soured. The EU-Mercosur trade deal tops the agenda."),
        ("Mexico in talks with Russia over recruits",
         "President Claudia Sheinbaum said Mexico is in contact with Russia's embassy after reports that more than 80 Mexicans were recruited via fake job ads to fight in Ukraine."),
        ("Brazil GDP contracts 0.4% in third quarter",
         "Brazil's economy shrank for the first time in five years, official figures showed, a blow to President Lula as he seeks to reassure markets after re-election."),
    ]),
    ("EUROPE", [
        ("Russian strikes kill 24 across Ukraine",
         "Russian drone and missile strikes killed at least 24 people across Ukraine, 10 in the Kyiv area, and damaged the German embassy. A shopping centre in Kyiv was hit, killing four."),
        ("EU approves record 8bn euro payment to Kyiv",
         "The EU approved its largest-ever disbursement to Ukraine, 8 billion euros, after Kyiv completed more than 20 reform steps. Ministers also discussed new sanctions and a ceasefire push."),
        ("Rubio: Russia 'not serious' about peace deal",
         "US Secretary of State Marco Rubio told NATO counterparts Russia is not serious about negotiating an end to its war in Ukraine, sources told Reuters. He also warned the war risks spreading."),
        ("EU states agree to slash Russian tourist visas",
         "EU interior ministers backed a commitment to cut visas for Russian tourists, athletes and sports teams to the minimum, citing hybrid attacks across the bloc."),
        ("Berlin summons envoy, pledges missiles",
         "Germany summoned Russia's ambassador and pledged more IRIS-T SLM air defence missiles to Ukraine after a drone strike damaged its Kyiv embassy."),
    ]),
    ("MIDDLE EAST", [
        ("Iran vows to break US oil blockade",
         "Iranian leaders vowed to break the US naval blockade on Iranian oil exports in the Strait of Hormuz, as Tehran braces for unrest ahead of the anniversary of January's anti-regime protests."),
        ("Gaza peacekeepers to deploy within 60 days",
         "The US general heading a multinational peacekeeping force backed by President Trump's Board of Peace said it would deploy 20,000 personnel within 60 days."),
        ("Rain floods 20,000 tents in Gaza",
         "Heavy winter rain flooded more than 20,000 tents housing displaced Gazans, Hamas said, as storms battered makeshift camps and damaged shelters across the Strip."),
        ("Netanyahu's coalition wobbles as MPs defect",
         "Six MPs defected from Naftali Bennett's party to enter talks with Gadi Eisenkot, deepening Prime Minister Benjamin Netanyahu's political uncertainty."),
        ("Pakistan to host US-Iran talks",
         "Pakistan is preparing to host a new round of high-stakes negotiations between the United States and Iran, though uncertainty over Tehran's participation clouds the plan."),
    ]),
    ("AFRICA", [
        ("UN chief condemns drone strike on aid site",
         "UN chief António Guterres condemned a drone strike on a building housing UN staff and aid workers in Nyala, South Darfur, in Sudan's widening war."),
        ("UAE quits Sudan peace Quartet",
         "The UAE quit the Quartet seeking to end Sudan's war, citing differences over the approach to peace. The US, Saudi Arabia and Egypt remain in the group."),
        ("UN warns 19 million Sudanese face hunger",
         "Guterres warned 19 million Sudanese face hunger as famine signs flash red in Sudan, South Sudan and Somalia, urging urgent action to prevent famine."),
        ("Kenya begins commercial oil production",
         "Kenya began commercial oil production after nearly 15 years, with initial output of 20,000 barrels a day aimed at diversifying exports."),
        ("Dangote refinery raises $2.05bn in record IPO",
         "Nigeria's Dangote Petroleum Refinery raised 2.798 trillion naira ($2.05 billion) in its IPO — Africa's biggest share sale to date — with demand exceeding the offer by 172%."),
    ]),
    ("SOUTH ASIA", [
        ("India passes landmark delimitation package",
         "India's parliament passed bills expanding the Lok Sabha from 543 to 850 seats and reserving a third of seats for women. The Rajya Sabha approved the amendment 177-65."),
        ("ADB approves $350m education package",
         "The Asian Development Bank approved a $350 million package to support modern, inclusive and quality education for students in Bangladesh."),
        ("Nepal flood toll rises to 5,379",
         "Nepal's government declared nearly 4,000 people missing from August's devastating floods as dead, bringing the official toll to 5,379 and letting families obtain death certificates."),
        ("SpiceJet halts all flights amid cash crisis",
         "India's DGCA restricted SpiceJet flights as financial woes deepened, stranding passengers and leaving operations uncertain."),
        ("Bangladesh enters nuclear energy era",
         "Bangladesh began nuclear fuel loading at the Rooppur Nuclear Power Plant, a historic first for the country's energy sector."),
    ]),
    ("EAST ASIA & PACIFIC", [
        ("Kim ends China visit after meeting Xi",
         "North Korean leader Kim Jong Un concluded his state visit to China after meeting President Xi Jinping. Analysts say the talks give Pyongyang greater leverage."),
        ("Japan scrambles jets as Chinese bomber nears",
         "Japan scrambled fighter jets after a Chinese H-6 bomber and two Y-9 reconnaissance aircraft flew over the East China Sea near Okinawa. Tokyo rejected Beijing's claims of provocation."),
        ("Japan, Philippines, Australia deepen defence ties",
         "Japan, the Philippines and Australia held their first virtual trilateral defence ministerial, reaffirming cooperation as Tokyo prepares to supply Manila with radar."),
        ("Strongest El Niño on record set to peak",
         "The strongest El Niño on record is set to peak in December-January, the UN warned, raising the risk of extreme weather across the Pacific and beyond."),
        ("Five-nation naval drill opens in Subic Bay",
         "Naval forces from the Philippines, Japan, the US, Canada and the UK began the multinational Sama-Sama exercise in Subic Bay, with Japan's participation running until Dec 4."),
    ]),
]

BRIEFS = [
    "Kyiv declares Dec 4 a day of mourning for strike victims.",
    "Serbia's ruling party to boycott Dec 27 presidential vote.",
    "China extends visa-free entry for 49 nations to end of 2028.",
    "Japan's lower house votes to cut seats from 465 to 434.",
    "South Korea unveils 103.6 trillion won railway plan to 2035.",
    "Gukesh draws Game 7 of world chess final.",
    "Hasina withholds return date, citing sabotage fears.",
    "Sheinbaum tops LatAm approval ratings at 63.8%.",
    "Denmark to sign nuclear pact with France.",
    "NYC to ban fast e-bikes after fatal crashes.",
    "Woolworths misled shoppers with fake discounts, court rules.",
]

FOOTER_SOURCES = "Sources:  Reuters  |  BBC  |  AFP  |  USA Today  |  Dow Jones  |  The Guardian  |  ANI"
FOOTER_EDITION = "THE WORLD  -  Friday 4 December 2026  -  news-image-20261204"


def measure_column(draw, regions, briefs, h_size, b_size, gap, header_h):
    """Return total height of a column of regions (and brief box if given)."""
    hf = font(SERIF_BOLD, h_size)
    bf = font(SANS, b_size)
    h_lead = h_size + 2
    b_lead = b_size + 1.5
    total = 0
    for idx, (_name, stories) in enumerate(regions):
        total += header_h
        for headline, body in stories:
            hl = wrap(draw, headline, hf, COL_W, 2)
            bl = wrap(draw, body, bf, COL_W, 2)
            total += len(hl) * h_lead + len(bl) * b_lead + gap
        total -= gap  # no gap after last story of a region
        if idx < len(regions) - 1:
            total += 2    # space between regions
    if briefs is not None:
        bf2 = font(SANS, 9.5)
        total += header_h
        for item in briefs:
            lines = wrap(draw, item, bf2, COL_W - 14, 1)
            total += len(lines) * 12 + 1
    return total


def draw_column(draw, x, y_top, regions, briefs, h_size, b_size, gap, header_h):
    hf = font(SERIF_BOLD, h_size)
    bf = font(SANS, b_size)
    h_lead = h_size + 2
    b_lead = b_size + 1.5
    y = y_top
    for idx, (name, stories) in enumerate(regions):
        rf = font(SANS_BOLD, 12)
        draw.text((x, y), name, font=rf, fill=RED)
        y += 13
        draw.line([(x, y), (x + COL_W, y)], fill=RULE, width=1)
        y += 3
        for headline, body in stories:
            hl = wrap(draw, headline, hf, COL_W, 2)
            for line in hl:
                draw.text((x, y), line, font=hf, fill=BLACK)
                y += h_lead
            bl = wrap(draw, body, bf, COL_W, 2)
            for line in bl:
                draw.text((x, y), line, font=bf, fill=BLACK)
                y += b_lead
            y += gap
        y -= gap
        if idx < len(regions) - 1:
            y += 2
    if briefs is not None:
        rf = font(SANS_BOLD, 12)
        draw.text((x, y), "IN BRIEF", font=rf, fill=RED)
        y += 13
        draw.line([(x, y), (x + COL_W, y)], fill=RULE, width=1)
        y += 3
        bf2 = font(SANS, 9.5)
        for item in briefs:
            lines = wrap(draw, item, bf2, COL_W - 14, 1)
            draw.text((x + 10, y), "•", font=bf2, fill=BLACK)
            for line in lines:
                draw.text((x + 14, y), line, font=bf2, fill=BLACK)
                y += 12
            y += 1
    return y


def render():
    img = Image.new("RGB", (W, H), "white")
    draw = ImageDraw.Draw(img)

    # Masthead
    mast = font(SERIF_BOLD, 76)
    title = "THE WORLD"
    tw = draw.textlength(title, font=mast)
    draw.text(((W - tw) / 2, 12), title, font=mast, fill=BLACK)
    draw.line([(MARGIN, 98), (W - MARGIN, 98)], fill=RULE, width=2)
    df = font(SANS, 12.5)
    dateline = "FRIDAY 4 DECEMBER 2026    |    35 VERIFIED STORIES FROM SEVEN REGIONS"
    tw = draw.textlength(dateline, font=df)
    draw.text(((W - tw) / 2, 104), dateline, font=df, fill=BLACK)
    draw.line([(MARGIN, 122), (W - MARGIN, 122)], fill=RULE, width=1)

    # Lead
    y = 130
    kf = font(SANS_BOLD, 12)
    draw.text((MARGIN, y), LEAD["kicker"], font=kf, fill=RED)
    y += 16
    lh = font(SERIF_BOLD, 27)
    for line in wrap(draw, LEAD["headline"], lh, W - 2 * MARGIN, 2):
        draw.text((MARGIN, y), line, font=lh, fill=BLACK)
        y += 31
    lb = font(SANS, 12)
    for line in wrap(draw, LEAD["body"], lb, W - 2 * MARGIN, 3):
        draw.text((MARGIN, y), line, font=lb, fill=BLACK)
        y += 15
    y += 5
    draw.line([(MARGIN, y), (W - MARGIN, y)], fill=RULE, width=1)
    col_top = y + 8

    # Fit loop: pick the largest type sizes that fit both columns.
    footer_top = 992
    avail = footer_top - col_top
    left_regions = REGIONS[:4]
    right_regions = REGIONS[4:]
    combos = [(12, 9.5), (11.5, 9), (11, 8.5), (10.5, 8)]
    chosen = None
    for h_size, b_size in combos:
        lh_h = measure_column(draw, left_regions, None, h_size, b_size, 1, 16)
        rh_h = measure_column(draw, right_regions, BRIEFS, h_size, b_size, 1, 16)
        if max(lh_h, rh_h) <= avail:
            chosen = (h_size, b_size, lh_h, rh_h)
            break
    if chosen is None:
        h_size, b_size = combos[-1]
        lh_h = measure_column(draw, left_regions, None, h_size, b_size, 1, 16)
        rh_h = measure_column(draw, right_regions, BRIEFS, h_size, b_size, 1, 16)
        chosen = (h_size, b_size, lh_h, rh_h)
    h_size, b_size, lh_h, rh_h = chosen
    print("chosen headline/body sizes:", h_size, b_size,
          "left_h", round(lh_h), "right_h", round(rh_h), "avail", avail)

    draw_column(draw, LEFT_X, col_top, left_regions, None, h_size, b_size, 1, 16)
    draw_column(draw, RIGHT_X, col_top, right_regions, BRIEFS, h_size, b_size, 1, 16)

    # Footer
    ff = font(SANS, 9.5)
    tw = draw.textlength(FOOTER_SOURCES, font=ff)
    draw.text(((W - tw) / 2, 998), FOOTER_SOURCES, font=ff, fill=GREY)
    tw = draw.textlength(FOOTER_EDITION, font=ff)
    draw.text(((W - tw) / 2, 1011), FOOTER_EDITION, font=ff, fill=GREY)

    img.save(OUT, format="PNG")
    print("wrote", OUT)


if __name__ == "__main__":
    render()
