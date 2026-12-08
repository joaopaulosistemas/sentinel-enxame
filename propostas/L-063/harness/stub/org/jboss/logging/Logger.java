package org.jboss.logging;
/** Stub mínimo (harness L-063, só JDK). */
public final class Logger {
    public static Logger getLogger(Class<?> c) { return new Logger(); }
    public void infof(String f, Object... a) {}
}
