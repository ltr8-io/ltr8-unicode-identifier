// The Java port's driver: what conformance/README.md asks of every port, answered by the compiled library.
//
//   java -cp <port directory>/build/classes/java/main Driver.java <mode> <output file> <corpus.txt> <declarations.json>
//
// <mode> is version, texts, incoherence or codepoints. The port is compiled first (./gradlew classes), and the
// java that runs this is the host: its Unicode version is the one judged.
import io.ltr8.unicode.identifier.*;
import io.ltr8.unicode.identifier.IdentifierProfile.Base;
import java.io.*;
import java.lang.Character.UnicodeScript;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.util.*;
import java.util.function.*;
import java.util.stream.*;

public class Driver {
    static PrintWriter out;
    static void w(String s) { out.print(s); out.print('\n'); }
    static String hex(String t) {
        if (t.isEmpty()) return "-";
        StringBuilder b = new StringBuilder();
        for (int i = 0; i < t.length(); i++) { if (i > 0) b.append(' '); b.append(Integer.toHexString(t.charAt(i))); }
        return b.toString();
    }
    static final Unicode[] U = {Unicode.ofVersion(UnicodeVersion.V15_0), Unicode.ofVersion(UnicodeVersion.V15_1),
            Unicode.ofVersion(UnicodeVersion.V16_0), Unicode.ofVersion(UnicodeVersion.V17_0),
            Unicode.ofVersion(UnicodeVersion.V18_0)};
    static final Normalization[] FORMS = {Normalization.NONE, Normalization.NFC, Normalization.NFD, Normalization.NFKC,
            Normalization.NFKD, Normalization.NFKC_CASEFOLD, Normalization.ASCII_CASEFOLD};
    static final RestrictionLevel[] LEVELS = RestrictionLevel.values();
    static final IdentifierProfile[] P = {
            Unicode.identifierProfile().build(),
            Unicode.identifierProfile().startAdd("_").normalization(Normalization.NFKC_CASEFOLD).build(),
            Unicode.identifierProfile().base(Base.ASCII).medial("-.").build(),
            Unicode.identifierProfile().base(Base.NONE).startAdd("$").continueAdd("$0").medial(".").build(),
            Unicode.identifierProfile().base(Base.ID).exclude("_").normalization(Normalization.NFD).build(),
            Unicode.identifierProfile().medial(" ").normalization(Normalization.NONE).build(),
            Unicode.identifierProfile().continueAdd("ǀ-").normalization(Normalization.NFKC).build(),
    };
    static String viol(Optional<Violation> v) {
        return v.map(x -> x.rule() + "@" + x.index() + ":" + x.codePoint()).orElse("-");
    }
    static String scr(Set<UnicodeScript> ids) {
        return ids.stream().map(Enum::name).sorted().collect(Collectors.joining(","));
    }
    static String bits(Predicate<RestrictionLevel> f) {
        StringBuilder b = new StringBuilder();
        for (RestrictionLevel l : LEVELS) b.append(f.test(l) ? '1' : '0');
        return b.toString();
    }
    static final List<Set<UnicodeScript>> C1 = List.of(Set.of(UnicodeScript.LATIN, UnicodeScript.CYRILLIC));
    static final List<Set<UnicodeScript>> C2 = List.of(Set.of(UnicodeScript.LATIN, UnicodeScript.GREEK),
            Set.of(UnicodeScript.HAN, UnicodeScript.THAI));
    static final List<Set<UnicodeScript>> C3 = List.of(Set.of());

    public static void main(String[] args) throws Exception {
        out = new PrintWriter(new BufferedWriter(new OutputStreamWriter(new FileOutputStream(args[1]), StandardCharsets.UTF_8)));
        switch (args[0]) {
            case "version" -> w(Unicode.runtime().version().toString());
            case "texts" -> texts(Path.of(args[2]));
            case "incoherence" -> incoherence(Path.of(args[3]));
            case "codepoints" -> codePoints();
            default -> throw new IllegalArgumentException("no such mode: " + args[0]);
        }
        out.close();
    }

