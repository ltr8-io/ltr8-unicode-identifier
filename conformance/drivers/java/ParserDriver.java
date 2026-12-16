// The Java port's driver for the mode `parser`: what conformance/README.md asks of a parser of identifiers.
//
//   java -cp <port directory>/build/classes/java/main ParserDriver.java <output file> <corpus.txt> <lengths.json>
//
// It is a file of its own, since Driver.java is compiled against a port that has no parser too: run.sh runs this one
// only where the port has the class. Its profiles are Driver.java's: one that differed would be a difference from the
// other port's answers.
import io.ltr8.unicode.identifier.*;
import io.ltr8.unicode.identifier.IdentifierProfile.Base;
import java.io.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.util.*;
import java.util.regex.*;

public class ParserDriver {
    static final IdentifierProfile[] P = {
            Unicode.identifierProfile().build(),
            Unicode.identifierProfile().startAdd("_").normalization(Normalization.NFKC_CASEFOLD).build(),
            Unicode.identifierProfile().base(Base.ASCII).medial("-.").build(),
            Unicode.identifierProfile().base(Base.NONE).startAdd("$").continueAdd("$0").medial(".").build(),
            Unicode.identifierProfile().base(Base.ID).exclude("_").normalization(Normalization.NFD).build(),
            Unicode.identifierProfile().medial(" ").normalization(Normalization.NONE).build(),
            Unicode.identifierProfile().continueAdd("ǀ-").normalization(Normalization.NFKC).build(),
    };

    static String hex(String t) {
        if (t.isEmpty()) return "-";
        StringBuilder b = new StringBuilder();
        for (int i = 0; i < t.length(); i++) { if (i > 0) b.append(' '); b.append(Integer.toHexString(t.charAt(i))); }
        return b.toString();
    }

    /** A refusal as the comparison writes it: the rule and the index in code points of the text, which holds one for each character. */
    static String refused(Object rule, String text, int units) {
        // An index that splits a pair is a defect of the port, and the driver stops on it.
        if (units > 0 && units < text.length() && Character.isLowSurrogate(text.charAt(units))
                && Character.isHighSurrogate(text.charAt(units - 1))) {
            throw new IllegalStateException("the index " + units + " splits a pair");
        }
        return rule + "@" + text.codePointCount(0, units);
    }

    /** What the refusal functions saw of the last text: the value judged, and the value the parse is held to. */
    static String judged, expected;

    /** The reason and the index in code points of the text that the last refusal function saw, as {@link #thrown} writes them. */
    static String seen;

    /** The refusal's functions, which write a refusal as the comparison writes it. Every index is into the text. */
    static final IdentifierRefusal<String> WRITING = IdentifierRefusal.of(
            (text, from, to, rule, index, value, valueIndex) -> {
                String read = text.subSequence(from, to).toString();
                judged = value.orElse(read);
                seen = refused(rule, read, index - from);
                return seen;
            },
            (text, from, to, constraint, bound) -> {
                seen = constraint.toString();
                return seen;
            },
            (text, from, to, limit, bound, index) -> {
                seen = refused(limit, text.subSequence(from, to).toString(), index - from);
                return seen;
            });

    /** What an exception holds of the text, as {@link #WRITING} writes a refusal: the reason, and an index into the text. */
    static String thrown(IdentifierParserException e, String text) {
        if (e instanceof IdentifierSyntaxException s) return refused(s.rule(), text, s.index());
        if (e instanceof IdentifierConstraintException c) return c.constraint().toString();
        IdentifierLimitException l = (IdentifierLimitException) e;
        return refused(l.limit(), text, l.index());
    }

    /** The three parsers of a row: one that throws, one that writes what it reads, and one held to a value. */
    record Parsers(IdentifierParser<String> plain, IdentifierParser<String> writing, IdentifierParser<String> held) {
        static Parsers of(IdentifierParser.Builder<String> b) {
            IdentifierValue<String> read = (text, from, to, v) -> "= " + hex(v);
            IdentifierValue<String> hold = (text, from, to, v) ->
                    v.equals(expected) && text.subSequence(from, to).toString().equals(TEXT) ? "-" : "= " + hex(v);
            return new Parsers(b.build(), b.reading(read, WRITING).build(), b.reading(hold, WRITING).build());
        }
    }

    static String TEXT;

