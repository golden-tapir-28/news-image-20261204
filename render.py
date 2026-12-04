#!/usr/bin/env python3
"""Render THE WORLD - Friday 4 December 2026 (news-image-20261204).

Deterministic 1024x1024 newspaper front page, rendered locally with Pillow.
No network, no timestamps, no randomness: the same input always produces
the same PNG bytes.
"""
import textwrap

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = "entry.png"

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

INK = (15, 15, 15)
GREY = (90, 90, 90)
RULE = (40, 40, 40)
ACCENT = (140, 20, 20)

LEAD_HEAD = "Bitcoin crashes to two-year low as US warns AI threatens encryption"
LEAD_BODY = (
    "Bitcoin slid as much as 14% to about $52,859, its lowest since August 2024, "
    "after the White House, the NSA and CISA warned that AI discoveries threaten "
    "today's encryption. About $200bn was wiped off crypto markets and liquidations "
    "topped $2.6bn, while Ether fell to about $1,520."
)

# (region, [(title, summary), ...]) - 5 stories per region, 35 total.
REGIONS = [
    ("NORTH AMERICA", [
        ("Senate passes Epstein files bill unanimously",
         "The Republican-controlled Senate unanimously passed a bill forcing the Justice Department to release more Jeffrey Epstein records. It now goes to President Trump."),
        ("Senators grill Nvidia chief over chips reaching China",
         "Nvidia CEO Jensen Huang faced a bipartisan grilling over advanced chips diverted to China. The committee voted to subpoena Commerce Secretary Howard Lutnick."),
        ("Shutdown deal in sight as funding deadline nears",
         "Senators voiced optimism over a funding deal to avert a partial shutdown when money expires on Dec 11. The deal may also restrict President Trump's war on Iran."),
        ("Trump defends Huang, attacks Warren on social media",
         "President Trump lashed out at Democratic senators on Truth Social, calling the Nvidia chief the 'Babe Ruth' of chips and saying he must be allowed to keep working."),
        ("Fort Hood gunman asks top court to halt execution",
         "The Fort Hood shooter filed a last-minute appeal to the US Supreme Court seeking to stop his execution by firing squad, days after the method was set to be used."),
    ]),
    ("LATIN AMERICA", [
        ("Bolsonaro's son flees Brazil for the US",
         "Senator Flavio Bolsonaro, the defeated presidential candidate, has left Brazil for the US after his passport was cancelled, US officials said. His father Jair lost Sunday's vote to Lula."),
        ("Machado returns to Venezuela after exile",
         "Opposition leader and Nobel laureate Maria Corina Machado returned to Venezuela after nearly a year in exile, announcing 'I am here. With you.'"),
        ("Brazil, Venezuela open talks on $2bn debt",
         "Brazil and Venezuela opened talks on a debt of nearly $2 billion tied to BNDES loans. Foreign ministers Mauro Vieira and Oliver Blanco signed a joint declaration in Brasilia."),
        ("Mexico charges ex-prosecutor with treason",
         "Mexican prosecutors charged a former state prosecutor with treason for letting US agents join a raid on a suspected drugs lab in April without authorisation, the BBC reported."),
        ("Mercosur leaders meet in Montevideo",
         "Uruguay hosts a regional Mercosur summit on Friday as the bloc's foreign ministers meet at its Montevideo headquarters, with trade and regional integration on the agenda."),
    ]),
    ("EUROPE", [
        ("Russian strikes kill 24 across Ukraine",
         "Russian drone and missile strikes killed at least 24 people across Ukraine, 10 in the Kyiv area, and damaged the German embassy and the National Opera."),
        ("EU approves record 8bn euro payment to Kyiv",
         "The EU approved its largest-ever payment to Ukraine, 8 billion euros, after Kyiv completed more than 20 reform steps. Ministers also discussed new sanctions and a ceasefire push."),
        ("EU states agree to slash Russian tourist visas",
         "EU interior ministers backed a commitment to cut visas for Russian tourists, athletes and sports teams 'to the minimum', citing hybrid attacks across the bloc."),
        ("Rubio: Russia 'not serious' about peace deal",
         "US Secretary of State Marco Rubio told NATO counterparts that Russia has not been serious about negotiating a settlement in Ukraine, sources said."),
        ("Denmark to sign nuclear pact with France",
         "Denmark said it intends to sign a nuclear deterrence agreement with France, citing 'a world full of uncertainties', as European allies deepen defence cooperation."),
    ]),
    ("MIDDLE EAST", [
        ("Houthi missile debris hits central Riyadh",
         "Saudi Arabia said Yemen's Houthis targeted Riyadh, with debris from an intercepted missile striking an office building - the first attack to hit the city centre in the war."),
        ("Gaza peacekeepers to deploy within 60 days",
         "The US general heading a multinational peacekeeping force backed by President Trump's Board of Peace said up to 500 personnel would deploy to Gaza within 60 days."),
        ("Rain floods 20,000 tents in Gaza",
         "Heavy winter rain flooded more than 20,000 tents housing displaced Gazans, Hamas said, as storms battered makeshift camps and damaged shelters across the Strip."),
        ("Eisenkot rescues his coalition bid in Israel",
         "Gadi Eisenkot, vying to replace Benjamin Netanyahu as prime minister, rescued his bid to form a government by rallying lawmakers from an ally who tried to torpedo it."),
        ("Jerusalem kaak bread joins UNESCO list",
         "Jerusalem's staple kaak bread has entered UNESCO's heritage list, recognising the sesame-topped ring bread sold by street vendors across the Old City."),
    ]),
    ("AFRICA", [
        ("UN chief condemns strike on aid site in Sudan",
         "UN chief Antonio Guterres condemned a drone strike on a building housing UN staff and aid workers in Nyala, South Darfur, in Sudan's widening war."),
        ("UAE quits Sudan peace Quartet",
         "The UAE withdrew from the four-nation Quartet seeking to end Sudan's war, citing differences over the approach to peace. The US, Saudi Arabia and Egypt remain in the group."),
        ("UN seeks $2.8bn to fight hunger in Africa",
         "UN chief Antonio Guterres appealed for $2.8 billion to tackle the growing risk of famine and malnutrition in the Horn of Africa, where millions face severe food shortages."),
        ("Kenya's PesaLink opens up to fintechs",
         "Kenya's bank-owned payment network PesaLink opened its API to more fintechs, letting apps move money directly between bank and SACCO accounts without routing through M-Pesa."),
        ("Dangote refinery raises $2.05bn in record IPO",
         "Nigeria's Dangote Petroleum Refinery raised 2.798 trillion naira ($2.05 billion) in its IPO - Africa's biggest share sale to date - with investor demand exceeding the offer by 172%."),
    ]),
    ("SOUTH ASIA", [
        ("India passes landmark delimitation package",
         "India's parliament passed bills expanding the Lok Sabha from 543 to 850 seats and reserving a third of seats for women. The Rajya Sabha approved the amendment 177-65."),
        ("ADB approves $350m education package for Bangladesh",
         "The Asian Development Bank approved a $350 million package to support modern, inclusive and quality education for students in Bangladesh."),
        ("Gukesh draws Game 7 of world chess final",
         "Defending world champion D Gukesh drew the seventh game against Uzbekistan's Javokhir Sindarov at the World Chess Championship in Geneva, keeping the match level."),
        ("Nepal unveils Kathmandu Valley Vision 2040",
         "Nepal launched a long-term development plan, Kathmandu Valley Vision 2040, aimed at making the capital valley cleaner, safer and more sustainable."),
        ("Hasina plans return to Bangladesh",
         "Former prime minister Sheikh Hasina said she intends to return to Bangladesh either before or after Dec 16, revising her plans as the country's politics remain unsettled."),
    ]),
    ("EAST ASIA & PACIFIC", [
        ("Kim ends China visit after meeting Xi",
         "North Korean leader Kim Jong Un concluded his state visit to China after meeting President Xi Jinping. Analysts say the talks give Pyongyang greater leverage."),
        ("Japan on alert as China flies patrols",
         "Japan said it would stay alert after China flew combat-readiness air patrols over the East China Sea, citing Japanese 'provocations'. Tokyo scrambled jets in response."),
        ("Japan, Philippines, Australia deepen defence ties",
         "Japan, the Philippines and Australia held their first virtual trilateral defence ministerial, reaffirming cooperation as Tokyo prepares to supply Manila with surveillance gear."),
        ("Strongest El Nino on record set to peak",
         "The strongest El Nino ever recorded is set to peak in December-January, the UN warned, raising the risk of extreme weather across the Pacific and beyond."),
        ("Five-nation naval drill opens in Subic Bay",
         "Naval forces from the Philippines, Japan, the US, Canada and the UK began the multinational Sama-Sama exercise in Subic Bay, with Japan's participation running until Dec 4."),
    ]),
]

