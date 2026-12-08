package com.sentinel.audit.cli;

import java.lang.reflect.InvocationTargetException;
import java.lang.reflect.Method;
import java.util.Arrays;
import java.util.Comparator;

/** Roda cada método @Test do ReportWritersTest real e sai com 1 se algum falhar. */
public final class RodarReportWritersTest {
    public static void main(String[] args) throws Exception {
        Class<?> c = Class.forName("com.sentinel.audit.cli.ReportWritersTest");
        var ctor = c.getDeclaredConstructor();
        ctor.setAccessible(true);
        Method[] ms = c.getDeclaredMethods();
        Arrays.sort(ms, Comparator.comparing(Method::getName));
        int ok = 0, falhas = 0;
        for (Method m : ms) {
            if (!m.isAnnotationPresent(org.junit.jupiter.api.Test.class)) continue;
            m.setAccessible(true);
            try {
                m.invoke(ctor.newInstance());
                ok++;
                System.out.println("OK    " + m.getName());
            } catch (InvocationTargetException e) {
                falhas++;
                String msg = String.valueOf(e.getCause());
                System.out.println("FALHA " + m.getName() + ": " + (msg.length() > 400 ? msg.substring(0, 400) + "..." : msg));
            }
        }
        System.out.println(ok + " ok, " + falhas + " falha(s)");
        System.exit(falhas == 0 && ok > 0 ? 0 : 1);
    }
}
