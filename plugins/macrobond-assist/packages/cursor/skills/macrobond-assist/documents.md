# Macrobond documents

What a Macrobond document is, where documents are, and what an error from the document tools is about.

## What a document is

A document holds a chain of analyses and no values: Macrobond calculates the chain when the document is rendered or opened. The document tools build, find and read documents; none of them returns values, and `render_macrobond_document` shows the result only as an image.

`searching.md` says how to search for the series a document uses.

## Confirming a document's series

Macrobond fetches a document's series when it calculates it, so they are confirmed as any fetch is: "Confirming in the conversation" in `SKILL.md` applies as it stands, with `render_macrobond_document` or `save_macrobond_document` in the fetch tool's place.

- **Preview with the first render**, or with the save when the document ends in a table, once the series list holds every series the document needs, so the user is asked once.
- **A formula, a calculation or a list** in the series list names series the confirm step does not see (reference topic `retrieval` says which). Before the first render, confirm every code the document uses, those included, with one `fetch_series` call.
- **Corrections need no new question** while the series stay the same. Adding a series does.

## Where documents are

The tools reach only the Macrobond Assist folder of the user's own Macrobond documents and the folders inside it. To have a document the user made elsewhere listed, read or changed, the user moves or copies it into that folder.

When the document tools are not in your tool list, Macrobond documents are not available on this connection.

## Errors

- **The calculation**: a chain that passes the server's check can still calculate to something other than what was meant. Only the rendered image shows the result.
- **The user's access**: an error that names Macrobond documents or the user's sign-in is about their account, not the chain.
