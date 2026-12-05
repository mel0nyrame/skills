# Query the library

Use this route when the user asks what the library already explains. Answer from current formal topics; a query does not publish or repair knowledge.

1. Search with short terms from the question. Keep identifiers intact. For required terms, CJK phrases, indexed fields and snippet locations, use the [search contract](search.md).
2. Read the returned current files before answering. Preserve the returned revision across related `read`/`search` calls with `--revision`; if it changes, refresh the related material. Read a source only through the exact link in its owning topic.
3. Try aliases and alternate terms before concluding the library lacks the knowledge. Keep dates, versions, applicability and uncertainty in the answer.

Ranking finds passages; it does not verify facts. An alias-only match can show the opening body text, so read the topic before drawing a conclusion.

Complete when every answer statement comes from a read current topic, or is marked as absent or uncertain. Search may update caches and lock files, so query-only use is not a zero-write task.
