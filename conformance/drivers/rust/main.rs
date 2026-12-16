// The Rust port's driver: what conformance/README.md asks of every port, answered through the
// crate's public surface.
//
//   driver <mode> <output file> <corpus.txt> <declarations.json> <lengths.json>
//
// <mode> is version, texts, incoherence, codepoints or parser. run.sh builds it against the port.
// The port's tables are its host, so its Unicode version is the newest it carries.
//
// No `str` holds a lone surrogate, so a question of `texts` but the parser's is written `unasked`
// for a text that holds one, and so is a property of U+D800 to U+DFFF. A parser, whose text is
// bytes, is given the three bytes UTF-8 would give the surrogate.

use std::borrow::Cow;
use std::fs;
use std::io::{BufWriter, Write};

use ltr8_unicode_identifier::*;

fn hex16(units: &[u16]) -> String {
    if units.is_empty() {
        return "-".into();
    }
    units
        .iter()
        .map(|u| format!("{u:x}"))
        .collect::<Vec<_>>()
        .join(" ")
}

fn hex(s: &str) -> String {
    hex16(&s.encode_utf16().collect::<Vec<_>>())
}

fn u16_at(s: &str, byte: usize) -> usize {
    s[..byte].encode_utf16().count()
}

fn viol(s: &str, v: Option<Violation>) -> String {
    match v {
        None => "-".into(),
        Some(v) => format!(
            "{}@{}:{}",
            v.rule.name(),
            v.index.map_or(-1i64, |i| u16_at(s, i) as i64),
            v.code_point.map_or(-1i64, |c| c as i64)
        ),
    }
}

fn level_name(l: RestrictionLevel) -> &'static str {
    match l {
        RestrictionLevel::AsciiOnly => "ASCII_ONLY",
        RestrictionLevel::SingleScript => "SINGLE_SCRIPT",
        RestrictionLevel::HighlyRestrictive => "HIGHLY_RESTRICTIVE",
        RestrictionLevel::ModeratelyRestrictive => "MODERATELY_RESTRICTIVE",
        RestrictionLevel::MinimallyRestrictive => "MINIMALLY_RESTRICTIVE",
        RestrictionLevel::Unrestricted => "UNRESTRICTED",
        _ => panic!("a level the driver does not know"),
    }
}

fn jt_name(j: JoiningType) -> &'static str {
    match j {
        JoiningType::JoinCausing => "JOIN_CAUSING",
        JoiningType::DualJoining => "DUAL_JOINING",
        JoiningType::LeftJoining => "LEFT_JOINING",
        JoiningType::RightJoining => "RIGHT_JOINING",
        JoiningType::Transparent => "TRANSPARENT",
        JoiningType::NonJoining => "NON_JOINING",
        _ => panic!("a joining type the driver does not know"),
    }
}

fn scr(set: &[Script]) -> String {
    let mut v: Vec<String> = set.iter().map(|s| s.name().to_uppercase()).collect();
    v.sort();
    v.join(",")
}

fn b(x: bool) -> &'static str {
    if x { "1" } else { "0" }
}

const FORMS: [Normalization; 7] = [
    Normalization::None,
    Normalization::Nfc,
    Normalization::Nfd,
    Normalization::Nfkc,
    Normalization::Nfkd,
    Normalization::NfkcCasefold,
    Normalization::AsciiCasefold,
];

fn profiles() -> Vec<IdentifierProfile> {
    let p = IdentifierProfile::builder;
    vec![
        p().build().unwrap(),
        p().start_add("_")
            .normalization(Normalization::NfkcCasefold)
            .build()
            .unwrap(),
        p().start_base(Base::Ascii)
            .continue_base(Base::Ascii)
            .medial("-.")
            .build()
            .unwrap(),
        p().start_base(Base::None)
            .continue_base(Base::None)
            .start_add("$")
            .continue_add("$0")
            .medial(".")
            .build()
            .unwrap(),
        p().start_base(Base::Id)
            .continue_base(Base::Id)
            .exclude("_")
            .normalization(Normalization::Nfd)
            .build()
            .unwrap(),
        p().medial(" ")
            .normalization(Normalization::None)
            .build()
            .unwrap(),
        p().continue_add("\u{01C0}-")
            .normalization(Normalization::Nfkc)
            .build()
            .unwrap(),
    ]
}

