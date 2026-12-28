import java.io.*;
import java.net.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.util.*;
import javax.tools.*;

/** Compiles each file of a folder for Java 8, runs its main method, and prints {"name": "what it printed"} as JSON. */
public class RunAll {
    public static void main(String[] args) throws Exception {
        JavaCompiler javac = ToolProvider.getSystemJavaCompiler();
        PrintStream real = System.out;
        List<String> json = new ArrayList<>();
        List<Path> files;
        try (var all = Files.list(Path.of(args[0]))) { files = all.sorted().toList(); }
        for (Path p : files) {
            String name = p.getFileName().toString().replace(".java", "");
            Path out = Files.createDirectory(p.resolveSibling(name));
            var notes = new DiagnosticCollector<JavaFileObject>();
            var got = new ByteArrayOutputStream();
            try (var fm = javac.getStandardFileManager(null, null, StandardCharsets.UTF_8)) {
                var options = List.of("--release", name.endsWith("-21") ? "21" : "8", "-proc:none", "-d", out.toString());
                boolean ok = javac.getTask(null, fm, notes, options, null, fm.getJavaFileObjects(p)).call();
                if (!ok && notes.getDiagnostics().stream().anyMatch(d -> d.getMessage(Locale.ENGLISH).startsWith("unreported exception"))) {
                    Files.writeString(p, Files.readString(p).replace("main(String[] args) {", "main(String[] args) throws Exception {"));
                    notes = new DiagnosticCollector<>();
                    ok = javac.getTask(null, fm, notes, options, null, fm.getJavaFileObjects(p)).call();
                }
                if (!ok) {
                    notes.getDiagnostics().stream().filter(d -> d.getKind() == Diagnostic.Kind.ERROR).forEach(d -> got.writeBytes(("DOES NOT COMPILE " + d.getLineNumber() + ": " + d.getMessage(Locale.ENGLISH) + "\n").getBytes(StandardCharsets.UTF_8)));
                } else try (var loader = new URLClassLoader(new URL[]{out.toUri().toURL()})) {
                    System.setOut(new PrintStream(got, true, "UTF-8"));
                    var main = loader.loadClass(Files.exists(out.resolve("Demo.class")) ? "Demo" : "Main").getDeclaredMethod("main", String[].class);
                    main.setAccessible(true);
                    main.invoke(null, (Object) new String[0]);
                } catch (Throwable t) { got.writeBytes(("FAILED " + (t.getCause() == null ? t : t.getCause())).getBytes(StandardCharsets.UTF_8)); }
            }
            System.setOut(real);
            StringBuilder b = new StringBuilder();
            for (char c : got.toString(StandardCharsets.UTF_8).toCharArray()) b.append(c == '"' || c == '\\' ? "\\" + c : c < 32 ? String.format("\\u%04x", (int) c) : "" + c);
            json.add("\"" + name + "\":\"" + b + "\"");
        }
        new PrintStream(real, true, "UTF-8").println("{" + String.join(",", json) + "}");
        System.exit(0);
    }
}
