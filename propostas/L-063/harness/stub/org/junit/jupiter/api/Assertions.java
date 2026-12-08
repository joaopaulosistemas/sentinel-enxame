package org.junit.jupiter.api;

import java.util.Objects;

/** Stub mínimo das asserções do JUnit 5 usadas pelo ReportWritersTest. */
public final class Assertions {
    private Assertions() {}

    private static void fail(String msg) { throw new AssertionError(msg); }

    public static void assertEquals(long e, long a) { assertEquals(e, a, (String) null); }
    public static void assertEquals(long e, long a, String m) { if (e != a) fail(pre(m) + "esperado <" + e + "> mas foi <" + a + ">"); }
    public static void assertEquals(Object e, Object a) { assertEquals(e, a, (String) null); }
    public static void assertEquals(Object e, Object a, String m) { if (!Objects.equals(e, a)) fail(pre(m) + "esperado <" + e + "> mas foi <" + a + ">"); }
    public static void assertNotEquals(Object e, Object a) { if (Objects.equals(e, a)) fail("não esperado <" + a + ">"); }
    public static void assertTrue(boolean c) { assertTrue(c, (String) null); }
    public static void assertTrue(boolean c, String m) { if (!c) fail(pre(m) + "esperado true"); }
    public static void assertFalse(boolean c) { assertFalse(c, (String) null); }
    public static void assertFalse(boolean c, String m) { if (c) fail(pre(m) + "esperado false"); }
    public static void assertNotNull(Object o) { assertNotNull(o, null); }
    public static void assertNotNull(Object o, String m) { if (o == null) fail(pre(m) + "esperado não nulo"); }

    private static String pre(String m) { return m == null ? "" : m + " ==> "; }
}