fn corpus(path: &str) -> Vec<Vec<u16>> {
    fs::read_to_string(path)
        .unwrap()
        .lines()
        .filter(|l| !l.is_empty())
        .map(|l| {
            if l == "-" {
                vec![]
            } else {
                l.split(' ')
                    .map(|h| u16::from_str_radix(h, 16).unwrap())
                    .collect()
            }
        })
        .collect()
}

/// Bytes of a text of UTF-16 units, a lone surrogate as the three bytes UTF-8 would give it, and
/// for each byte offset that starts a unit's character, the units before it.
fn wtf8(units: &[u16]) -> (Vec<u8>, Vec<(usize, usize)>) {
    let mut out = Vec::new();
    let mut map = Vec::new();
    let mut i = 0;
    while i < units.len() {
        map.push((out.len(), i));
        let u = units[i] as u32;
        let (cp, n) = if (0xD800..0xDC00).contains(&u)
            && i + 1 < units.len()
            && (0xDC00..0xE000).contains(&(units[i + 1] as u32))
        {
            (
                0x10000 + ((u - 0xD800) << 10) + (units[i + 1] as u32 - 0xDC00),
                2,
            )
        } else {
            (u, 1)
        };
        // Encode as UTF-8 by hand, so a surrogate is three bytes.
        if cp < 0x80 {
            out.push(cp as u8);
        } else if cp < 0x800 {
            out.extend([0xC0 | (cp >> 6) as u8, 0x80 | (cp & 0x3F) as u8]);
        } else if cp < 0x10000 {
            out.extend([
                0xE0 | (cp >> 12) as u8,
                0x80 | ((cp >> 6) & 0x3F) as u8,
                0x80 | (cp & 0x3F) as u8,
            ]);
        } else {
            out.extend([
                0xF0 | (cp >> 18) as u8,
                0x80 | ((cp >> 12) & 0x3F) as u8,
                0x80 | ((cp >> 6) & 0x3F) as u8,
                0x80 | (cp & 0x3F) as u8,
            ]);
        }
        i += n;
    }
    map.push((out.len(), units.len()));
    (out, map)
}

/// The objects of a file that holds one a line between brackets, each line as it stands. The
/// standard library has no reader of JSON, and these files need none.
fn objects(path: &str) -> Vec<String> {
    fs::read_to_string(path)
        .unwrap()
        .lines()
        .map(str::trim)
        .filter(|l| l.starts_with('{'))
        .map(String::from)
        .collect()
}

/// The text of a string member of an object on one line, its `\uXXXX` escapes read as UTF-16.
fn text_field(line: &str, key: &str) -> String {
    let start = line
        .find(&format!("\"{key}\":\""))
        .unwrap_or_else(|| panic!("no member {key}"))
        + key.len()
        + 4;
    let mut units: Vec<u16> = Vec::new();
    let mut chars = line[start..].chars();
    while let Some(c) = chars.next() {
        match c {
            '"' => return String::from_utf16(&units).expect("a member that is a text"),
            '\\' => match chars.next() {
                Some('u') => {
                    let hex: String = chars.by_ref().take(4).collect();
                    units.push(u16::from_str_radix(&hex, 16).unwrap());
                }
                Some(other) => units.extend(other.encode_utf16(&mut [0; 2]).iter()),
                None => break,
            },
            c => units.extend(c.encode_utf16(&mut [0; 2]).iter()),
        }
    }
    panic!("a text with no end in {line}")
}

