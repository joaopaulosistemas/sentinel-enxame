package com.sentinel.audit.model;
/** Stub da entidade (harness L-063): só os acessores que WebhookService/WebhookResource e o teste usam. */
public class AuditedSystem {
    private Long id; private String name; private String repoUrl; private String webhookSecretEnc;
    private Boolean auditOnPush; private String scheduledBranch; private boolean localSource;
    public Long getId() { return id; }
    public void setId(Long id) { this.id = id; }
    public String getName() { return name; }
    public String getRepoUrl() { return repoUrl; }
    public String getWebhookSecretEnc() { return webhookSecretEnc; }
    public void setWebhookSecretEnc(String s) { this.webhookSecretEnc = s; }
    public boolean hasWebhookSecret() { return webhookSecretEnc != null && !webhookSecretEnc.isBlank(); }
    public Boolean getAuditOnPush() { return auditOnPush; }
    public boolean isLocalSource() { return localSource; }
    public String effectiveScheduledBranch() { return scheduledBranch == null ? "main" : scheduledBranch; }
}
