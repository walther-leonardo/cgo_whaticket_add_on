# Whaticket chat self-transfer extension — agreed requirements

Status: discovery in progress. No implementation has been authorized or started. Last updated: 2026-12-19 (Lima).

## Problem and objective

The call center uses the official Whaticket application at https://app.whaticket.com/login. Operators have not consistently resolved their chats. Campaign chats can therefore remain assigned to another operator, requiring an administrator to transfer them manually.

Provide a simple Chrome extension that lets an eligible operator enter a customer's phone number, find an existing chat, and transfer that chat to herself. The aim is to reduce manual transfers by the administrator without changing the operators' existing Whaticket permissions.

## Agreed behavior

1. **Eligible users:** call center operators only, including future operators (currently four; the team may grow to approximately six or seven). Each signs in to Whaticket with her own individual account. The admin user oversees two departments but does not need the extension; admins already transfer chats inside Whaticket.
2. **Self-transfer only:** an operator can take a chat currently assigned to any other operator, including chats assigned through campaigns. She cannot use the extension to assign a chat to another person.
3. **Search:** the operator enters a phone number. For Peruvian mobile numbers, accept both `9XXXXXXXX` and `519XXXXXXXX` as the same number. Search only existing Whaticket chats and display the actual matching chat details before transfer. If none matches, display `No chat found`. Do not create a contact, create a chat, or send a message.
4. **Multiple matches:** Whaticket's help says the same contact can have a separate chat for each connection, while reopening a resolved chat can start a separate *attention/reporting record* within the conversation. With two connections, the same phone may normally yield two chat windows, not three historical windows from the same connection. Show up to three actual matching chats as a defensive limit for duplicates/edge cases. Prioritize chats in attention or waiting, then resolved chats; order within a group by last activity. Identify each result by connection, status, present owner, and department.
5. **Confirmation:** before transferring, display the selected customer/phone, current operator, department, and status, then require an explicit `Take chat` action.
6. **Destination:** assign the chat to the signed-in operator and move it to her one Whaticket department. Each operator belongs to exactly one department. An operator may take a chat from another department. If the operator already owns it but it is in another department, move it to her department. If both owner and department are already correct, display `Already assigned to you` and make no API change.
7. **Chat states:** chats in attention and waiting are transfer candidates. Resolved chats are also transfer candidates **if** the official API can change owner and department while leaving the chat resolved. The extension performs transfers only: no reopen, new attention, messaging, or guidance through those actions. Operators later use their normal Whaticket template/workflow to reopen and serve the chat themselves. Never claim success or alter a resolved chat's status as a workaround. If the API cannot transfer a resolved chat while preserving its resolved status, show that result with `Take chat` disabled and a short explanation; do not hide it or alter its status.
8. **After transfer:** show a concise success/failure result. Do not automatically open or navigate to the chat; the operator handles the next steps herself.
9. **Connections:** one WhatsApp connection is in use now; another is expected in a few weeks. Matching chats must be distinguishable by connection, and the design must not assume a single connection.

## Access and deployment decisions

- Operators work in the office now and may later work from home. The extension itself is a local Chrome popup, not a web page. Its central API service must be reachable from both settings.
- The current laptop may host a pilot service. A mini PC is planned as the later always-on host. The current Cloudflare Tunnel `waltherlabs` is healthy and publishes `cgc.waltherlabs.com` and `demanda.waltherlabs.com`. Reuse that tunnel/domain with the new published application hostname `whaticket-addon.waltherlabs.com` and a distinct origin port; preserve the existing routes. Operators interact with the extension popup, not this address directly. The origin port and migration arrangement remain to be selected.
- No operator username/password for the extension. On first use, an operator enters her name; Walther distributes the extension personally, one computer at a time. Each installation requests approval from the central service; Walther approves it once and binds it to the appropriate operator's Whaticket account and sole department. The installation then has its own revocable credential/session; the typed name alone grants no access. This supersedes the earlier acceptance of an extension sign-in. Chrome's Google sign-in is irrelevant.
- Distribute the Manifest V3 Chrome extension folder one computer at a time using Chrome Developer mode / Load unpacked. No Chrome Web Store publication in this phase. Include exact installation, pinning, update/reload, and removal instructions; manual updates are acceptable.
- Each operator currently uses a different computer. Some Chrome profiles are signed into personal Google accounts; others are not. An operator may have multiple approved installations (for example, office and home); each installation requires separate approval and can be revoked independently. Switching computers does not revoke another approved computer.
- Reuse Walther's existing Whaticket API token/profile for this phase. Organizing a dedicated least-privilege integration token is deferred to a later phase. The existing token must stay on a central service, not be bundled in the extension or exposed to operators. The service must verify the requesting operator/device, restrict access to approved operator accounts, map each operator to her Whaticket user and sole destination department, and record who requested each transfer. The exact verification and remote-access mechanism remains to be selected.

