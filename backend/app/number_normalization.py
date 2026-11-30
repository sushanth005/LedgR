"""Deterministic transcript preparation for monetary and quantity extraction."""
import re
import unicodedata
from dataclasses import dataclass
from decimal import Decimal

from .schema import MAX_PAISE

MAX_WHOLE = MAX_PAISE // 100


def word_key(word):
    return unicodedata.normalize("NFKC", word).casefold().replace("\u093c", "")


def lexicon(groups):
    return {word_key(word): value for value, words in groups.items() for word in words.split()}


SMALL = lexicon({
    0: "zero oh nil సున్నా సున్న sunna శూన్యం शून्य शुन्य शून्य shunya शून्य जीरो",
    1: "one ఒక ఒకటి ఒక్క okati oka okka एक ek",
    2: "two రెండు రెండూ rendu do दो",
    3: "three మూడు mudu moodu तीन teen tin",
    4: "four నాలుగు nalugu naalugu चार char chaar",
    5: "five ఐదు అయిదు aidu ayidu पाँच पांच panch paanch",
    6: "six ఆరు aru aaru छह छः chhe cheh",
    7: "seven ఏడు edu yedu eedu सात sat saat",
    8: "eight ఎనిమిది enimidi आठ ath aath",
    9: "nine తొమ్మిది tommidi thommidi नौ nau nao",
    10: "ten పది padi दस das",
    11: "eleven పదకొండు padakondu ग्यारह gyarah",
    12: "twelve పన్నెండు pannendu बारह barah",
    13: "thirteen పదమూడు padamudu तेरह terah",
    14: "fourteen పద్నాలుగు పద్నాల్గు padnalugu चौदह chaudah",
    15: "fifteen పదిహేను padihenu पंद्रह पन्द्रह pandrah",
    16: "sixteen పదహారు padaharu सोलह solah",
    17: "seventeen పదిహేడు padihedu सत्रह satrah",
    18: "eighteen పద్దెనిమిది పద్దెనిమిది paddenimidi अठारह atharah",
    19: "nineteen పంతొమ్మిది పందొమ్మిది pantommidi उन्नीस unnis",
    20: "twenty ఇరవై iravai iravayi बीस bis bees",
    21: "इक्कीस ikkees ikkis",
    22: "बाईस bais",
    23: "तेईस teis",
    24: "चौबीस chaubis",
    25: "पच्चीस pachis pachchis pachees",
    26: "छब्बीस chhabbis",
    27: "सत्ताईस sattais",
    28: "अट्ठाईस atthais",
    29: "उनतीस untis",
    30: "thirty ముప్పై muppai तीस tis tees",
    31: "इकतीस iktis",
    32: "बत्तीस battis",
    33: "तैंतीस taintis",
    34: "चौंतीस chauntis",
    35: "पैंतीस paintis",
    36: "छत्तीस chhattis",
    37: "सैंतीस saintis",
    38: "अड़तीस adtis",
    39: "उनतालीस untalis",
    40: "forty నలభై nalabhai चालीस chalis chaalis",
    41: "इकतालीस iktalis",
    42: "बयालीस bayalis",
    43: "तैंतालीस taintalis",
    44: "चवालीस चौंवालीस chavalis",
    45: "पैंतालीस paintalis",
    46: "छियालीस chhiyalis",
    47: "सैंतालीस saintalis",
    48: "अड़तालीस adtalis",
    49: "उनचास unchas",
    50: "fifty యాభై yabhai yaabhai पचास pachas pachaas",
    51: "इक्यावन ikyavan",
    52: "बावन bavan",
    53: "तिरपन tirpan",
    54: "चौवन chauvan",
    55: "पचपन pachpan",
    56: "छप्पन chhappan",
    57: "सत्तावन sattavan",
    58: "अट्ठावन atthavan",
    59: "उनसठ unsath",
    60: "sixty అరవై aravai साठ sath saath",
    61: "इकसठ iksath",
    62: "बासठ basath",
    63: "तिरसठ tirsath",
    64: "चौंसठ chaunsath",
    65: "पैंसठ painsath",
    66: "छियासठ chhiyasath",
    67: "सड़सठ sadsath",
    68: "अड़सठ adsath",
    69: "उनहत्तर unhattar",
    70: "seventy డెబ్బై debbai सत्तर sattar",
    71: "इकहत्तर ikhattar",
    72: "बहत्तर bahattar",
    73: "तिहत्तर tihattar",
    74: "चौहत्तर chauhattar",
    75: "पचहत्तर pachhattar",
    76: "छिहत्तर chhihattar",
    77: "सतहत्तर satahattar",
    78: "अठहत्तर athahattar",
    79: "उनासी unasi",
    80: "eighty ఎనభై enabhai अस्सी assi",
    81: "इक्यासी ikyasi",
    82: "बयासी bayasi",
    83: "तिरासी tirasi",
    84: "चौरासी chaurasi",
    85: "पचासी pachasi",
    86: "छियासी chhiyasi",
    87: "सत्तासी sattasi",
    88: "अट्ठासी atthasi",
    89: "नवासी navasi",
    90: "ninety తొంభై తోంభై tombhai नब्बे nabbe",
    91: "इक्यानवे ikyanve",
    92: "बानवे banve",
    93: "तिरानवे tiranve",
    94: "चौरानवे chauranve",
    95: "पचानवे pachanve",
    96: "छियानवे chhiyanve",
    97: "सत्तानवे sattanve",
    98: "अट्ठानवे atthanve",
    99: "निन्यानवे ninyanve",
})
SCALES = lexicon({
    100: "hundred hundreds వంద వందలు వందల నూరు నూట vanda vandalu vandala nooru noota सौ sau so",
    1000: "thousand thousands వెయ్యి వేయి వేల వేలు veyyi weyyi veyi velu vela हज़ार हजार hazar hazaar",
    100_000: "lakh lakhs lac lacs లక్ష లక్షలు లక్షల laksha lakshalu लाख lakhon",
    10_000_000: "crore crores కోటి కోట్లు koti kotlu करोड़ करोड karod karor",
})
FRACTIONS = {
    key: Decimal(value) for key, value in lexicon({
        "0.25": "quarter పావు pavu paavu पाव paav pav",
        "0.75": "ముప్పావు muppavu muppaavu",
        "0.5": "half అర ara आधा aadha adha",
        "1.25": "సవా sava సవ్వా सवा sawa",
        "1.5": "డేఢ్ डेढ़ डेढ dedh derh",
        "2.5": "ढाई dhai",
    }).items()
}
POINTS = set("point dot decimal పాయింట్ దశాంశం पॉइंट प्वाइंट बिंदु दशमलव दशांश".split())
CONNECTORS = set("and మరియు aur और".split())
SIGNS = {"minus": "-", "negative": "-", "మైనస్": "-", "माइनस": "-", "ऋण": "-"}
UNITS = lexicon({
    ("g", 1000): "kg kgs kilo kilos kilogram kilograms కిలో కిలోలు కిలోల किलो किलोग्राम",
    ("g", 1): "g gram grams గ్రాము గ్రాములు గ్రాముల ग्राम",
    ("ml", 1000): "l litre litres liter liters లీటర్ లీటర్లు लीटर",
    ("ml", 1): "ml millilitre millilitres milliliter milliliters మిల్లీలీటర్ మిల్లీలీటర్లు मिलीलीटर",
    ("count", 12): "dozen dozens డజను दर्जन",
    ("count", 1): "piece pieces pcs unit units packet packets pack packs bottle bottles box boxes bag bags ముక్కలు पीस",
})
UNMARKED_PLURALS = set("hundreds thousands lakhs lacs crores వందలు వేల లక్షలు కోట్లు vandalu".split())
OVERLAPPING_WORDS = set("do so oh nil tin char sat ath".split())
TOKEN = re.compile(r"[a-z]+|[\u0900-\u0963\u0971-\u097f\u0c00-\u0c7f]+|\d+(?:,\d+)*(?:\.\d+)?")
GROUPING = re.compile(r"(?:\d+|\d{1,3}(?:,\d{3})+|\d{1,2}(?:,\d{2})*,\d{3})")
RUPEES = r"rupees?|rupay(?:e|a)?|rupaye|रुपये|रुपया|रुपए|రూపాయి|రూపాయలు|rupayalu|roopayalu|rs\.?|inr"
PAISE = r"paise|paisa|पैसे|पैसा|పైసలు|పైసా|paisalu"
METADATA = re.compile(
    r"(?<!\w)(?:(?:upi\s+)?(?:phone(?:\s+number)?|mobile(?:\s+number)?|ref(?:erence)?(?:\s+(?:no|number))?|"
    r"utr|txn(?:\s+id)?|transaction\s+(?:id|ref(?:erence)?)|ఫోన్(?:\s+నంబర్)?|మొబైల్|"
    r"फोन(?:\s+नंबर)?|मोबाइल|संदर्भ)\s*(?:[:#-]\s*)?(?:is\s+)?"
    r"(?:\+?\d(?:[\d\s()-]*\d)?|[a-z]+[-_]?[a-z0-9]*\d[a-z0-9_-]*)"
    r"|\d{4}[-/]\d{1,2}[-/]\d{1,2}|\d{1,2}[-/]\d{1,2}[-/]\d{2,4})(?!\w)"
)
AMOUNT = r"\d+(?:,\d+)*(?:\.\d+)?"
RUPEE_AND_PAISE = re.compile(
    rf"(?<!\w)({AMOUNT})\s*(?:{RUPEES})\s+(?:(?:and|మరియు|aur|और)\s+)?"
    rf"({AMOUNT})\s*(?:{PAISE})(?!\w)"
)
SUBUNIT = re.compile(rf"(?<![\w.])({AMOUNT})\s*(?:{PAISE})(?!\w)")
FRACTION_QUANTITY = re.compile(
    rf"(?<![\w./])(\d{{1,8}})\s*/\s*(2|4|5|8|10)(?=\s*(?:{'|'.join(UNITS)})(?=\s|[,;.!?।]|$))"
)
MONTHS = ("january|february|march|april|may|june|july|august|september|october|november|december|"
          "జనవరి|ఫిబ్రవరి|మార్చి|ఏప్రిల్|మే|జూన్|జూలై|ఆగస్టు|సెప్టెంబర్|అక్టోబర్|నవంబర్|డిసెంబర్|"
          "जनवरी|फ़रवरी|फरवरी|मार्च|अप्रैल|मई|जून|जुलाई|अगस्त|सितंबर|अक्टूबर|नवंबर|दिसंबर")
