// The Go port's driver: what conformance/README.md asks of every port, answered by the built library.
//
//	driver <mode> <output file> <corpus.txt> <declarations.json> <lengths.json>
//
// <mode> is version, texts, incoherence, codepoints or parser. A Go string is bytes, and the output is in
// UTF-16: each text it reads is made into a Go string, each it writes and each index is made UTF-16
// again, but a parser's refusal, whose index is written in code points of the text.
// A lone surrogate is the three bytes that UTF-8 would give it, and is read as the surrogate again.
package main

import (
	"bufio"
	"encoding/json"
	"errors"
	"fmt"
	"os"
	"sort"
	"strconv"
	"strings"
	"unicode/utf8"

	identifier "ltr8.io/unicode-identifier"
)

var out *bufio.Writer

func w(format string, args ...any) { fmt.Fprintf(out, format+"\n", args...) }

// fromUnits makes UTF-16 code units a Go string, a lone surrogate as the three bytes of its UTF-8.
func fromUnits(units []uint16) string {
	var b []byte
	for i := 0; i < len(units); i++ {
		u := rune(units[i])
		switch {
		case u >= 0xd800 && u < 0xdc00 && i+1 < len(units) && units[i+1] >= 0xdc00 && units[i+1] < 0xe000:
			b = utf8.AppendRune(b, 0x10000+(u-0xd800)<<10+rune(units[i+1])-0xdc00)
			i++
		case u >= 0xd800 && u < 0xe000:
			b = append(b, 0xed, 0x80|byte(u>>6)&0x3f, 0x80|byte(u)&0x3f)
		default:
			b = utf8.AppendRune(b, u)
		}
	}
	return string(b)
}

// surrogateAt is the surrogate that the three bytes at i are, or -1.
func surrogateAt(s string, i int) rune {
	if i+3 <= len(s) && s[i] == 0xed && s[i+1] >= 0xa0 && s[i+1] <= 0xbf && s[i+2] >= 0x80 && s[i+2] <= 0xbf {
		return rune(0xd000) | rune(s[i+1]&0x3f)<<6 | rune(s[i+2]&0x3f)
	}
	return -1
}

// A mapping holds, for a Go string, where each of its UTF-16 code units begins.
type mapping struct {
	units []uint16
	at    []int // The byte where unit u is a character's start, or -1 between the halves of a pair; one more than the units.
	byteU []int // The unit number of each byte index, which a byte inside a character takes the character's.
}

func mapOf(s string) *mapping {
	m := &mapping{byteU: make([]int, len(s)+1)}
	for i := 0; i < len(s); {
		m.byteU[i] = len(m.units)
		if sur := surrogateAt(s, i); sur >= 0 {
			m.at = append(m.at, i)
			m.units = append(m.units, uint16(sur))
			for k := 1; k < 3; k++ {
				m.byteU[i+k] = len(m.units) - 1
			}
			i += 3
			continue
		}
		r, size := utf8.DecodeRuneInString(s[i:])
		if r == utf8.RuneError && size == 1 {
			// A byte that is no UTF-8 and no surrogate: the replacement character, which no text of the corpus holds.
			m.at = append(m.at, i)
			m.units = append(m.units, 0xfffd)
			i++
			continue
		}
		for k := 1; k < size; k++ {
			m.byteU[i+k] = len(m.units)
		}
		if r >= 0x10000 {
			m.at = append(m.at, i, -1)
			r -= 0x10000
			m.units = append(m.units, uint16(0xd800+r>>10), uint16(0xdc00+r&0x3ff))
		} else {
			m.at = append(m.at, i)
			m.units = append(m.units, uint16(r))
		}
		i += size
	}
	m.byteU[len(s)] = len(m.units)
	m.at = append(m.at, len(s))
	return m
}

func hex(s string) string {
	units := mapOf(s).units
	if len(units) == 0 {
		return "-"
	}
	parts := make([]string, len(units))
	for i, u := range units {
		parts[i] = strconv.FormatUint(uint64(u), 16)
	}
	return strings.Join(parts, " ")
}

func b01(b bool) string {
	if b {
		return "1"
	}
	return "0"
}

var versions = identifier.Versions()
var unicodes []*identifier.Unicode

