package org.eclipse.microprofile.openapi.annotations;
import java.lang.annotation.*;
/** Stub mínimo (harness L-063, só JDK). */
@Retention(RetentionPolicy.RUNTIME)
public @interface Operation { String summary() default ""; String description() default ""; }
