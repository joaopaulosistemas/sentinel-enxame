package tools.jackson.databind;
/** Stub mínimo do JsonNode do Jackson 3, delegando ao Jackson 2 (harness L-063). */
public class JsonNode {
    final com.fasterxml.jackson.databind.JsonNode in;
    JsonNode(com.fasterxml.jackson.databind.JsonNode in) { this.in = in; }
    public JsonNode path(String f) { return new JsonNode(in.path(f)); }
    public String asString(String def) { return in.isValueNode() ? in.asText(def) : def; }
    public boolean asBoolean(boolean def) { return in.asBoolean(def); }
}