var forms = []identifier.Normalization{identifier.NoNormalization, identifier.NFC, identifier.NFD, identifier.NFKC, identifier.NFKD,
	identifier.NFKCCasefold, identifier.ASCIICasefold}

var levels = []identifier.RestrictionLevel{identifier.ASCIIOnly, identifier.SingleScript, identifier.HighlyRestrictive,
	identifier.ModeratelyRestrictive, identifier.MinimallyRestrictive, identifier.Unrestricted}

var profiles []identifier.Profile

func profile(o identifier.ProfileOptions) identifier.Profile {
	p, err := identifier.NewProfile(o)
	if err != nil {
		panic(err)
	}
	return p
}

func init() {
	for _, v := range versions {
		unicodes = append(unicodes, identifier.Of(v))
	}
	profiles = []identifier.Profile{
		profile(identifier.ProfileOptions{}),
		profile(identifier.ProfileOptions{StartAdd: "_", Normalization: identifier.NFKCCasefold}),
		profile(identifier.ProfileOptions{StartBase: identifier.ASCII, ContinueBase: identifier.ASCII, Medial: "-."}),
		profile(identifier.ProfileOptions{StartBase: identifier.NoBase, ContinueBase: identifier.NoBase, StartAdd: "$", ContinueAdd: "$0", Medial: "."}),
		profile(identifier.ProfileOptions{StartBase: identifier.ID, ContinueBase: identifier.ID, Exclude: "_", Normalization: identifier.NFD}),
		profile(identifier.ProfileOptions{Medial: " ", Normalization: identifier.NoNormalization}),
		profile(identifier.ProfileOptions{ContinueAdd: "\u01c0-", Normalization: identifier.NFKC}),
	}
}

// viol writes a violation of text as RULE@index:codePoint, with the index in UTF-16 code units.
func viol(text string, v identifier.Violation, ok bool) string {
	if !ok {
		return "-"
	}
	index, cp := -1, int(v.CodePoint)
	if v.Index >= 0 {
		index = mapOf(text).byteU[v.Index]
		if s := surrogateAt(text, v.Index); s >= 0 {
			cp = int(s)
		}
	}
	return fmt.Sprintf("%s@%d:%d", v.Rule, index, cp)
}

func scr(scripts []identifier.Script) string {
	names := make([]string, len(scripts))
	for i, s := range scripts {
		names[i] = strings.ToUpper(string(s))
	}
	sort.Strings(names)
	return strings.Join(names, ",")
}

func readCorpus(path string) []string {
	data, err := os.ReadFile(path)
	if err != nil {
		panic(err)
	}
	var texts []string
	for _, line := range strings.Split(string(data), "\n") {
		if line == "" {
			continue
		}
		if line == "-" {
			texts = append(texts, "")
			continue
		}
		var units []uint16
		for _, h := range strings.Split(line, " ") {
			n, err := strconv.ParseUint(h, 16, 16)
			if err != nil {
				panic(err)
			}
			units = append(units, uint16(n))
		}
		texts = append(texts, fromUnits(units))
	}
	return texts
}

func main() {
	mode, output := os.Args[1], os.Args[2]
	f, err := os.Create(output)
	if err != nil {
		panic(err)
	}
	out = bufio.NewWriterSize(f, 1<<20)
	defer func() {
		if err := out.Flush(); err != nil {
			panic(err)
		}
		f.Close()
	}()
	switch mode {
	case "version":
		w("%s", identifier.Runtime().Version())
	case "texts":
		texts(readCorpus(os.Args[3]))
	case "incoherence":
		incoherence(os.Args[4])
	case "codepoints":
		codepoints()
	case "parser":
		parser(readCorpus(os.Args[3]), os.Args[5])
	default:
		panic("no such mode: " + mode)
	}
}

func bits(f func(l identifier.RestrictionLevel) bool) string {
	var b strings.Builder
	for _, l := range levels {
		b.WriteString(b01(f(l)))
	}
	return b.String()
}

