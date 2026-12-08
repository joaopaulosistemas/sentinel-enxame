import java.nio.file.*;
import java.util.*;
import java.util.regex.*;
import java.util.stream.*;

/**
 * L-054: confere os casos de tests/ do arq-angular-nx só para a convenção ui-sem-acesso-a-dados, sem Maven.
 * Reproduz ArchConventions.forbidCheck (Pattern.MULTILINE, um achado por casamento, até 20, linha do início)
 * e as conferências do ArchitecturePackCasesTest (esperado.txt exato; "ruleid:"/"ok:" falam da linha seguinte).
 * Uso: java ConferirL054.java <architecture.yml> <pasta tests/ do pacote>. Sai 1 se algum caso diverge.
 */
public class ConferirL054 {
    static final String REGRA = "sentinel-arch-conv-ui-sem-acesso-a-dados";

    public static void main(String[] a) throws Exception {
        String forbid = forbid(Files.readAllLines(Path.of(a[0])));
        System.out.println("forbid = " + forbid);
        Pattern p = Pattern.compile(forbid, Pattern.MULTILINE);
        int falhas = 0;
        List<Path> casos;
        try (Stream<Path> s = Files.list(Path.of(a[1]))) { casos = s.filter(Files::isDirectory).sorted().toList(); }
        for (Path caso : casos) {
            List<String> obtidos = new ArrayList<>();
            List<String> problemas = new ArrayList<>();
            List<Path> arquivos;
            try (Stream<Path> s = Files.walk(caso)) { arquivos = s.filter(Files::isRegularFile).sorted().toList(); }
            for (Path f : arquivos) {
                String rel = caso.relativize(f).toString().replace('\\', '/');
                if (!rel.matches("libs/.*/ui(-[^/]*)?/.*\\.ts") || rel.endsWith(".spec.ts") || rel.endsWith(".stories.ts")) continue;
                String c = Files.readString(f);
                Matcher m = p.matcher(c);
                Set<Integer> linhas = new HashSet<>();
                for (int n = 0; m.find() && n < 20; n++) {
                    int l = 1;
                    for (int i = 0; i < m.start(); i++) if (c.charAt(i) == '\n') l++;
                    obtidos.add(REGRA + "@" + rel + ":" + l);
                    linhas.add(l);
                }
                List<String> ls = Files.readAllLines(f);
                for (int i = 0; i < ls.size(); i++) {
                    Matcher an = Pattern.compile("(ruleid|ok):\\s*" + Pattern.quote(REGRA)).matcher(ls.get(i));
                    if (an.find()) {
                        boolean achou = linhas.contains(i + 2);
                        if (an.group(1).equals("ruleid") && !achou) problemas.add("anotado ruleid sem achado: " + rel + ":" + (i + 2));
                        if (an.group(1).equals("ok") && achou) problemas.add("anotado ok mas casou: " + rel + ":" + (i + 2));
                    }
                }
            }
            List<String> esperados = Files.readAllLines(caso.resolve("esperado.txt")).stream().map(String::strip)
                    .filter(l -> l.startsWith(REGRA + "@")).sorted().toList();
            List<String> faltam = new ArrayList<>(esperados); obtidos.forEach(faltam::remove);
            List<String> sobram = new ArrayList<>(obtidos); esperados.forEach(sobram::remove);
            faltam.forEach(x -> problemas.add("faltou " + x));
            sobram.forEach(x -> problemas.add("sobrou " + x));
            System.out.println(caso.getFileName() + ": " + obtidos.size() + " achado(s) " + obtidos.stream().map(x -> x.replaceAll(".*:", "linha ")).toList()
                    + (problemas.isEmpty() ? " OK" : " FALHA " + problemas));
            if (!problemas.isEmpty()) falhas++;
        }
        if (casos.isEmpty()) { System.out.println("nenhum caso"); System.exit(1); }
        System.exit(falhas == 0 ? 0 : 1);
    }

    /** O forbid da convenção ui-sem-acesso-a-dados, com o escape de string YAML entre aspas duplas desfeito. */
    static String forbid(List<String> yml) {
        boolean dentro = false;
        for (String l : yml) {
            if (l.contains("id: ui-sem-acesso-a-dados")) dentro = true;
            else if (dentro && l.strip().startsWith("- id:")) break;
            else if (dentro && l.strip().startsWith("forbid:")) {
                String v = l.substring(l.indexOf('"') + 1, l.lastIndexOf('"'));
                StringBuilder sb = new StringBuilder();
                for (int i = 0; i < v.length(); i++) {
                    char ch = v.charAt(i);
                    if (ch == '\\' && i + 1 < v.length()) { char nx = v.charAt(++i); sb.append(nx == 't' ? '\t' : nx); }
                    else sb.append(ch);
                }
                return sb.toString();
            }
        }
        throw new IllegalStateException("forbid de ui-sem-acesso-a-dados não encontrado");
    }
}
