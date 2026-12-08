package tools.jackson.databind.json;
import tools.jackson.databind.*;
import tools.jackson.databind.cfg.DateTimeFeature;
/** Stub mínimo do JsonMapper do Jackson 3 (harness L-063). */
public class JsonMapper extends ObjectMapper {
    public static Builder builder() { return new Builder(); }
    public static final class Builder {
        public Builder disable(Object... f) { return this; }
        public Builder enable(Object... f) { return this; }
        public JsonMapper build() { return new JsonMapper(); }
    }
}
