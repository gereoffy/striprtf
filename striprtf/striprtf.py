import re
import codecs

"""
Taken from https://gist.github.com/gilsondev/7c1d2d753ddb522e7bc22511cfb08676
and modified for better output of tables.
"""

# fmt: off
# control words which specify a "destination".
destinations = frozenset((
    'aftncn','aftnsep','aftnsepc','annotation','atnauthor','atndate','atnicn','atnid',
    'atnparent','atnref','atntime','atrfend','atrfstart','author','background',
    'bkmkend','bkmkstart','blipuid','buptim','category','colorschememapping',
    'colortbl','comment','company','creatim','datafield','datastore','defchp','defpap',
    'doccomm','docvar','ebcend','ebcstart','factoidname','falt',
    'fchars','ffdeftext','ffentrymcr','ffexitmcr','ffformat','ffhelptext','ffl',
    'ffname','ffstattext','file','filetbl','fldinst','fldtype','fonttbl',
    'fname','fontemb','fontfile','footer','footerf','footerl','footerr',
    'footnote','formfield','ftncn','ftnsep','ftnsepc','g','generator','gridtbl',
    'header','headerf','headerl','headerr','hl','hlfr','hlinkbase','hlloc','hlsrc',
    'hsv','htmltag','info','keycode','keywords','latentstyles','lchars','levelnumbers',
    'leveltext','lfolevel','linkval','list','listlevel','listname','listoverride',
    'listoverridetable','listpicture','liststylename','listtable',
    'lsdlockedexcept','macc','maccPr','mailmerge','maln','malnScr','manager','margPr',
    'mbar','mbarPr','mbaseJc','mbegChr','mborderBox','mborderBoxPr','mbox','mboxPr',
    'mchr','mcount','mctrlPr','md','mdeg','mdegHide','mden','mdiff','mdPr','me',
    'mendChr','meqArr','meqArrPr','mf','mfName','mfPr','mfunc','mfuncPr','mgroupChr',
    'mgroupChrPr','mgrow','mhideBot','mhideLeft','mhideRight','mhideTop','mhtmltag',
    'mlim','mlimloc','mlimlow','mlimlowPr','mlimupp','mlimuppPr','mm','mmaddfieldname',
    'mmath','mmathPict','mmathPr','mmaxdist','mmc','mmcJc','mmconnectstr',
    'mmconnectstrdata','mmcPr','mmcs','mmdatasource','mmheadersource','mmmailsubject',
    'mmodso','mmodsofilter','mmodsofldmpdata','mmodsomappedname','mmodsoname',
    'mmodsorecipdata','mmodsosort','mmodsosrc','mmodsotable','mmodsoudl',
    'mmodsoudldata','mmodsouniquetag','mmPr','mmquery','mmr','mnary','mnaryPr',
    'mnoBreak','mnum','mobjDist','moMath','moMathPara','moMathParaPr','mopEmu',
    'mphant','mphantPr','mplcHide','mpos','mr','mrad','mradPr','mrPr','msepChr',
    'mshow','mshp','msPre','msPrePr','msSub','msSubPr','msSubSup','msSubSupPr','msSup',
    'msSupPr','mstrikeBLTR','mstrikeH','mstrikeTLBR','mstrikeV','msub','msubHide',
    'msup','msupHide','mtransp','mtype','mvertJc','mvfmf','mvfml','mvtof','mvtol',
    'mzeroAsc','mzeroDesc','mzeroWid','nesttableprops','nextfile','nonesttables',
    'objalias','objclass','objdata','object','objname','objsect','objtime','oldcprops',
    'oldpprops','oldsprops','oldtprops','oleclsid','operator','panose','password',
    'passwordhash','pgp','pgptbl','picprop','pict','pn','pnseclvl','pntext','pntxta',
    'pntxtb','printim','private','propname','protend','protstart','protusertbl','pxe',
    'result','revtbl','revtim','rsidtbl','rxe',
    'shppict','shprslt','sn','sp','staticval','stylesheet','subject','sv',
    'svb','tc','template','themedata','title','txe','upr','userprops',
    'wgrffmtfilter','windowcaption','writereservation','writereservhash','xe','xform',
    'xmlattrname','xmlattrvalue','xmlclose','xmlname','xmlnstbl',
    'xmlopen',
))
# fmt: on
# \* destinations whose text is part of the document: the text of text boxes and other
# shapes ({\shp{\*\shpinst ...{\shptxt ...}}}) and of old style drawing objects
# ({\*\do ...{\dptxbxtext ...}}). Inside them the shape properties (\sp, \sn, \sv)
# are still ignored, and so is \shprslt, the copy of the shape for readers that do
# not understand shapes (it would duplicate the text box text).
transparent_destinations = frozenset(('shpinst', 'do'))
# Python has no codec for some of the Mac encodings, the closest existing one is used for
# them: it has the same letters, or the same encoding without the Apple extensions.
charset_map = {
    0: "cp1252",  # Default
    42: "cp1252",  # Symbol
    77: "mac_roman",  # Mac Roman
    78: "cp932",  # Mac Japanese
    79: "cp950",  # Mac Traditional Chinese
    80: "cp949",  # Mac Korean
    81: "mac_arabic",  # Mac Arabic
    82: "cp1255",  # Mac Hebrew
    83: "mac_greek",  # Mac Greek
    84: "mac_cyrillic",  # Mac Cyrillic
    85: "cp936",  # Mac Simplified Chinese
    86: "mac_romanian",  # Mac Romanian
    87: "mac_cyrillic",  # Mac Ukrainian
    88: "cp874",  # Mac Thai
    89: "mac_latin2",  # Mac Central European
    128: "cp932",  # Japanese
    129: "cp949",  # Korean
    130: "cp1361",  # Johab (Korean)
    134: "cp936",  # Simplified Chinese (GBK)
    136: "cp950",  # Traditional Chinese (Big5)
    161: "cp1253",  # Greek
    162: "cp1254",  # Turkish
    163: "cp1258",  # Vietnamese
    177: "cp1255",  # Hebrew
    178: "cp1256",  # Arabic
    186: "cp1257",  # Baltic
    204: "cp1251",  # Cyrillic
    222: "cp874",  # Thai
    238: "cp1250",  # Eastern European
    254: "cp437",  # OEM United States
    255: "cp850",  # OEM Multilingual Latin 1
}

