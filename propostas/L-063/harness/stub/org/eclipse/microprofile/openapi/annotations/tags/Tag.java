package org.eclipse.microprofile.openapi.annotations.tags;
import java.lang.annotation.*;
/** Stub mínimo (harness L-063, só JDK). */
@Retention(RetentionPolicy.RUNTIME)
public @interface Tag { String name() default ""; String description() default ""; }
