package tools.jackson.databind;
/** Stub mínimo do ObjectMapper do Jackson 3 (harness L-063): readTree com exceção não checada, como no Jackson 3. */
public class ObjectMapper {
    private static final com.fasterxml.jackson.databind.ObjectMapper J2 = new com.fasterxml.jackson.databind.ObjectMapper();
    public JsonNode readTree(String s) {
        try {
            com.fasterxml.jackson.databind.JsonNode n = J2.readTree(s);
            return n == null ? null : new JsonNode(n);
        } catch (com.fasterxml.jackson.core.JsonProcessingException e) {
            throw new IllegalStateException(e);
        }
    }
}