# Translation of some special characters.
# and section characters reset formatting
sectionchars = {"par": "\n", "sect": "\n\n", "page": "\n\n"}
specialchars = {
    **{
        "line": "\n",
        "tab": "\t",
        "emdash": "\u2014",
        "endash": "\u2013",
        "emspace": "\u2003",
        "enspace": "\u2002",
        "qmspace": "\u2005",
        "bullet": "\u2022",
        "lquote": "\u2018",
        "rquote": "\u2019",
        "ldblquote": "\u201C",
        "rdblquote": "\u201D",
        "row": "\n",
        "cell": "|",
        "nestcell": "|",
        "~": "\xa0",
        "\n": "\n",
        "\r": "\r",
        "{": "{",
        "}": "}",
        "\\": "\\",
        "-": "\xad",
        "_": "\u2011",
    },
    **sectionchars,
}

PATTERN = re.compile(
    r"\\([a-z]{1,32})(-?\d{1,10})?[ ]?|\\'([0-9a-f]{2})|\\([^a-z])|([{}])|[\r\n]+|([^\\{}\r\n]+|.)",
    re.IGNORECASE,
)

HYPERLINK_FIELD = re.compile(r"\{\\field\{\s*\\\*\\fldinst\{", re.IGNORECASE)
HYPERLINK_WORD = re.compile(r"HYPERLINK", re.IGNORECASE)
# the url with its quotes: everything up to the next brace that is not escaped
HYPERLINK_URL = re.compile(r"\s(\"[^{}\\]*(?:\\[\\{}]?[^{}\\]*)*)")
HYPERLINK_RESULT = re.compile(r"\}\}\s*\{")
WHITESPACE = re.compile(r"\s+")


