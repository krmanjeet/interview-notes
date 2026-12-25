import java.net.URI;
import java.nio.file.*;
import java.util.*;
import javax.tools.*;

/** Compiles each file of a folder on its own, writes no class files, and prints "name TAB ok TAB oldest Java version" or the first error. */
public class CompileAll {
    public static void main(String[] args) throws Exception {
        JavaCompiler javac = ToolProvider.getSystemJavaCompiler();
        Path out = Files.createTempDirectory("notes-classes-");
        try (var files = Files.list(Path.of(args[0]))) {
            for (Path p : files.sorted().toList()) {
                String text = Files.readString(p), name = p.getFileName().toString().replace(".java", "");
                var file = new SimpleJavaFileObject(URI.create("string:///Main.java"), JavaFileObject.Kind.SOURCE) {
                    @Override public CharSequence getCharContent(boolean ignore) { return text; }
                };
                DiagnosticCollector<JavaFileObject> found = null;
                boolean ok = false;
                String on = "";
                for (String release : List.of("21", "8", "11", "17")) {   // most examples that compile also compile on 8
                    var notes = new DiagnosticCollector<JavaFileObject>();
                    boolean fine;
                    try (var files2 = javac.getStandardFileManager(null, null, null)) {
                        fine = javac.getTask(null, files2, notes, List.of("--release", release, "-proc:none", "-d", out.toString()), null, List.of(file)).call();
                    } catch (RuntimeException e) { fine = false; }
                    if (found == null) { found = notes; ok = fine; on = "21"; if (!ok) break; }
                    else if (fine) { on = release; break; }
                }
                String why = found.getDiagnostics().stream().filter(d -> d.getKind() == Diagnostic.Kind.ERROR).findFirst()
                    .map(d -> d.getLineNumber() + ": " + d.getMessage(Locale.ENGLISH).replaceAll("\\s+", " ")).orElse("failed");
                System.out.println(name + "\t" + (ok ? "ok\t" + on : why));
            }
        }
        try (var left = Files.walk(out)) { left.sorted(Comparator.reverseOrder()).forEach(p -> p.toFile().delete()); }
    }
}