    /**
     * The refusal of a text without an exception, "-" where it reads. A range of a larger text is read as well, and an
     * index into that is written as one into the text, so that a read of a range is held to the whole text's. The halves
     * of a surrogate pair stand on either side of the range, where a read past it would meet them. The two are to answer
     * the same, and where they do not both are written, which no other port's line is.
     */
    static String refusal(IdentifierParser<String> held, String t) {
        String before = "a\ud83d", larger = before + t + "\ude00a";
        int from = before.length(), to = from + t.length();
        String whole = held.parse(t), range = held.parse(larger, from, to);
        return range.equals(whole) ? range : "parse of a range " + range + ", of the text " + whole;
    }

    /** The line of one text: what each entry point answers, and where the text judged has a joiner, if it is permitted. */
    static String answers(Parsers parsers, String t) {
        TEXT = t;
        judged = t;
        seen = "";
        String parsed = parsers.writing().parse(t);
        String recorded = seen;
        if (parsers.plain().isValid(t)) judged = parsers.plain().parse(t);
        expected = judged;
        String viaException;
        try {
            parsers.plain().parse(t);
            viaException = "";
        } catch (IdentifierParserException e) {
            viaException = thrown(e, t);
        }
        if (!viaException.equals(recorded)) {
            parsed = parsed + " but the exception is " + viaException;
        }
        StringBuilder joiners = new StringBuilder();
        for (int i = 0; i < judged.length(); i++) {
            if (judged.charAt(i) == Unicode.ZWNJ || judged.charAt(i) == Unicode.ZWJ) {
                joiners.append(Unicode.joinerPermitted(judged, i) ? '1' : '0');
            }
        }
        return parsed + " | " + parsers.plain().tryParse(t).map(v -> "= " + hex(v)).orElse("-") + " | "
                + (parsers.plain().isValid(t) ? 1 : 0) + " | " + refusal(parsers.held(), t) + " | " + joiners;
    }

    public static void main(String[] args) throws Exception {
        try (PrintWriter out = new PrintWriter(new BufferedWriter(new OutputStreamWriter(
                new FileOutputStream(args[0]), StandardCharsets.UTF_8)))) {
            // One object a line between the brackets, its fields read by name, the JDK having no JSON parser.
            Pattern field = Pattern.compile("\"(\\w+)\":\"?(-?[^\",}]*)");
            int row = 0;
            for (String l : Files.readAllLines(Path.of(args[2]))) {
                if (!l.trim().startsWith("{")) continue;
                Map<String, String> d = new HashMap<>();
                Matcher m = field.matcher(l);
                while (m.find()) d.put(m.group(1), m.group(2));
                StringBuilder text = new StringBuilder();
                for (String run : d.get("text").split(" ")) {
                    if (run.isEmpty()) continue;
                    String[] of = run.split("\\*");
                    StringBuilder units = new StringBuilder();
                    for (String unit : of[0].split("\\.")) units.append((char) Integer.parseInt(unit, 16));
                    text.append(units.toString().repeat(Integer.parseInt(of[1])));
                }
                IdentifierParser.Builder<String> b = IdentifierParser.builder(P[Integer.parseInt(d.get("profile"))]);
                if (d.containsKey("minLength")) b.minLength(Integer.parseInt(d.get("minLength")));
                if (d.containsKey("maxLength")) b.maxLength(Integer.parseInt(d.get("maxLength")));
                Parsers parser = null;
                try { parser = Parsers.of(b); } catch (IllegalArgumentException e) { /* Options that make no parser. */ }
                out.print("length " + row++ + " " + (parser == null ? "no parser" : answers(parser, text.toString())) + "\n");
            }
            Parsers[] parsers = Arrays.stream(P).map(p -> Parsers.of(IdentifierParser.builder(p)))
                    .toArray(Parsers[]::new);
            int i = 0;
            for (String l : Files.readAllLines(Path.of(args[1]))) {
                if (l.isEmpty()) continue;
                StringBuilder t = new StringBuilder();
                if (!l.equals("-")) for (String h : l.split(" ")) t.append((char) Integer.parseInt(h, 16));
                for (int j = 0; j < P.length; j++) out.print(i + " p" + j + " " + answers(parsers[j], t.toString()) + "\n");
                i++;
            }
        }
    }
}