WRITTEN_DATE = re.compile(rf"(?<!\w)(?:\d{{1,2}}(?:st|nd|rd|th)?\s+(?:{MONTHS})[ ,]+\d{{4}})(?!\w)")


@dataclass(frozen=True)
class NumberText:
    original: str
    text: str
    ambiguous: bool = False


def scalar(token):
    if token in SMALL:
        return Decimal(SMALL[token])
    if token in FRACTIONS:
        return FRACTIONS[token]
    whole = token.partition(".")[0]
    if len(token) <= 20 and GROUPING.fullmatch(whole) and re.fullmatch(AMOUNT, token):
        return Decimal(token.replace(",", ""))
    raise ValueError("Invalid number token")


def number_group(tokens):
    if not tokens:
        return Decimal(0)
    if len(tokens) == 1:
        return scalar(tokens[0])
    if len(tokens) == 2 and tokens[0] in SMALL and tokens[1] in SMALL:
        tens, ones = SMALL[tokens[0]], SMALL[tokens[1]]
        if 20 <= tens <= 90 and tens % 10 == 0 and 0 < ones < 10:
            return Decimal(tens + ones)
    if len(tokens) >= 3 and tokens[-2] in CONNECTORS and tokens[-1] in FRACTIONS and FRACTIONS[tokens[-1]] < 1:
        whole = number_group(tokens[:-2])
        if whole != whole.to_integral_value():
            raise ValueError("Invalid fractional base")
        return whole + FRACTIONS[tokens[-1]]
    raise ValueError("Ambiguous adjacent number words")