## Boundaries

- Do not change Whaticket operator permissions.
- Do not add administrator functions to the extension.
- Do not implement messaging, campaign creation, contact creation, automatic chat reopening, or new-attention creation.
- Keep the operator interface minimal: phone search, up to three results, confirmation, result. All operator-facing labels, confirmations, and errors must be in Spanish. Technical documentation and Codex handoff may be in English.

## API and design questions still to verify

- Confirm the official Whaticket API routes, permissions, and response fields for phone search, transfer of an assigned chat, assignment of a waiting chat, and transfer while changing department. Verify the existing token's permissions (for example, through `GET /me`) without disclosing or committing its secret.
- Determine through the official API contract and controlled test whether a resolved chat can be transferred **without** reopening it or creating a new attention. This is a feasibility gate. If unsupported, display the resolved match with a disabled transfer action and a short reason; do not silently change status. The operator later reopens using her existing Whaticket template/workflow.
- Confirm how to identify and prioritize up to three matching chats across connections, how the API stores/returns the two accepted Peruvian mobile formats, and how simultaneous transfers or a changed chat state are handled.
- Confirm the Whaticket user/department IDs and how operator accounts are provisioned or revoked in the central service. Walther will designate operator names and use his own mobile phone, already registered in Whaticket, as the controlled live test chat. The coding agent may mutate only that designated test chat. Walther authorizes temporary ownership, department, resolve, and reopen changes solely for this test, provided the agent captures the original owner/department/status, verifies each transition, restores the starting state, and reports any restoration failure explicitly. Stop if preconditions differ or if a state transition behaves unexpectedly. Do not commit the token, test phone, credentials, or customer data to this public repository.
- Define the new origin port for `whaticket-addon.waltherlabs.com` on the existing Cloudflare Tunnel, and a future migration procedure to the mini PC that does not disrupt the two existing routes. The public route must never expose Whaticket's API token; service endpoints still require approved per-install credentials.
- Approval and revocation are performed with a small local server-terminal command; no admin web UI. The implementation deliverables must include a short operator-administration guide with exact terminal entry steps and commands to list pending installations, approve an installation for the correct Whaticket operator/department, list approved installations, revoke one, and recover from a replacement/reinstallation. The server must reject unapproved or revoked installations. Confirm the replacement/reinstallation rules before implementation.
- Decide the remaining operator-facing edge cases during the one-question-at-a-time requirements interview.
- After both parties explicitly close scope, create a complete standalone `INSTRUCCIONES_WORK_MODE.md` for a separate Codex Work implementation chat. Include context/scope, architecture/files/dependencies/environment, business rules/errors, API contracts, autonomous tests/pass conditions, controlled designated-chat integration tests, and delivery/reporting protocol. Obtain designated live test details securely at execution; do not embed them in the public handoff file. Do not produce that final instruction file before scope closure.

## Source notes

Official Whaticket API guidance: https://help.whaticket.com/es/articles/api-de-whaticket-guia-completa

The guide documents searching chats by phone and using `/transfer` for a chat already owned by an agent versus `/assign` for a waiting chat. These are preliminary documentation findings, not validation against this account's token/profile. No API calls against the company's Whaticket account have been made for this project.

## Terminology correction

Whaticket's help describes a chat per contact and connection; a contact using two WhatsApp connections has separate chats for each. A resolved chat remains accessible under Resolved and can be reopened; reopening may continue the previous attention or start a new attention for reporting. A new attention does not necessarily mean a separate chat window. Source: https://help.whaticket.com/es/articles/20836-como-tener-mas-de-una-conexion-en-whaticket and https://help.whaticket.com/es/articles/20391-como-reiniciar-el-chatbot-todo-lo-que-necesitas.
