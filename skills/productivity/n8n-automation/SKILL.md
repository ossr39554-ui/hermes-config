---
name: n8n-automation
description: Use when managing, importing, or automating n8n workflows via REST API or browser. Covers server discovery, auth, workflow CRUD, execution, and common error patterns.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [n8n, workflow, automation, api, rest]
    related_skills: [notion, airtable, feishu-doc-scraper]
---

# n8n Automation

## Overview

Automate n8n (workflow automation platform) via its REST API and browser. Covers server discovery, authentication, workflow import/export, and execution debugging.

## When to Use

- User asks to connect to, manage, or run workflows on a remote n8n instance
- Importing a workflow JSON into n8n
- Executing workflows via API
- Debugging n8n execution errors

## Server Discovery

n8n commonly runs on ports **5678** (default), 443, 8080, or 80. Port 80 often returns empty TCP responses — always try 5678.

```bash
# Probe common n8n ports
for port in 80 443 5678 8080 8443; do
  code=$(curl -s -o /dev/null -w "%{http_code}" --connect-timeout 3 http://IP:$port/ 2>/dev/null)
  echo "Port $port: $code"
done
```

## Authentication

### Browser Auth (preferred for initial setup)
Navigate to `http://host:5678`, log in via UI, then capture cookies for CLI use.

### Cookie-Based CLI Auth
n8n's REST API doesn't return JWT tokens on login. Instead, capture cookies and use them for subsequent requests:

```bash
# Login and save cookies
curl -s -c /tmp/n8n_cookies.txt -X POST http://HOST:5678/rest/login \
  -H "Content-Type: application/json" \
  -d '{"emailOrLdapLoginId":"EMAIL","password":"PASSWORD"}'

# Use cookies for authenticated requests
curl -s -b /tmp/n8n_cookies.txt http://HOST:5678/rest/workflows
```

### API Key Auth
In n8n UI → Settings → n8n API → Create API Key. Note: n8n API keys may not return a usable token in login responses — cookie auth is more reliable for CLI automation.

## Workflow CRUD via API

### List workflows
```bash
curl -s -b /tmp/n8n_cookies.txt http://HOST:5678/rest/workflows
```

### Get workflow details
```bash
curl -s -b /tmp/n8n_cookies.txt http://HOST:5678/rest/workflows/WORKFLOW_ID
```

### Import/Create workflow
```bash
# Save workflow JSON to file first, then POST
curl -s -b /tmp/n8n_cookies.txt -X POST http://HOST:5678/rest/workflows \
  -H "Content-Type: application/json" \
  -d @/path/to/workflow.json
```

Required fields for workflow JSON:
- `name` (string)
- `nodes` (array)
- `connections` (object)
- `settings` (object, e.g. `{"executionOrder": "v1"}`)
- `active` (boolean)
- `meta` (object, often `{"templateCredsSetupCompleted": true}`)

### Delete workflow
```bash
curl -s -b /tmp/n8n_cookies.txt -X DELETE http://HOST:5678/rest/workflows/WORKFLOW_ID
```

## Execution

### List executions
```bash
curl -s -b /tmp/n8n_cookies.txt "http://HOST:5678/rest/executions?workflowId=WORKFLOW_ID"
```

### Get execution details
```bash
curl -s -b /tmp/n8n_cookies.txt "http://HOST:5678/rest/executions/EXECUTION_ID"
```

### Execute via API
```bash
# Note: /rest/workflows/{id}/run often returns errors
# The browser "Execute workflow" button is more reliable for manual triggers
curl -s -b /tmp/n8n_cookies.txt -X POST http://HOST:5678/rest/workflows/WORKFLOW_ID/run \
  -H "Content-Type: application/json" \
  -d '{}'
```

## Common Error Patterns

### "Cannot read properties of undefined (reading 'nodeName')"
The `/rest/workflows/{id}/run` endpoint is flaky. Use the browser to execute instead.

### All executions return `error` status with no message
- Check if the workflow has **unconfigured credentials** (e.g. Gmail OAuth2, API keys)
- **Schedule Trigger** nodes cannot be manually executed — they fire on a schedule
- **Webhook Trigger** requires an external HTTP request
- For manual testing, ensure the workflow has a **Manual Trigger** as the entry point

### Port 80 returns empty reply
n8n is likely on **port 5678**, not 80. Try 5678.

### Workflow import returns 500
Usually missing required fields. Compare against an existing workflow structure from `GET /rest/workflows/{id}` and ensure `name`, `nodes`, `connections`, `settings`, `active`, `meta`, and `pinData` are all present.

## Verification Checklist

- [ ] Server port confirmed (try 5678 if 80 is empty)
- [ ] Authenticated successfully (cookies saved)
- [ ] Workflow created with correct ID
- [ ] If execution fails, check execution details for specific node errors
- [ ] For Gmail/API credentials, configure them in the n8n UI before running

## n8n Version Reference

Tested against **n8n v2.13.2** (API behavior may vary across versions).
