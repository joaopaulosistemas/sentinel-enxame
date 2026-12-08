package harness;

import java.lang.reflect.Constructor;
import java.lang.reflect.InvocationTargetException;
import java.lang.reflect.Method;
import java.util.Arrays;
import java.util.Comparator;

/** Roda os métodos @Test (stub do JUnit 5) de uma classe; sai com 1 se algum falhar ou se nenhum rodar. */
public final class Rodar {
    public static void main(String[] args) throws Exception {
        Class<?> c = Class.forName(args[0]);
        Constructor<?> k = c.getDeclaredConstructor();
        k.setAccessible(true);
        int ok = 0, falhas = 0;
        Method[] ms = c.getDeclaredMethods();
        Arrays.sort(ms, Comparator.comparing(Method::getName));
        for (Method m : ms) {
            if (!m.isAnnotationPresent(org.junit.jupiter.api.Test.class)) continue;
            m.setAccessible(true);
            try {
                m.invoke(k.newInstance());
                ok++;
                System.out.println("OK    " + m.getName());
            } catch (InvocationTargetException e) {
                falhas++;
                System.out.println("FALHA " + m.getName() + ": " + e.getCause());
            }
        }
        System.out.println(ok + " ok, " + falhas + " falha(s)");
        System.exit(falhas == 0 && ok > 0 ? 0 : 1);
    }
}
