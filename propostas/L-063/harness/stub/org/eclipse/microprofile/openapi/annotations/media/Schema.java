package org.eclipse.microprofile.openapi.annotations.media;
import java.lang.annotation.*;
/** Stub mínimo (harness L-063, só JDK). */
@Retention(RetentionPolicy.RUNTIME)
public @interface Schema { String ref() default ""; org.eclipse.microprofile.openapi.annotations.enums.SchemaType type() default org.eclipse.microprofile.openapi.annotations.enums.SchemaType.DEFAULT; }
