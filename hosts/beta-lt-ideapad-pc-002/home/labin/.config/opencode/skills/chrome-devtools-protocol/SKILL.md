---
name: chrome-devtools-protocol
description: Provides comprehensive instructions, patterns, and automation strategies for leveraging the Chrome DevTools Protocol (CDP) to control Chromium-based browsers in automated testing environments.
---

# Skill: Chrome DevTools Protocol

This skill provides comprehensive instructions, patterns, and automation strategies for leveraging the Chrome DevTools Protocol (CDP) to control Chromium-based browsers in automated testing environments.

---

## 1. Core Concepts

CDP allows for deep interaction with a browser instance beyond standard WebDriver capabilities. It operates primarily through a WebSocket connection to the browser's remote debugging port.

### Communication Model
- **Commands:** Sent from the client to the browser (e.g., `Page.navigate`).
- **Events:** Emitted by the browser to the client (e.g., `Page.loadEventFired`).
- **Domains:** Organized modules of functionality (e.g., `Network`, `Page`, `Runtime`, `Fetch`, `DOM`).

---

## 2. Fundamental Implementation Patterns

### A. Session Management & Command Dispatch
The base requirement for any CDP interaction is establishing a connection and mapping request/response IDs to manage asynchronous communication.

**Pattern: The Client Wrapper**
```javascript
// Send a command and await the result via a unique ID
async function sendCommand(client, method, params = {}) {
    const id = ++count;
    return new Promise((resolve, reject) => {
        activeRequests[id] = { resolve, reject };
        client.ws.send(JSON.stringify({ id, method, params }));
    });
}
```

### B. JavaScript Execution (`Runtime.evaluate`)
Executing arbitrary JavaScript within the context of the current page.

**Patterns:**
1.  **Expression Evaluation:** Simple return of a value.
2.  **Function Execution:** Running a complex block of code, passing arguments via `params`.

```javascript
// Example: Executing a function with arguments
await client.send({
    method: 'Runtime.evaluate',
    params: {
        expression: '(function(name) { return "Hello " + name; })(", World")',
        returnByValue: true
    }
});
```

---

## 3. Advanced Domain Automation

### A. Network Interception & Authentication
CDP can control network behavior, allowing for the injection of headers or the interception of requests.

#### Method 1: Pre-emptive Header Injection (Pre-emptive Auth)
Best for known credentials to avoid auth popups.
- **Domain:** `Network`
- **Command:** `Network.setExtraHTTPHeaders`

#### Method 2: Reactive Challenge Handling (Reactive Auth)
Best for handling unexpected 401/407 challenges or proxy authentication.
- **Domain:** `Fetch`
- **Pattern:** 
    1. Enable `Fetch` with `handleAuthRequests: true`.
    2. Listen for `Fetch.authRequired`.
    3. Respond via `Fetch.continueWithAuth`.

### B. Handling Browser Dialogs
Standard WebDriver often struggles with native browser alerts/confirms. CDP provides precise control.

**Domain:** `Page`
**Command:** `Page.handleJavaScriptDialog`
**Pattern:**
1. Listen for `Page.javascriptDialogOpening`.
2. Capture the dialog type and message.
3. Command the browser to `accept`, `dismiss`, or provide a text `prompt`.

### C. Page & Window Management
Manipulating the lifecycle and visibility of pages.
- **`Page.navigate`**: Direct URL control.
- **`Page.reload`**: Forced refresh.
- **`Target.createBrowserContext`**: Creating incognito-like isolated environments.

---

## 4. Troubleshooting & Debugging Strategies

| Symptom | Likely Cause | CDP Solution |
| :--- | :--- | :--- |
| **Element not clickable** | Page still loading or overlay present | Use `Page.loadEventFired` or `Runtime.evaluate` to check state. |
| **Auth Popup appears** | Browser-level Basic/NTLM Auth | Use `Network.setExtraHTTPHeaders` or `Fetch` interception. |
| **JavaScript fails in `evaluate`** | Execution context destroyed | Ensure `Page.enable` is called before evaluating. |
| **Network request fails** | Certificate or CORS issues | Use `Network.setExtraHTTPHeaders` to bypass or inject tokens. |

---

## 5. Summary Table of Key Domains

| Domain | Primary Use Case | Key Commands/Events |
| :--- | :--- | :--- |
| **`Page`** | Navigation, Dialogs, Lifecycle | `navigate`, `handleJavaScriptDialog`, `loadEventFired` |
| **`Runtime`** | JS Execution, Console Logs | `evaluate`, `console.messageAdded` |
| **`Network`** | Header manipulation, Proxying | `setExtraHTTPHeaders`, `enable`, `requestWillBeSent` |
| **`Fetch`** | Deep request interception | `enable`, `authRequired`, `continueRequest` |
| **`DOM`** | Deep tree inspection | `getDocument`, `querySelector` |
| **`Target`** | Managing tabs and contexts | `getTargets`, `attachToTarget`, `createBrowserContext` |
