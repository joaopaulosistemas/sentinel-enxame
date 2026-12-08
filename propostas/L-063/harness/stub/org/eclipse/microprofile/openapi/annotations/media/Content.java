package org.eclipse.microprofile.openapi.annotations.media;
import java.lang.annotation.*;
/** Stub mínimo (harness L-063, só JDK). */
@Retention(RetentionPolicy.RUNTIME)
public @interface Content { String mediaType() default ""; Schema schema() default @Schema; }
