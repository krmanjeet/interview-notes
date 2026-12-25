import java.net.URI;
import java.nio.file.*;
import java.util.*;
import javax.tools.*;

/** Compiles each file of a folder on its own, writes no class files, and prints "name TAB ok" or the first error. */
public class CompileAll {
    public static void main(String[] args) throws Exception {
        JavaCompiler javac = ToolProvider.getSystemJavaCompiler();
        Path out = Files.createTempDirectory("notes-classes-");
        try (var files = Files.list(Path.of(args[0])); var fm = javac.getStandardFileManager(null, null, null)) {
            for (Path p : files.sorted().toList()) {
                String text = Files.readString(p), name = p.getFileName().toString().replace(".java", "");
                var file = new SimpleJavaFileObject(URI.create("string:///Main.java"), JavaFileObject.Kind.SOURCE) {
                    @Override public CharSequence getCharContent(boolean ignore) { return text; }
                };
                var found = new DiagnosticCollector<JavaFileObject>();
                boolean ok;
                try {
                    ok = javac.getTask(null, fm, found, List.of("--release", "21", "-proc:none", "-d", out.toString()), null, List.of(file)).call();
                } catch (RuntimeException e) { ok = false; }
                String why = found.getDiagnostics().stream().filter(d -> d.getKind() == Diagnostic.Kind.ERROR).findFirst()
                    .map(d -> d.getLineNumber() + ": " + d.getMessage(Locale.ENGLISH).replaceAll("\\s+", " ")).orElse("failed");
                System.out.println(name + "\t" + (ok ? "ok" : why));
            }
        }
        try (var left = Files.walk(out)) { left.sorted(Comparator.reverseOrder()).forEach(p -> p.toFile().delete()); }
    }
}