BRIEFS = [
    "Kyiv declares Dec 4 a day of mourning for strike victims.",
    "EU pledges 175m euros in humanitarian aid to Syria for 2027.",
    "Rights court: Russia responsible for 10 missing Ukrainian children.",
    "Meta must cut illegal-content reports on its apps to two clicks in EU.",
    "Spain's Civil Guard seeks scrutiny of outgoing PM Sanchez.",
    "France logs its hottest year on record in 2026.",
    "Magnitude 5.5 earthquake strikes Turkey's Corum province.",
    "Nepal's August flood death toll jumps to 5,366.",
    "Gagan Narang set to lead India's Olympic Association.",
    "Walmart names Rohit Bhagat as Flipkart's new CEO.",
    "Gambians vote in a presidential election on Saturday.",
]


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, width):
    """Wrap text to fit width; returns list of lines (no truncation)."""
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_region(draw, x, y, width, name, stories, title_f, body_f):
    """Draw one region block; return the y just below it."""
    hdr_f = font(SANS_B, 12)
    draw.text((x, y), name, font=hdr_f, fill=ACCENT)
    y += 15
    draw.line([(x, y), (x + width, y)], fill=RULE, width=1)
    y += 5
    for title, summary in stories:
        tlines = wrap(draw, title, title_f, width)
        assert len(tlines) == 1, "title wrapped: %r" % title
        draw.text((x, y), tlines[0], font=title_f, fill=INK)
        y += 12
        slines = wrap(draw, summary, body_f, width)
        assert len(slines) <= 2, "summary too long (%d lines): %r" % (len(slines), title)
        for ln in slines:
            draw.text((x, y), ln, font=body_f, fill=INK)
            y += 10
        y += 3
    return y


