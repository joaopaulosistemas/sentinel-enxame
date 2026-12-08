package jakarta.ws.rs.core;
/** Stub mínimo de Response (harness L-063, só JDK): status + entidade, sem RuntimeDelegate. */
public class Response {
    public enum Status {
        OK(200), ACCEPTED(202), BAD_REQUEST(400), UNAUTHORIZED(401), FORBIDDEN(403);
        private final int code;
        Status(int code) { this.code = code; }
        public int getStatusCode() { return code; }
    }
    public static final class ResponseBuilder {
        private final int status; private Object entity;
        ResponseBuilder(int status) { this.status = status; }
        public ResponseBuilder entity(Object e) { this.entity = e; return this; }
        public Response build() { return new Response(status, entity); }
    }
    private final int status; private final Object entity;
    protected Response(int status, Object entity) { this.status = status; this.entity = entity; }
    public int getStatus() { return status; }
    public Object getEntity() { return entity; }
    public static ResponseBuilder status(Status s) { return new ResponseBuilder(s.getStatusCode()); }
    public static ResponseBuilder ok(Object e) { return new ResponseBuilder(200).entity(e); }
    public static ResponseBuilder accepted(Object e) { return new ResponseBuilder(202).entity(e); }
}