func texts(all []string) {
	c1 := [][]identifier.Script{{"Latin", "Cyrillic"}}
	c2 := [][]identifier.Script{{"Latin", "Greek"}, {"Han", "Thai"}}
	c3 := [][]identifier.Script{{}}
	for i, t := range all {
		parts := make([]string, len(forms))
		norm := make([]string, len(forms))
		for j, form := range forms {
			parts[j] = hex(form.Apply(t))
			norm[j] = b01(form.IsNormalized(t))
		}
		w("%d forms %s", i, strings.Join(parts, " | "))
		w("%d isnorm %s", i, strings.Join(norm, ""))
		w("%d direct %s | %s | %s | %s | %s | %s %s", i, hex(identifier.NFC.Apply(t)), hex(identifier.NFD.Apply(t)),
			hex(identifier.NFKC.Apply(t)), hex(identifier.NFKD.Apply(t)), hex(identifier.NFKCCasefold.Apply(t)),
			hex(identifier.ASCIICasefold.Apply(t)), b01(identifier.NFC.IsNormalized(t)))
		for k, u := range unicodes {
			w("%d v%d skel %s", i, k, hex(u.Skeleton(t)))
			w("%d v%d level %s %s %s %s %s [%s]", i, k, u.RestrictionLevel(t),
				bits(func(l identifier.RestrictionLevel) bool { return u.Admits(l, t) }),
				bits(func(l identifier.RestrictionLevel) bool { return u.AdmitsAlso(l, t, c1) }),
				bits(func(l identifier.RestrictionLevel) bool { return u.AdmitsAlso(l, t, c2) }),
				bits(func(l identifier.RestrictionLevel) bool { return u.AdmitsAlso(l, t, c3) }), scr(u.Scripts(t)))
			for j, p := range profiles {
				v, ok := u.RestrictedCharacter(t, p)
				w("%d v%d p%d %s %s %s", i, k, j, viol(t, v, ok), u.RestrictionLevelIn(t, p),
					bits(func(l identifier.RestrictionLevel) bool { return u.AdmitsIn(l, t, p) }))
			}
		}
		m := mapOf(t)
		for j, p := range profiles {
			ends := make([]string, 0, len(m.units)+1)
			for u := 0; u <= len(m.units); u++ {
				if m.at[u] < 0 {
					ends = append(ends, strconv.Itoa(u))
				} else {
					ends = append(ends, strconv.Itoa(m.byteU[p.IdentifierEnd(t, m.at[u])]))
				}
			}
			v, ok := p.Violation(t)
			w("%d p%d %s ends %s", i, j, viol(t, v, ok), strings.Join(ends, ","))
		}
		n := identifier.NFC.Apply(t)
		nm := mapOf(n)
		var jp strings.Builder
		for u := range nm.units {
			jp.WriteString(b01(nm.at[u] >= 0 && identifier.JoinerPermitted(n, nm.at[u])))
		}
		w("%d joiner %s", i, jp.String())
		other := all[(i+1)%len(all)]
		var conf strings.Builder
		for _, u := range unicodes {
			conf.WriteString(b01(u.Confusable(t, other)))
		}
		w("%d confusable %s", i, conf.String())
		if i%7 == 0 {
			for _, size := range []int{5, 24} {
				names := make([]string, 0, size)
				for k := 0; k < size; k++ {
					names = append(names, all[(i+k*3)%len(all)])
				}
				for k, u := range unicodes {
					first := "-"
					if c, ok := u.FirstCollision(names); ok {
						first = hex(c.First) + " > " + hex(c.Second)
					}
					scope := u.NewConfusableScope()
					steps := make([]string, 0, len(names))
					for _, name := range names {
						look := "-"
						if l, ok := scope.LookAlike(name); ok {
							look = hex(l)
						}
						added := "-"
						if c, ok := scope.Add(name); ok {
							added = hex(c.First) + ">" + hex(c.Second)
						}
						steps = append(steps, fmt.Sprintf("%s/%s/%d", look, added, scope.Len()))
					}
					w("%d v%d collision%d %s ; %s", i, k, size, first, strings.Join(steps, " ; "))
				}
			}
		}
	}
}

func incoherence(path string) {
	data, err := os.ReadFile(path)
	if err != nil {
		panic(err)
	}
	var decls []struct {
		Start, Cont, StartAdd, ContinueAdd, Medial, Exclude string
	}
	if err := json.Unmarshal(data, &decls); err != nil {
		panic(err)
	}
	bases := map[string]identifier.Base{"XID": identifier.XID, "ID": identifier.ID, "ASCII": identifier.ASCII, "NONE": identifier.NoBase}
	for i, d := range decls {
		_, err := identifier.NewProfile(identifier.ProfileOptions{StartBase: bases[d.Start], ContinueBase: bases[d.Cont],
			StartAdd: d.StartAdd, ContinueAdd: d.ContinueAdd, Medial: d.Medial, Exclude: d.Exclude})
		built, list := "ok", []string{}
		var pe *identifier.ProfileError
		switch {
		case err == nil:
		case errors.As(err, &pe):
			built = "refused"
			for _, v := range pe.Violations {
				list = append(list, viol("", v, true))
			}
		default:
			built = fmt.Sprintf("other:%T", err)
		}
		w("%d %s %s", i, built, strings.Join(list, " ; "))
	}
}