/// The integer of a member of an object on one line, or `None` where it has no such member.
fn number_field(line: &str, key: &str) -> Option<i64> {
    let start = line.find(&format!("\"{key}\":"))? + key.len() + 3;
    let digits: String = line[start..]
        .chars()
        .take_while(|c| *c == '-' || c.is_ascii_digit())
        .collect();
    Some(digits.parse().unwrap())
}

fn main() {
    let args: Vec<String> = std::env::args().collect();
    let mode = args[1].as_str();
    let out = fs::File::create(&args[2]).unwrap();
    let mut out = BufWriter::new(out);
    macro_rules! w { ($($t:tt)*) => { writeln!(out, $($t)*).unwrap() } }
    let us: Vec<Unicode> = UnicodeVersion::ALL
        .iter()
        .map(|v| Unicode::of(*v))
        .collect();
    let p = profiles();
    let c1: &[&[Script]] = &[&[Script::Latin, Script::Cyrillic]];
    let c2: &[&[Script]] = &[
        &[Script::Latin, Script::Greek],
        &[Script::Han, Script::Thai],
    ];
    let c3: &[&[Script]] = &[&[]];
    let bits = |f: &dyn Fn(RestrictionLevel) -> bool| -> String {
        RestrictionLevel::ALL.iter().map(|l| b(f(*l))).collect()
    };
    match mode {
        "version" => w!("{}", Unicode::latest().version().text()),
        "texts" => {
            let units = corpus(&args[3]);
            let texts: Vec<Option<String>> =
                units.iter().map(|u| String::from_utf16(u).ok()).collect();
            let n = texts.len();
            for (i, t) in texts.iter().enumerate() {
                let Some(t) = t else {
                    w!("{i} forms unasked");
                    w!("{i} isnorm unasked");
                    w!("{i} direct unasked");
                    for k in 0..us.len() {
                        w!("{i} v{k} skel unasked");
                        w!("{i} v{k} level unasked");
                        for j in 0..p.len() {
                            w!("{i} v{k} p{j} unasked");
                        }
                    }
                    for j in 0..p.len() {
                        w!("{i} p{j} unasked");
                    }
                    w!("{i} joiner unasked");
                    w!("{i} confusable unasked");
                    if i % 7 == 0 {
                        for size in [5, 24] {
                            for k in 0..us.len() {
                                w!("{i} v{k} collision{size} unasked");
                            }
                        }
                    }
                    continue;
                };
                let t = t.as_str();
                w!(
                    "{i} forms {}",
                    FORMS
                        .iter()
                        .map(|f| hex(&f.apply(t)))
                        .collect::<Vec<_>>()
                        .join(" | ")
                );
                w!(
                    "{i} isnorm {}",
                    FORMS
                        .iter()
                        .map(|f| b(f.is_normalized(t)))
                        .collect::<String>()
                );
                w!(
                    "{i} direct {} {}",
                    FORMS[1..]
                        .iter()
                        .map(|f| hex(&f.apply(t)))
                        .collect::<Vec<_>>()
                        .join(" | "),
                    b(Normalization::Nfc.is_normalized(t))
                );
                for (k, u) in us.iter().enumerate() {
                    w!("{i} v{k} skel {}", hex(&u.skeleton(t)));
                    w!(
                        "{i} v{k} level {} {} {} {} {} [{}]",
                        level_name(u.restriction_level(t)),
                        bits(&|l| u.admits(l, t)),
                        bits(&|l| u.admits_also(l, t, c1)),
                        bits(&|l| u.admits_also(l, t, c2)),
                        bits(&|l| u.admits_also(l, t, c3)),
                        scr(&u.scripts(t))
                    );
                    for (j, pj) in p.iter().enumerate() {
                        w!(
                            "{i} v{k} p{j} {} {} {}",
                            viol(t, u.restricted_character(t, pj)),
                            level_name(u.restriction_level_in(t, pj)),
                            bits(&|l| u.admits_in(l, t, pj))
                        );
                    }
                }
                let tu: Vec<u16> = t.encode_utf16().collect();
                for (j, pj) in p.iter().enumerate() {
                    // An end from every UTF-16 index; one between the halves of a pair is itself.
                    let mut ends = Vec::new();
                    let mut byte = 0;
                    let mut ui = 0;
                    for c in t.chars() {
                        let e = pj.identifier_end(t, byte);
                        ends.push(u16_at(t, e));
                        if c.len_utf16() == 2 {
                            ends.push(ui + 1);
                        }
                        ui += c.len_utf16();
                        byte += c.len_utf8();
                    }
                    ends.push(u16_at(t, pj.identifier_end(t, t.len())));
                    assert_eq!(ends.len(), tu.len() + 1);
                    w!(
                        "{i} p{j} {} ends {}",
                        viol(t, pj.violation(t)),
                        ends.iter()
                            .map(|e| e.to_string())
                            .collect::<Vec<_>>()
                            .join(",")
                    );
                }
                let nfc = Normalization::Nfc.apply(t);
                let mut jp = String::new();
                for (at, c) in nfc.char_indices() {
                    jp.push_str(b(joiner_permitted(&nfc, at)));
                    if c.len_utf16() == 2 {
                        jp.push('0');
                    }
                }
                w!("{i} joiner {jp}");
                match &texts[(i + 1) % n] {
                    Some(other) => w!(
                        "{i} confusable {}",
                        us.iter()
                            .map(|u| b(u.confusable(t, other)))
                            .collect::<String>()
                    ),
                    None => w!("{i} confusable unasked"),
                }
                if i % 7 == 0 {
                    for size in [5usize, 24] {
                        let names: Vec<Option<&str>> = (0..size)
                            .map(|k| texts[(i + k * 3) % n].as_deref())
                            .collect();
                        for (k, u) in us.iter().enumerate() {
                            if names.iter().any(|x| x.is_none()) {
                                w!("{i} v{k} collision{size} unasked");
                                continue;
                            }
                            let names: Vec<&str> = names.iter().map(|x| x.unwrap()).collect();
                            let c = u.first_collision(names.iter());
                            let mut scope = u.confusable_scope();
                            let log: Vec<String> = names
                                .iter()
                                .map(|nm| {
                                    let look = scope.look_alike(nm).map(hex);
                                    let added = scope.add(nm);
                                    format!(
                                        "{}/{}/{}",
                                        look.unwrap_or_else(|| "-".into()),
                                        added.map_or("-".into(), |a| format!(
                                            "{}>{}",
                                            hex(&a.first),
                                            hex(&a.second)
                                        )),
                                        scope.len()
                                    )
                                })
                                .collect();
                            w!(
                                "{i} v{k} collision{size} {} ; {}",
                                c.map_or("-".into(), |c| format!(
                                    "{} > {}",
                                    hex(&c.first),
                                    hex(&c.second)
                                )),
                                log.join(" ; ")
                            );
                        }
                    }
                }
            }
        }
        "incoherence" => {
            let base = |s: &str| match s {
                "XID" => Base::Xid,
                "ID" => Base::Id,
                "ASCII" => Base::Ascii,
                "NONE" => Base::None,
                _ => panic!("a base the driver does not know: {s}"),
            };
            for (i, line) in objects(&args[4]).iter().enumerate() {
                let g = |key: &str| text_field(line, key);
                let r = IdentifierProfile::builder()
                    .start_base(base(&g("start")))
                    .continue_base(base(&g("cont")))
                    .start_add(&g("startAdd"))
                    .continue_add(&g("continueAdd"))
                    .medial(&g("medial"))
                    .exclude(&g("exclude"))
                    .build();
                match r {
                    Ok(_) => w!("{i} ok "),
                    Err(e) => w!(
                        "{i} refused {}",
                        e.violations()
                            .iter()
                            .map(|v| {
                                format!(
                                    "{}@{}:{}",
                                    v.rule.name(),
                                    v.index.map_or(-1i64, |i| i as i64),
                                    v.code_point.map_or(-1i64, |c| c as i64)
                                )
                            })
                            .collect::<Vec<_>>()
                            .join(" ; ")
                    ),
                }
            }
        }
        "codepoints" => {
            let mut runs = |name: &str, f: &dyn Fn(char) -> String| {
                let val = |cp: u32| char::from_u32(cp).map_or_else(|| "unasked".to_string(), f);
                let mut start = 0u32;
                let mut value = val(0);
                for cp in 1..=0x110000u32 {
                    let v = if cp == 0x110000 { None } else { Some(val(cp)) };
                    if v.as_ref() != Some(&value) {
                        writeln!(out, "{name} {:x} {:x} {}", start, cp - 1, value).unwrap();
                        start = cp;
                        if let Some(v) = v {
                            value = v;
                        }
                    }
                }
            };
            let same = |c: char, t: &str| {
                let mut buf = [0u8; 4];
                if t == c.encode_utf8(&mut buf) {
                    "=".to_string()
                } else {
                    hex(t)
                }
            };
            runs("xids", &|c| b(is_xid_start(c)).into());
            runs("xidc", &|c| b(is_xid_continue(c)).into());
            runs("ids", &|c| b(is_id_start(c)).into());
            runs("idc", &|c| b(is_id_continue(c)).into());
            runs("di", &|c| b(is_default_ignorable(c)).into());
            runs("ws", &|c| b(is_whitespace(c)).into());
            runs("pws", &|c| b(is_pattern_whitespace(c)).into());
            runs("jt", &|c| jt_name(joining_type(c)).into());
            runs("vir", &|c| b(is_virama(c)).into());
            for (k, u) in us.iter().enumerate() {
                runs(&format!("allowed{k}"), &|c| {
                    b(u.is_identifier_allowed(c)).into()
                });
            }
            runs("script", &|c| Script::of(c).name().to_uppercase());
            for (k, u) in us.iter().enumerate() {
                runs(&format!("scx{k}"), &|c| scr(u.script_extensions(c)));
            }
            for (k, u) in us.iter().enumerate() {
                runs(&format!("skel{k}"), &|c| {
                    same(c, &u.skeleton(c.encode_utf8(&mut [0; 4])))
                });
            }
            for (k, u) in us.iter().enumerate() {
                runs(&format!("level{k}"), &|c| {
                    level_name(u.restriction_level(c.encode_utf8(&mut [0; 4]))).into()
                });
            }
            for (name, f) in [
                ("nfkccf", Normalization::NfkcCasefold),
                ("nfc", Normalization::Nfc),
                ("nfd", Normalization::Nfd),
                ("nfkc", Normalization::Nfkc),
                ("nfkd", Normalization::Nfkd),
            ] {
                runs(name, &|c| same(c, &f.apply(c.encode_utf8(&mut [0; 4]))));
            }
            for (j, pj) in p.iter().enumerate() {
                runs(&format!("p{j}"), &|c| {
                    format!(
                        "{}{}{}{}{}",
                        b(pj.is_start(c)),
                        b(pj.is_continue(c)),
                        b(pj.is_medial(c)),
                        b(pj.is_identifier_character(c)),
                        b(pj.adds(c))
                    )
                });
            }
        }
        "parser" => {
            let answers = |parser: &IdentifierParser, units: &[u16]| -> String {
                let (bytes, map) = wtf8(units);
                // The index of a byte in code points of the text, which holds one for each character,
                // a lone surrogate being one.
                let code_points = |byte: usize| {
                    map.iter()
                        .position(|(b, _)| *b == byte)
                        .expect("a character's start")
                };
                let fmt = |r: &Result<Cow<str>, IdentifierParserError>| -> String {
                    match r {
                        Ok(v) => format!("= {}", hex(v)),
                        Err(IdentifierParserError::Syntax { rule, index, .. }) => {
                            format!("{}@{}", rule.name(), code_points(*index))
                        }
                        Err(IdentifierParserError::Constraint { constraint, .. }) => match constraint {
                            Constraint::MinLength => "MIN_LENGTH".into(),
                            Constraint::MaxLength => "MAX_LENGTH".into(),
                            _ => panic!("a constraint the driver does not know"),
                        },
                        Err(IdentifierParserError::Limit { limit, index, .. }) => {
                            format!("{}@{}", limit.name(), code_points(*index))
                        }
                        Err(_) => panic!("an error the driver does not know"),
                    }
                };
                let r = parser.parse(&bytes[..]);
                let parsed = fmt(&r);
                // The text judged: the value, or the text. A lone surrogate, which no &str holds,
                // is asked as U+FFFD: of three bytes too, and like it of no context's classes. A
                // refusal holds no value, so the form of the text is the value of a refusal of its
                // syntax, but for a text with a lone surrogate.
                let judged: String = match &r {
                    Ok(v) => v.to_string(),
                    Err(IdentifierParserError::Syntax { .. })
                        if std::str::from_utf8(&bytes).is_ok() =>
                    {
                        parser
                            .profile()
                            .normalization()
                            .apply(&String::from_utf16_lossy(units))
                            .to_string()
                    }
                    _ => String::from_utf16_lossy(units),
                };
                let mut joiners = String::new();
                for (at, c) in judged.char_indices() {
                    if c == ZWNJ || c == ZWJ {
                        joiners.push_str(b(joiner_permitted(&judged, at)));
                    }
                }
                let tried = parser
                    .parse(&bytes[..])
                    .ok()
                    .map_or("-".into(), |v| format!("= {}", hex(&v)));
                let valid = parser.parse(&bytes[..]).is_ok();
                let refusal = match parser.parse(&bytes[..]) {
                    Ok(_) => "-".to_string(),
                    e => fmt(&e),
                };
                format!("{parsed} | {tried} | {} | {refusal} | {joiners}", b(valid))
            };
            for (row, line) in objects(&args[5]).iter().enumerate() {
                let mut units: Vec<u16> = Vec::new();
                for run in text_field(line, "text")
                    .split(' ')
                    .filter(|r| !r.is_empty())
                {
                    let (u, count) = run.split_once('*').unwrap();
                    let us: Vec<u16> = u
                        .split('.')
                        .map(|h| u16::from_str_radix(h, 16).unwrap())
                        .collect();
                    for _ in 0..count.parse::<usize>().unwrap() {
                        units.extend(&us);
                    }
                }
                let profile = number_field(line, "profile").expect("a row names its profile");
                let mut builder = IdentifierParser::builder(p[profile as usize].clone());
                // A length is a 32-bit integer of the row's. A `usize` holds no negative one, so no
                // parser can be made of it.
                let mut ok = true;
                for (key, least) in [("minLength", true), ("maxLength", false)] {
                    if let Some(v) = number_field(line, key) {
                        if v < 0 {
                            ok = false;
                        } else if least {
                            builder = builder.min_length(v as usize);
                        } else {
                            builder = builder.max_length(v as usize);
                        }
                    }
                }
                let parser = if ok { builder.build().ok() } else { None };
                match parser {
                    None => w!("length {row} no parser"),
                    Some(parser) => w!("length {row} {}", answers(&parser, &units)),
                }
            }
            let parsers: Vec<IdentifierParser> = p
                .iter()
                .map(|pj| IdentifierParser::builder(pj.clone()).build().unwrap())
                .collect();
            for (i, t) in corpus(&args[3]).iter().enumerate() {
                for (j, parser) in parsers.iter().enumerate() {
                    w!("{i} p{j} {}", answers(parser, t));
                }
            }
        }
        _ => panic!("no such mode"),
    }
    out.flush().unwrap();
}