def cardinal(tokens):
    start_scale = MAX_WHOLE + 1
    total, group, last_scale = Decimal(0), [], start_scale
    for index, token in enumerate(tokens):
        if token in CONNECTORS:
            if group and index + 1 < len(tokens) and tokens[index + 1] in FRACTIONS:
                group.append(token)
                continue
            if not index or tokens[index - 1] not in SCALES:
                raise ValueError("Unclear number conjunction")
            continue
        scale = SCALES.get(token)
        if scale is None:
            group.append(token)
            continue
        if scale >= last_scale or (last_scale != start_scale and not group):
            raise ValueError("Ambiguous scale sequence")
        if token in UNMARKED_PLURALS and not group:
            raise ValueError("A plural scale requires a coefficient")
        coefficient = number_group(group) if group else Decimal(1)
        if coefficient <= 0 or (scale == 100 and coefficient >= 100):
            raise ValueError("Invalid scale coefficient")
        total += coefficient * scale
        last_scale, group = scale, []
    tail = number_group(group)
    if tail >= last_scale:
        raise ValueError("Number suffix exceeds its scale")
    return total + tail


def numeric_phrase(tokens):
    decimal_points = [index for index, token in enumerate(tokens) if token in POINTS]
    if not decimal_points:
        # Allow a sub-thousand component before a large unit.
        if (len(tokens) >= 2 and SCALES.get(tokens[-1], 0) > 100
                and any(SCALES.get(token) == 100 for token in tokens[:-1])
                and not any(SCALES.get(token, 0) > 100 for token in tokens[:-1])):
            return canonical(cardinal(tokens[:-1]) * SCALES[tokens[-1]])
        return canonical(cardinal(tokens))
    if len(decimal_points) != 1:
        raise ValueError("Multiple decimal markers")
    point = decimal_points[0]
    if not 0 < point < len(tokens) - 1:
        raise ValueError("Unfinished decimal")
    left = cardinal(tokens[:point])
    fraction = tokens[point + 1:]
    if left != left.to_integral_value():
        raise ValueError("Decimal follows a fractional amount")
    if all((token in SMALL and SMALL[token] < 10) or re.fullmatch(r"\d", token) for token in fraction):
        digits = "".join(str(int(scalar(token))) for token in fraction)
    elif len(fraction) == 1 and re.fullmatch(r"\d{1,2}", fraction[0]):
        digits = fraction[0]
    else:
        value = number_group(fraction)
        if not 10 <= value <= 99 or value != value.to_integral_value():
            raise ValueError("Invalid decimal suffix")
        digits = str(int(value))
    if len(digits) > 2:
        raise ValueError("Too many decimal places")
    return f"{int(left)}.{digits}"