def _hyperlink_result_end(text, i):
    """
    Return the position after the braces closing the field result whose content starts
    at ``i``, or -1. The link text follows the first whitespace, and it ends at the next
    ``}}`` of the same line. A line break is only accepted inside that whitespace.
    """
    space = WHITESPACE.search(text, i)
    while space:
        end = text.find("}}", space.end())
        if end < 0:
            break
        newline = text.find("\n", space.end(), end)
        if newline < 0:
            return end + 3 if text.startswith("}", end + 2) else end + 2
        if "\n" in space.group():
            break
        space = WHITESPACE.search(text, newline)
    return -1


def append_hyperlink_urls(text):
    """
    Insert the url of each hyperlink field after the field, to get links like
    ``link_text("http://link_dest")``.

    Each part of the text is scanned only once. A single regex for the whole field scans
    the rest of the line again from every field start, and from every whitespace of the
    field result, so a small malformed document could take minutes.
    """
    result = []
    copied = 0  # text[:copied] is already in result
    line_end = -1
    no_link_before = 0  # no hyperlink can start with a field before this position
    field = HYPERLINK_FIELD.search(text)
    while field:
        i = field.end()
        if i > line_end:
            line_end = text.find("\n", i)
            if line_end < 0:
                line_end = len(text)
        if i >= no_link_before:
            # HYPERLINK has to be in the line where the field instruction starts
            word = HYPERLINK_WORD.search(text, i, line_end)
            while word:
                scanned = word.end()
                url = HYPERLINK_URL.match(text, scanned)
                if url:
                    scanned = url.end()
                    if len(url.group(1)) > 1 and url.group(1).endswith('"'):
                        field_result = HYPERLINK_RESULT.match(text, scanned)
                        end = _hyperlink_result_end(text, field_result.end()) if field_result else -1
                        if end >= 0:
                            result.append(text[copied:end])
                            result.append("(" + url.group(1) + ")")
                            copied = i = end
                            break
                word = HYPERLINK_WORD.search(text, scanned, line_end)
            else:
                no_link_before = line_end
        field = HYPERLINK_FIELD.search(text, i)
    result.append(text[copied:])
    return "".join(result)


PICT = re.compile(r"\\pict(?![a-zA-Z])")
# inside a \pict group: \binN (N bytes of binary data follow after the optional space),
# escaped characters and braces
PICT_TOKEN = re.compile(r"\\bin(\d+) ?|\\[\\{}]|[{}]")


def _pict_group_end(rtf_text, i):
    """
    Return the position of the brace closing the \\pict group whose content starts
    at ``i`` (or the length of the text if the group is not closed). The group can
    contain nested groups (e.g. ``{\\*\\blipuid ...}``) and binary data (``\\binN``),
    which is N bytes of any value, braces too.
    """
    depth = 0
    while True:
        token = PICT_TOKEN.search(rtf_text, i)
        if not token:
            return len(rtf_text)
        if token.group(1) is not None:  # \binN: skip the binary data
            length = token.group(1).lstrip("0") or "0"
            if len(length) > 10:
                # longer than any text, and int() or the search could raise on it
                return len(rtf_text)
            i = token.end() + int(length)
            continue
        i = token.end()
        if token.group() == "{":
            depth += 1
        elif token.group() == "}":
            if depth == 0:
                return token.start()
            depth -= 1


def remove_pict_groups(rtf_text):
    """
    Remove the content of all \\pict groups if there is binary data in the RTF text.
    If no binary-encoded \\pict groups are found, return the original text.
    The braces of the \\pict groups are kept, so that the group structure of the
    document does not change.
    See issue 58
    """
    # Fast check to see if \pict and \bin exist together in the text
    if "\\pict" not in rtf_text or "\\bin" not in rtf_text:
        return rtf_text
    result = []  # Stores the final RTF text without the content of \pict groups
    i = 0
    for start in PICT.finditer(rtf_text):
        if start.start() < i:
            continue  # "\pict" inside the binary data of a skipped \pict group
        result.append(rtf_text[i : start.start()])
        i = _pict_group_end(rtf_text, start.end())
    result.append(rtf_text[i:])
    return "".join(result)