def main():
    img = Image.new("RGB", (W, H), (255, 255, 255))
    d = ImageDraw.Draw(img)
    mx = 28
    col_w = 474
    left_x = mx
    right_x = mx + col_w + 20

    # ---- Masthead ----
    mast_f = font(SERIF_B, 48)
    d.text((W // 2, 8), "THE WORLD", font=mast_f, fill=INK, anchor="ma")
    d.line([(mx, 64), (W - mx, 64)], fill=RULE, width=2)
    date_f = font(SANS, 12)
    d.text((W // 2, 70), "FRIDAY 4 DECEMBER 2026  |  35 VERIFIED STORIES FROM SEVEN REGIONS",
           font=date_f, fill=GREY, anchor="ma")
    d.line([(mx, 90), (W - mx, 90)], fill=RULE, width=1)

    # ---- Lead story ----
    y = 98
    kick_f = font(SANS_B, 10)
    d.text((mx, y), "LEAD  -  MARKETS", font=kick_f, fill=ACCENT)
    y += 14
    lead_f = font(SERIF_B, 19)
    llines = wrap(d, LEAD_HEAD, lead_f, W - 2 * mx)
    assert len(llines) <= 2, "lead headline too long"
    for ln in llines:
        d.text((mx, y), ln, font=lead_f, fill=INK)
        y += 23
    lead_b = font(SANS, 11)
    blines = wrap(d, LEAD_BODY, lead_b, W - 2 * mx)
    assert len(blines) <= 2, "lead body too long"
    for ln in blines:
        d.text((mx, y), ln, font=lead_b, fill=INK)
        y += 14
    y += 5
    d.line([(mx, y), (W - mx, y)], fill=RULE, width=2)
    col_top = y + 8

    # ---- Columns ----
    title_f = font(SERIF_B, 11)
    body_f = font(SANS, 9)
    left_regions = REGIONS[:4]
    right_regions = REGIONS[4:]

    ly = col_top
    for name, stories in left_regions:
        ly = draw_region(d, left_x, ly, col_w, name, stories, title_f, body_f)
        ly += 4
    ry = col_top
    for name, stories in right_regions:
        ry = draw_region(d, right_x, ry, col_w, name, stories, title_f, body_f)
        ry += 4

    # ---- In brief (right column, below regions) ----
    hdr_f = font(SANS_B, 12)
    d.text((right_x, ry), "IN BRIEF", font=hdr_f, fill=ACCENT)
    ry += 15
    d.line([(right_x, ry), (right_x + col_w, ry)], fill=RULE, width=1)
    ry += 5
    brief_f = font(SANS, 9)
    for item in BRIEFS:
        bl = wrap(d, item, brief_f, col_w - 12)
        assert len(bl) == 1, "brief wrapped: %r" % item
        d.text((right_x + 12, ry), bl[0], font=brief_f, fill=INK)
        d.text((right_x, ry), "\u2022", font=brief_f, fill=ACCENT)
        ry += 11

    # ---- Footer ----
    foot_f = font(SANS, 9)
    d.text((W // 2, H - 22),
           "Sources: Reuters  |  BBC  |  AFP  |  USA Today  |  Dow Jones  |  The Guardian  |  ANI",
           font=foot_f, fill=GREY, anchor="ma")
    d.text((W // 2, H - 11),
           "THE WORLD - Friday 4 December 2026 - news-image-20261204",
           font=foot_f, fill=GREY, anchor="ma")

    assert max(ly, ry) <= H - 30, "columns overflow: left=%d right=%d" % (ly, ry)
    img.save(OUT, format="PNG", optimize=True)
    print("saved %s  left_bottom=%d right_bottom=%d" % (OUT, ly, ry))


if __name__ == "__main__":
    main()