func codepoints() {
	b := func(x bool) string { return b01(x) }
	text := func(cp int) string {
		return fromUnits(func() []uint16 {
			if cp >= 0xd800 && cp < 0xe000 {
				return []uint16{uint16(cp)}
			}
			return utf16Of(rune(cp))
		}())
	}
	same := func(cp int, t string) string {
		if t == text(cp) {
			return "="
		}
		return hex(t)
	}
	runs := func(name string, f func(cp int) string) {
		start, value := 0, f(0)
		for cp := 1; cp <= 0x110000; cp++ {
			v := "\x00"
			if cp < 0x110000 {
				v = f(cp)
			}
			if v != value {
				w("%s %x %x %s", name, start, cp-1, value)
				start, value = cp, v
			}
		}
	}
	rune_ := func(cp int) rune { return rune(cp) }
	runs("xids", func(cp int) string { return b(identifier.IsXIDStart(rune_(cp))) })
	runs("xidc", func(cp int) string { return b(identifier.IsXIDContinue(rune_(cp))) })
	runs("ids", func(cp int) string { return b(identifier.IsIDStart(rune_(cp))) })
	runs("idc", func(cp int) string { return b(identifier.IsIDContinue(rune_(cp))) })
	runs("di", func(cp int) string { return b(identifier.IsDefaultIgnorable(rune_(cp))) })
	runs("ws", func(cp int) string { return b(identifier.IsWhitespace(rune_(cp))) })
	runs("pws", func(cp int) string { return b(identifier.IsPatternWhitespace(rune_(cp))) })
	runs("jt", func(cp int) string { return identifier.JoiningTypeOf(rune_(cp)).String() })
	runs("vir", func(cp int) string { return b(identifier.IsVirama(rune_(cp))) })
	for k, u := range unicodes {
		runs(fmt.Sprintf("allowed%d", k), func(cp int) string { return b(u.IsIdentifierAllowed(rune_(cp))) })
	}
	runs("script", func(cp int) string { return strings.ToUpper(string(identifier.ScriptOf(rune_(cp)))) })
	for k, u := range unicodes {
		runs(fmt.Sprintf("scx%d", k), func(cp int) string { return scr(u.ScriptExtensions(rune_(cp))) })
	}
	for k, u := range unicodes {
		runs(fmt.Sprintf("skel%d", k), func(cp int) string { return same(cp, u.Skeleton(text(cp))) })
	}
	for k, u := range unicodes {
		runs(fmt.Sprintf("level%d", k), func(cp int) string { return u.RestrictionLevel(text(cp)).String() })
	}
	runs("nfkccf", func(cp int) string { return same(cp, identifier.NFKCCasefold.Apply(text(cp))) })
	runs("nfc", func(cp int) string { return same(cp, identifier.NFC.Apply(text(cp))) })
	runs("nfd", func(cp int) string { return same(cp, identifier.NFD.Apply(text(cp))) })
	runs("nfkc", func(cp int) string { return same(cp, identifier.NFKC.Apply(text(cp))) })
	runs("nfkd", func(cp int) string { return same(cp, identifier.NFKD.Apply(text(cp))) })
	for j, p := range profiles {
		runs(fmt.Sprintf("p%d", j), func(cp int) string {
			r := rune_(cp)
			return b(p.IsStart(r)) + b(p.IsContinue(r)) + b(p.IsMedial(r)) + b(p.IsIdentifierCharacter(r)) + b(p.Adds(r))
		})
	}
}

func utf16Of(r rune) []uint16 {
	if r >= 0x10000 {
		r -= 0x10000
		return []uint16{uint16(0xd800 + r>>10), uint16(0xdc00 + r&0x3ff)}
	}
	return []uint16{uint16(r)}
}

