# striprtf
![Build status](https://github.com/joshy/striprtf/workflows/striprtf%20build/badge.svg)

## About this fork
This is a fork of [joshy/striprtf](https://github.com/joshy/striprtf), which seems to be unmaintained: pull
requests and issues have mostly been left without an answer. The `master` branch here is based on
upstream v0.0.35, and also contains the useful open pull requests of others and our own fixes.
The most important differences:

* **No lost text**: the text of text boxes and drawing objects is extracted
  ([#73](https://github.com/joshy/striprtf/pull/73)), and a `\ud` in the header or a `\*` inside a
  group no longer hides visible text.
* **Pictures with binary data** (`\bin`) do not leak into the output or cut off the rest of the
  document ([#74](https://github.com/joshy/striprtf/pull/74)).
* **Better character decoding**: the default font (`\deff`, `\plain`) and the document codepage are
  used where they should be ([#82](https://github.com/joshy/striprtf/pull/82)), emoji are single
  characters ([#79](https://github.com/joshy/striprtf/pull/79)), and the fallback text after `\uN`
  is not duplicated ([#84](https://github.com/joshy/striprtf/pull/84)).
* **Several hyperlinks on one line** are not merged
  ([#86](https://github.com/joshy/striprtf/pull/86)).
* **Speed**: plain text is processed in runs (about 4.5 times faster on our test files), and a few KB
  of malformed font table or hyperlink fields can no longer stall the conversion
  ([#77](https://github.com/joshy/striprtf/issues/77),
  [#88](https://github.com/joshy/striprtf/issues/88)).
* **No exceptions on malformed control words**, e.g. `\uc` without a number, `\u` out of range, or a
  Mac font charset that has no codec in Python ([#87](https://github.com/joshy/striprtf/issues/87),
  [#78](https://github.com/joshy/striprtf/pull/78)).

See the [changelog](CHANGELOG.md) for more. The package on PyPI is the upstream version, without
these changes. To use this fork, it is enough to copy the single file
[striprtf/striprtf.py](striprtf/striprtf.py), it has no dependencies.

## Purpose
This is a library to convert Rich Text Format (RTF) files to plain text files. A lot of medical documents are written in RTF format which is not ideal for parsing and further processing. This library converts it to plain old text.

## How to use it
```python
from striprtf.striprtf import rtf_to_text
rtf = "some rtf encoded string"
text = rtf_to_text(rtf)
print(text)
```

If you want to use a different encoding than `cp1252` you can pass it via the `encoding`
parameter. This is only taken into account if no explicit codepage has been set. 
```python
from striprtf.striprtf import rtf_to_text
rtf = "some rtf encoded string in latin1"
text = rtf_to_text(rtf, encoding="latin-1")
print(text)
```

Sometimes UnicodeDecodingErrors can happen because of various reasons.
In this case you can try to relax the encoding process like this:
```python
from striprtf.striprtf import rtf_to_text
rtf = "some rtf encoded string"
text = rtf_to_text(rtf, errors="ignore")
print(text)
```

## Online version
If you don't want to install or just try it out there is an [online version](https://striprtf.dev) available. 

## PostgreSQL 
There is also a [PostgreSQL version](https://github.com/MnhnL/pg_striprtf) available from [Raffael Mancini](https://github.com/raffael-mnhn).

## History
[Pyth](https://github.com/brendonh/pyth) was not working for the rtf files I
had. The next best thing was this gist:
https://gist.github.com/gilsondev/7c1d2d753ddb522e7bc22511cfb08676

~~Very few additions where made, e.g. better formatting of tables. ~~

In the meantime some encodings bugs have been fixed. :-)