FONTTABLE_FONT = re.compile(r"\\f(\d+)")
FONTTABLE_CHARSET = re.compile(r"\\fcharset(\d+)")
FONTTABLE_START = re.compile(r"{[^{}]*\\fonttbl")
BRACE = re.compile(r"[{}]")


def font_table_entries(group):
    """
    Return ``(font_id, charset, name)`` for each entry of a ``{\\fonttbl ...}`` group.

    The font table is a ``;``-terminated list, so it is split on ``;`` and each entry
    is parsed on its own: the first ``\\fN``, the first ``\\fcharsetN`` after it, and
    the rest of the entry as the name. Each step is a single search, so this is linear
    in the length of the group, which can be the whole document when the braces are
    unbalanced (a regex with lazy quantifiers over the group, or over an entry with
    many ``\\fN`` and no ``\\fcharset``, is quadratic). See issue 77.
    """
    entries = []
    for entry in group.split(";")[:-1]:
        font = FONTTABLE_FONT.search(entry)
        if not font:
            continue
        charset = FONTTABLE_CHARSET.search(entry, font.end())
        if not charset:
            continue
        digits, name = charset.group(1), entry[charset.end() :]
        if not name:
            # the name must not be empty: take the last digit (as a regex ending in (.+))
            if len(digits) < 2:
                continue
            digits, name = digits[:-1], digits[-1]
        entries.append((font.group(1), digits, name))
    return entries


def font_table_group(text):
    """
    Return the ``{\\fonttbl ...}`` group of the RTF text, or "" if there is none.

    The font table regex is expensive to run against a whole document, so it is
    only applied to this slice. See issue 71.
    """
    start = FONTTABLE_START.search(text)
    if not start:
        return ""
    depth = 1
    for brace in BRACE.finditer(text, start.end()):
        depth += 1 if brace.group() == "{" else -1
        if depth == 0:
            return text[start.start() : brace.end()]
    # unbalanced braces, take what is left
    return text[start.start() :]