    static void texts(Path corpus) throws Exception {
        List<String> texts = new ArrayList<>();
        for (String l : Files.readAllLines(corpus)) {
            if (l.isEmpty()) continue;
            if (l.equals("-")) { texts.add(""); continue; }
            StringBuilder b = new StringBuilder();
            for (String h : l.split(" ")) b.append((char) Integer.parseInt(h, 16));
            texts.add(b.toString());
        }
        for (int i = 0; i < texts.size(); i++) {
            String t = texts.get(i);
            int id = i;
            w(i + " forms " + Arrays.stream(FORMS).map(f -> hex(f.apply(t))).collect(Collectors.joining(" | ")));
            w(i + " isnorm " + Arrays.stream(FORMS).map(f -> f.isNormalized(t) ? "1" : "0").collect(Collectors.joining()));
            w(i + " direct " + Stream.of(Unicode.nfc(t), Normalization.NFD.apply(t), Unicode.nfkc(t), Normalization.NFKD.apply(t),
                    Unicode.nfkcCasefold(t), Normalization.ASCII_CASEFOLD.apply(t)).map(Driver::hex).collect(Collectors.joining(" | "))
                    + " " + (Normalization.NFC.isNormalized(t) ? 1 : 0));
            for (int k = 0; k < U.length; k++) {
                Unicode u = U[k];
                w(i + " v" + k + " skel " + hex(u.skeleton(t)));
                w(i + " v" + k + " level " + u.restrictionLevel(t) + " " + bits(l -> u.admits(l, t)) + " " + bits(l -> u.admits(l, t, C1))
                        + " " + bits(l -> u.admits(l, t, C2)) + " " + bits(l -> u.admits(l, t, C3)) + " [" + scr(u.scripts(t)) + "]");
                for (int j = 0; j < P.length; j++) {
                    IdentifierProfile p = P[j];
                    w(i + " v" + k + " p" + j + " " + viol(u.restrictedCharacter(t, p)) + " " + u.restrictionLevel(t, p) + " "
                            + bits(l -> u.admits(l, t, p)));
                }
            }
            for (int j = 0; j < P.length; j++) {
                StringBuilder ends = new StringBuilder();
                for (int from = 0; from <= t.length(); from++) { if (from > 0) ends.append(','); ends.append(P[j].identifierEnd(t, from)); }
                w(i + " p" + j + " " + viol(P[j].violation(t)) + " ends " + ends);
            }
            String n = Unicode.nfc(t);
            StringBuilder jp = new StringBuilder();
            for (int at = 0; at < n.length(); at++) jp.append(Unicode.joinerPermitted(n, at) ? '1' : '0');
            w(i + " joiner " + jp);
            String other = texts.get((i + 1) % texts.size());
            StringBuilder cf = new StringBuilder();
            for (Unicode u : U) cf.append(u.confusable(t, other) ? '1' : '0');
            w(i + " confusable " + cf);
            if (i % 7 == 0) {
                for (int size : new int[] {5, 24}) {
                    List<String> names = new ArrayList<>();
                    for (int k = 0; k < size; k++) names.add(texts.get((i + k * 3) % texts.size()));
                    for (int k = 0; k < U.length; k++) {
                        Optional<ConfusableScope.Collision> c = U[k].firstCollision(names);
                        ConfusableScope scope = U[k].confusableScope();
                        List<String> log = new ArrayList<>();
                        for (String nm : names) {
                            Optional<String> look = scope.lookAlike(nm);
                            Optional<ConfusableScope.Collision> added = scope.add(nm);
                            log.add(look.map(Driver::hex).orElse("-") + "/"
                                    + added.map(a -> hex(a.first()) + ">" + hex(a.second())).orElse("-") + "/" + scope.size());
                        }
                        w(i + " v" + k + " collision" + size + " " + c.map(a -> hex(a.first()) + " > " + hex(a.second())).orElse("-")
                                + " ; " + String.join(" ; ", log));
                    }
                }
            }
        }
    }

    static Base base(String s) { return Base.valueOf(s); }

