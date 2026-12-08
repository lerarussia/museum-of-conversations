# Research protocol

## Memory Mode
1. Set exact scope and start/end dates. Use only retrieved conversations confidently associated with that scope. Do not use unrelated account memories. Use explicit month/date constraints when searching. For a year aim to cover each month; grouping months is fine if each is represented in results. Follow up on empty months and unusual details.
2. Record dated user requests, prior assistant suggestions, user approvals and verified results separately. An assistant summary is weaker than a directly observed user message. A project attachment may give contextual corroboration but is not a chat event unless the chat establishes this.
3. Search across themes: projects and concepts; symbols/materials; workflows and revisions; artistic research; institutions and teaching; abandoned ideas; surprising requests. Check recency bias. Deduplicate repeated mentions.
4. Coverage report: months with at least one found conversation, gaps, mode and limitations. Do not claim exact number of messages or that a recurring theme was the most frequent unless measured. State ‘observed in retrieved excerpts’, not ‘all chats’.
5. Choose work anchors and keep their dates in the catalogue. Use public-safe paraphrases; no private verbatim text unless requested and appropriate.

## Full Data Mode
For an explicitly scoped ChatGPT `conversations.json` or export ZIP (containing that file), optionally run the Python helper:

```sh
python3 scripts/collect.py conversations.json --start 2026-01-01 --end 2026-12-08 --timezone Europe/Moscow --ids-file project-ids.txt -o scoped.json
```

`project-ids.txt` is one exact conversation ID per line, supplied or verified by the user or a reliable project manifest. Alternatively `--project-id ID` matches explicit project metadata only; unsupported or absent metadata is NOT guessed. For an export already restricted to the requested project, use `--all-confirmed-scope` only if that restriction is verified. For a genuinely account-wide request this flag is also suitable. The helper is deliberately limited to ChatGPT conversation exports and does not claim to support other log formats. Other platforms: inspect the schema, use an explicit project allowlist and document the method; if impossible use Memory Mode. The end date is inclusive in the requested timezone. Counts refer to user text messages on the selected current branch; assistant messages are counted separately. No inferred time or token/cost statistics. The helper saves message text locally, so do not publish `scoped.json`; anonymize before visual generation. Exact metrics about the entire project are only justified if the supplied export is complete for the scope.

## Evidence record
```
anchor_id: A01
source_type: direct_user | retrieved_user | retrieved_assistant | project_document
conversation_id_or_title: ...
date: YYYY-MM-DD or unknown
scope_verified: true/false
paraphrase: ...
status: idea | requested | proposed | approved | output_created | outcome_confirmed | unknown
objects_materials: ...
interpretation: ...
```