def rtf_to_text(text, encoding="cp1252", errors="strict"):
    """Converts the rtf text to plain text.

    Parameters
    ----------
    text : str
        The rtf text
    encoding : str
        Input encoding which is ignored if the rtf file contains an explicit codepage directive,
        as it is typically the case. Defaults to `cp1252` encoding as it the most commonly used.
    errors : str
        How to handle encoding errors. Default is "strict", which throws an error. Another
        option is "ignore" which, as the name says, ignores encoding errors.

    Returns
    -------
    str
        the converted rtf text as a python unicode string
    """
    # Preprocess the RTF text to remove \pict groups
    text = remove_pict_groups(text)

    text = append_hyperlink_urls(text)  # gives links like link_text("http://link_dest")
    stack = []
    fonttbl = {}
    default_font = None
    current_font = None
    ignorable = False  # Whether this group (and all inside it) are "ignorable".
    suppress_output = False  # Whether this group (and all inside it) are "ignorable".
    ucskip = 1  # Number of ASCII characters to skip after a unicode character.
    curskip = 0  # Number of ASCII characters left to skip
    hexes = None  # list of the accumulated \'xx hex digit pairs
    out = []  # output pieces, joined at the end (+= on str is quadratic on PyPy)
    depth = 0  # Current group nesting level
    in_document = False  # Whether the outer document group has been entered
    star = False  # Whether the previous token was \*
    group_start = False  # Whether the previous token was the opening brace of a group

    # One entry of the ';'-terminated font table at a time (see font_table_entries)
    fonttbl_matches = font_table_entries(font_table_group(text))
    for font_id, fcharset, font_name in fonttbl_matches:
        fonttbl[font_id] = {
            "name": font_name.strip(),
            "charset": fcharset,
            # None if the charset is not in charset_map (e.g. 1 = default, 2 = symbol):
            # then the document codepage is used, known only after \ansicpg (see below).
            # int() raises on thousands of digits (since Python 3.11)
            "encoding": charset_map.get(
                int(fcharset) if len(fcharset) <= 10 else None
            ),
        }
    for match in PATTERN.finditer(text):
        word, arg, _hex, char, brace, tchar = match.groups()
        if hexes and not _hex:
            # Decode accumulated hexes
            effective_font = current_font if current_font is not None else default_font
            out.append(bytes.fromhex("".join(hexes)).decode(
                encoding=fonttbl.get(effective_font, {}).get("encoding") or encoding,
                errors=errors,
            ))
            hexes = None
        if not (word or char or brace or _hex or tchar):
            continue  # line breaks are not significant
        after_star, star = star, False
        first, group_start = group_start, brace == "{"
        # Control words and symbols each count as one Unicode fallback character.
        if curskip > 0 and (word or char):
            curskip -= 1
            continue
        if brace:
            curskip = 0
            if brace == "{":
                # Push state
                depth += 1
                in_document = True
                stack.append((ucskip, ignorable, suppress_output, current_font))
            elif brace == "}":
                # Pop state
                depth -= 1
                if stack:
                    ucskip, ignorable, suppress_output, current_font = stack.pop()
                # sample_3.rtf throws an IndexError because of stack being empty.
                # don't know right now how this could happen, so for now this is
                # a ugly hack to prevent it
                else:
                    ucskip = 0
                    ignorable = True
                if in_document and depth <= 0:
                    # The outer document group is closed, anything after it is
                    # out of band and discarded like Word/WordPad do. See issue 69.
                    break
        elif char:  # \x (not a letter)
            curskip = 0
            if char in specialchars:
                if char in sectionchars:
                    current_font = default_font
                if not ignorable:
                    out.append(specialchars[char])
            elif char == "*" and first:
                # only at the beginning of the group: there can be visible text after
                # a \* inside a group, e.g. {\b\*\cs121 text}
                ignorable = True
                star = True
        elif word:  # \foo
            curskip = 0
            if word in destinations:
                ignorable = True
            elif after_star and word in transparent_destinations and stack:
                # undo the \*: the group is ignorable only if the enclosing group is
                ignorable = stack[-1][1]
            # http://www.biblioscape.com/rtf15_spec.htm#Heading8
            elif word == "ansicpg":
                encoding = f"cp{arg}"
                try:
                    codecs.lookup(encoding)
                except LookupError:
                    encoding = "utf8"
            if ignorable or suppress_output:
                pass
            elif word in specialchars:
                out.append(specialchars[word])
            elif word == "uc":
                # without a number the current value is kept (issue 87)
                if arg is not None:
                    ucskip = int(arg)
            elif word == "u":
                # because of https://github.com/joshy/striprtf/issues/6
                if arg is None:
                    curskip = ucskip
                else:
                    c = int(arg)
                    if c < 0:
                        c += 0x10000
                    # a signed 16-bit number in the spec: a value out of the Unicode range
                    # (e.g. \u9999999999) must not raise an exception
                    out.append(chr(c) if 0 <= c <= 0x10FFFF else "\ufffd")
                    curskip = ucskip
            elif word == "f":
                current_font = arg
            elif word == "plain":
                # resets the character formatting, the font too
                current_font = default_font
            elif word == "deff":
                default_font = arg
            elif word == "fonttbl":
                suppress_output = True
            elif word == "colortbl":
                suppress_output = True

        elif _hex:  # \'xx
            if curskip > 0:
                curskip -= 1
            elif not ignorable:
                # Accumulate hex characters to decode later
                if not hexes:
                    hexes = [_hex]
                else:
                    hexes.append(_hex)
        elif tchar:  # a run of plain text
            if curskip > 0:
                skipped = min(curskip, len(tchar))
                curskip -= skipped
                tchar = tchar[skipped:]
            if tchar and not ignorable and not suppress_output:
                out.append(tchar)

    # RTF Unicode escapes are UTF-16 code units. Combine surrogate pairs while
    # preserving the existing behavior for unpaired surrogates in malformed RTF.
    return (
        "".join(out)
        .encode("utf-16-le", "surrogatepass")
        .decode("utf-16-le", "surrogatepass")
    )