def canonical(value):
    return str(int(value)) if value == value.to_integral_value() else format(value, "f")


def is_number(token):
    return (token in SMALL or token in SCALES or token in FRACTIONS
            or token in POINTS or token[0].isdigit())


def normalize_numbers(original):
    """Keep the original text and create an independent, non-posting parser input."""
    text = "".join(str(unicodedata.decimal(char)) if char.isdecimal() else char
                   for char in unicodedata.normalize("NFKC", original).casefold()
                   if char not in "\u200c\u200d")
    # Replace recognized metadata with clause boundaries so field labels cannot bridge it.
    text = WRITTEN_DATE.sub(", ", METADATA.sub(", ", text))
    text = FRACTION_QUANTITY.sub(lambda match: canonical(Decimal(match[1]) / Decimal(match[2])), text)
    tokens = list(TOKEN.finditer(text))
    out, cursor, i, ambiguous = [], 0, 0, False
    while i < len(tokens):
        first = tokens[i]
        initial = word_key(first[0])
        signed = initial in SIGNS and i + 1 < len(tokens) and is_number(word_key(tokens[i + 1][0]))
        if not signed and (not is_number(initial) or initial in POINTS):
            i += 1
            continue
        start = i + int(signed)
        j = start + 1
        while j < len(tokens):
            gap = text[tokens[j - 1].end():tokens[j].start()]
            if not gap.isspace() and gap not in {"-", "–"}:
                break
            token = word_key(tokens[j][0])
            if is_number(token):
                j += 1
            elif token in CONNECTORS and j + 1 < len(tokens):
                after = j + 1
                if tokens[after][0] == "a" and after + 1 < len(tokens):
                    after += 1
                next_word = word_key(tokens[after][0])
                if (not all(text[tokens[k].end():tokens[k + 1].start()].isspace() for k in range(j, after))
                        or not (next_word in FRACTIONS
                                or (after == j + 1 and word_key(tokens[j - 1][0]) in SCALES and is_number(next_word)))):
                    break
                j = after + 1
            else:
                break
        words = [word_key(token[0]) for token in tokens[start:j] if token[0] != "a"]
        # Preserve naked digits and digit formatting for the downstream money validator.
        if j == start + 1 and (words[0][0].isdigit() or words[0] in OVERLAPPING_WORDS) and not signed:
            i = j
            continue
        if len(words) == 1 and words[0] in FRACTIONS:
            next_word = word_key(tokens[j][0]) if j < len(tokens) else ""
            if (next_word not in UNITS and not re.fullmatch(rf"(?:{RUPEES}|{PAISE})", next_word)
                    and not text[:first.start()].rstrip().endswith("₹")):
                ambiguous = True
                i = j
                continue
        # No numeric run may silently consume an ASCII range like 100-200.
        if any("-" in text[tokens[k].end():tokens[k + 1].start()]
               and tokens[k][0][0].isdigit() and tokens[k + 1][0][0].isdigit() for k in range(start, j - 1)):
            ambiguous = True
            i = j
            continue
        try:
            value = numeric_phrase(words)
            if Decimal(value) > MAX_WHOLE:
                raise ValueError("Number exceeds supported range")
        except ValueError:
            ambiguous = True
        else:
            out.extend((text[cursor:first.start()], (SIGNS[initial] if signed else "") + value))
            cursor = tokens[j - 1].end()
        i = j
    text = WRITTEN_DATE.sub(", ", "".join([*out, text[cursor:]]))

    def combined_units(match):
        nonlocal ambiguous
        try:
            rupees, paise = map(scalar, match.groups())
            if rupees != rupees.to_integral_value() or paise != paise.to_integral_value() or paise >= 100:
                raise ValueError("Invalid rupee and paise combination")
            return f"{rupees + paise / 100:.2f} rupees"
        except ValueError:
            ambiguous = True
            return match[0]

    def subunit(match):
        nonlocal ambiguous
        try:
            paise = scalar(match[1])
            if paise != paise.to_integral_value():
                raise ValueError("Fractional paise")
            return f"{paise / 100:.2f} rupees"
        except ValueError:
            ambiguous = True
            return match[0]

    text = SUBUNIT.sub(subunit, RUPEE_AND_PAISE.sub(combined_units, text))
    return NumberText(original, text, ambiguous)
