package org.eclipse.microprofile.openapi.annotations.responses;
import java.lang.annotation.*;
import org.eclipse.microprofile.openapi.annotations.media.Content;
/** Stub mínimo (harness L-063, só JDK). */
@Retention(RetentionPolicy.RUNTIME)
@Repeatable(APIResponses.class)
public @interface APIResponse { String responseCode() default ""; String description() default ""; Content[] content() default {}; }
