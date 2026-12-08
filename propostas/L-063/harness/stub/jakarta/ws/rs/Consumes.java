package jakarta.ws.rs;
import java.lang.annotation.*;
/** Stub mínimo (harness L-063, só JDK). */
@Retention(RetentionPolicy.RUNTIME)
public @interface Consumes { String[] value() default {}; }
