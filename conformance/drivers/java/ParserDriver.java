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

    /** The line of one text: what each entry point answers, and where the text judged has a joiner, if it is permitted. */
    static String answers(IdentifierParser parser, String t) {
        String judged = t;
        String parsed;
        try {
            judged = parser.parse(t);
            parsed = "= " + hex(judged);
        } catch (IdentifierSyntaxException e) {
            judged = e.value().orElse(t);
            parsed = e.rule() + "@" + e.index() + e.value().map(v -> " of " + hex(v)).orElse("");
        } catch (IdentifierConstraintException e) {
            parsed = e.constraint().toString();
        }
        StringBuilder joiners = new StringBuilder();
        for (int i = 0; i < judged.length(); i++) {
            if (judged.charAt(i) == Unicode.ZWNJ || judged.charAt(i) == Unicode.ZWJ) {
                joiners.append(Unicode.joinerPermitted(judged, i) ? '1' : '0');
            }
        }
        return parsed + " | " + parser.tryParse(t).map(v -> "= " + hex(v)).orElse("-") + " | "
                + (parser.isValid(t) ? 1 : 0) + " | " + joiners;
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
                    text.append(String.valueOf((char) Integer.parseInt(of[0], 16)).repeat(Integer.parseInt(of[1])));
                }
                IdentifierParser.Builder b = IdentifierParser.builder(P[Integer.parseInt(d.get("profile"))]);
                if (d.containsKey("minLength")) b.minLength(Integer.parseInt(d.get("minLength")));
                if (d.containsKey("maxLength")) b.maxLength(Integer.parseInt(d.get("maxLength")));
                IdentifierParser parser = null;
                try { parser = b.build(); } catch (IllegalArgumentException e) { /* Options that make no parser. */ }
                out.print("length " + row++ + " " + (parser == null ? "no parser" : answers(parser, text.toString())) + "\n");
            }
            IdentifierParser[] parsers = Arrays.stream(P).map(p -> IdentifierParser.builder(p).build())
                    .toArray(IdentifierParser[]::new);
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