// codePoints is the number of code points of the text before a byte, a lone surrogate being one. A byte that no
// character starts at is a defect of the port, and the driver stops on it.
func codePoints(text string, byteIndex int) int {
	count, i := 0, 0
	for ; i < byteIndex; count++ {
		if surrogateAt(text, i) >= 0 {
			i += 3
			continue
		}
		_, size := utf8.DecodeRuneInString(text[i:])
		i += size
	}
	if i != byteIndex {
		panic(fmt.Sprintf("the index %d is inside a character", byteIndex))
	}
	return count
}

// holdsSurrogate is whether a text holds a surrogate, which is three bytes of it.
func holdsSurrogate(text string) bool {
	for i := 0; i < len(text); i++ {
		if surrogateAt(text, i) >= 0 {
			return true
		}
	}
	return false
}

// refused is the refusal of a text as the comparison writes it: the rule and the index in code points of the text.
func refused(text string, err error) string {
	var pe *identifier.SyntaxError
	var ce *identifier.ConstraintError
	var le *identifier.LimitError
	switch {
	case errors.As(err, &ce):
		return strings.ToUpper(strings.ReplaceAll(strings.ToLower(ce.Constraint.String()), " ", "_"))
	case errors.As(err, &le):
		return fmt.Sprintf("%s@%d", le.Limit, codePoints(text, le.Index))
	case errors.As(err, &pe):
		return fmt.Sprintf("%s@%d", pe.Rule, codePoints(text, pe.Index))
	}
	panic(err)
}

// answers is the line of one text: what each entry point answers, and where the text judged has a joiner, if
// it is permitted.
func answers(p identifier.Parser, t string) string {
	judged := t
	var parsed string
	value, err := p.Parse(t)
	var pe *identifier.SyntaxError
	switch {
	case err == nil:
		judged, parsed = value, "= "+hex(value)
	case errors.As(err, &pe):
		// The refusal holds no value: the form of the text is the value judged, but for a text with a lone surrogate.
		if !holdsSurrogate(t) {
			judged = p.Profile().Normalization().Apply(t)
		}
		parsed = refused(t, err)
	default:
		parsed = refused(t, err)
	}
	var joiners strings.Builder
	for i, r := range judged {
		if r == identifier.ZWNJ || r == identifier.ZWJ {
			joiners.WriteString(b01(identifier.JoinerPermitted(judged, i)))
		}
	}
	tried := "-"
	if err == nil {
		tried = "= " + hex(value)
	}
	refusal := "-"
	if err != nil {
		refusal = refused(t, err)
	}
	return strings.Join([]string{parsed, tried, b01(p.Valid(t)), refusal, joiners.String()}, " | ")
}

func parser(all []string, lengths string) {
	data, err := os.ReadFile(lengths)
	if err != nil {
		panic(err)
	}
	var rows []struct {
		Profile   int
		Text      string
		MinLength *int
		MaxLength *int
	}
	if err := json.Unmarshal(data, &rows); err != nil {
		panic(err)
	}
	for row, r := range rows {
		var units []uint16
		for _, run := range strings.Fields(r.Text) {
			unit, count, _ := strings.Cut(run, "*")
			n, _ := strconv.Atoi(count)
			var one []uint16
			for _, h := range strings.Split(unit, ".") {
				v, err := strconv.ParseUint(h, 16, 16)
				if err != nil {
					panic(err)
				}
				one = append(one, uint16(v))
			}
			for k := 0; k < n; k++ {
				units = append(units, one...)
			}
		}
		t := fromUnits(units)
		o := identifier.ParserOptions{}
		if r.MinLength != nil {
			o.MinLength = *r.MinLength
		}
		if r.MaxLength != nil {
			o.MaxLength = *r.MaxLength
		}
		p, err := identifier.NewParser(profiles[r.Profile], o)
		if err != nil {
			w("length %d no parser", row)
			continue
		}
		w("length %d %s", row, answers(p, t))
	}
	parsers := make([]identifier.Parser, len(profiles))
	for j, p := range profiles {
		parsers[j], err = identifier.NewParser(p, identifier.ParserOptions{})
		if err != nil {
			panic(err)
		}
	}
	for i, t := range all {
		for j, p := range parsers {
			w("%d p%d %s", i, j, answers(p, t))
		}
	}
}