    static void incoherence(Path declarations) throws Exception {
        // The file is one object a line between the brackets; the fields are read by name, the JDK having no
        // JSON parser.
        int i = 0;
        for (String l : Files.readAllLines(declarations)) {
            if (!l.trim().startsWith("{")) continue;
            Map<String, String> d = new HashMap<>();
            java.util.regex.Matcher m = java.util.regex.Pattern.compile("\"(\\w+)\":\"((?:[^\"\\\\]|\\\\.)*)\"").matcher(l);
            while (m.find()) d.put(m.group(1), unescape(m.group(2)));
            IdentifierProfile.Builder b = Unicode.identifierProfile().startBase(base(d.get("start"))).continueBase(base(d.get("cont")))
                    .startAdd(d.get("startAdd")).continueAdd(d.get("continueAdd")).medial(d.get("medial")).exclude(d.get("exclude"));
            String built = "ok";
            try { b.build(); } catch (IllegalArgumentException e) { built = "refused"; } catch (RuntimeException e) { built = "other:" + e; }
            w(i + " " + built + " " + b.incoherence().stream().map(v -> viol(Optional.of(v))).collect(Collectors.joining(" ; ")));
            i++;
        }
    }

    static String unescape(String s) {
        StringBuilder b = new StringBuilder();
        for (int i = 0; i < s.length(); i++) {
            char c = s.charAt(i);
            if (c == '\\' && s.charAt(i + 1) == 'u') { b.append((char) Integer.parseInt(s.substring(i + 2, i + 6), 16)); i += 5; }
            else b.append(c);
        }
        return b.toString();
    }

    static void runs(String name, IntFunction<String> f) {
        int start = 0;
        String value = f.apply(0);
        for (int cp = 1; cp <= 0x110000; cp++) {
            String v = cp == 0x110000 ? null : f.apply(cp);
            if (!Objects.equals(v, value)) {
                w(name + " " + Integer.toHexString(start) + " " + Integer.toHexString(cp - 1) + " " + value);
                start = cp;
                value = v;
            }
        }
    }
    static String s(int cp) { return new String(new int[] {cp}, 0, 1); }
    static String same(int cp, String t) { return t.equals(s(cp)) ? "=" : hex(t); }
    static String b(boolean x) { return x ? "1" : "0"; }

    static void codePoints() {
        runs("xids", cp -> b(Unicode.isXidStart(cp)));
        runs("xidc", cp -> b(Unicode.isXidContinue(cp)));
        runs("ids", cp -> b(Unicode.isIdStart(cp)));
        runs("idc", cp -> b(Unicode.isIdContinue(cp)));
        runs("di", cp -> b(Unicode.isDefaultIgnorable(cp)));
        runs("ws", cp -> b(Unicode.isWhitespace(cp)));
        runs("pws", cp -> b(Unicode.isPatternWhitespace(cp)));
        runs("jt", cp -> Unicode.joiningType(cp).name());
        runs("vir", cp -> b(Unicode.isVirama(cp)));
        for (int k = 0; k < U.length; k++) { Unicode u = U[k]; runs("allowed" + k, cp -> b(u.isIdentifierAllowed(cp))); }
        runs("script", cp -> UnicodeScript.of(cp).name());
        for (int k = 0; k < U.length; k++) { Unicode u = U[k]; runs("scx" + k, cp -> scr(u.scriptExtensions(cp))); }
        for (int k = 0; k < U.length; k++) { Unicode u = U[k]; runs("skel" + k, cp -> same(cp, u.skeleton(s(cp)))); }
        for (int k = 0; k < U.length; k++) { Unicode u = U[k]; runs("level" + k, cp -> u.restrictionLevel(s(cp)).name()); }
        runs("nfkccf", cp -> same(cp, Unicode.nfkcCasefold(s(cp))));
        runs("nfc", cp -> same(cp, Normalization.NFC.apply(s(cp))));
        runs("nfd", cp -> same(cp, Normalization.NFD.apply(s(cp))));
        runs("nfkc", cp -> same(cp, Normalization.NFKC.apply(s(cp))));
        runs("nfkd", cp -> same(cp, Normalization.NFKD.apply(s(cp))));
        for (int j = 0; j < P.length; j++) {
            IdentifierProfile p = P[j];
            runs("p" + j, cp -> b(p.isStart(cp)) + b(p.isContinue(cp)) + b(p.isMedial(cp)) + b(p.isIdentifierCharacter(cp)) + b(p.adds(cp)));
        }
    }
}
