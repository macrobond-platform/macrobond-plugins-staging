# Macrobond documents

What a Macrobond document is and how the document tools work.

## What a document is

A Macrobond document is an .mbnd file that opens in Macrobond Analysis. It holds a **chain** of analyses: a series list first, then operations, and last a chart or a table, which is what the document shows. Each analysis names the earlier one it takes series from in `parent`, and takes a kind of series its parent gives. The document holds no values: Macrobond calculates the chain when the document is rendered or opened. The document tools build, find and read documents; none of them returns values, and `render_macrobond_document` shows the result only as an image.

The series list holds series codes. A series' `Name` in a `search_entities` result is its code. `searching.md` says how to search for series.

## Where documents are

The tools reach only the Macrobond Assist folder of the user's own Macrobond documents and the folders inside it. Paths start in that folder, such as `GDP/US/US GDP.mbnd`. To have a document the user made elsewhere listed, read or changed, the user moves or copies it into that folder.

When the document tools are not in your tool list, Macrobond documents are not available on this connection. When they are, but a call fails because the sign-in lacks a required scope, one of two things is true:

1. The user signed in before the document tools needed that scope. Signing out of Macrobond Assist and in again fixes it.
2. The signed-in account has no Macrobond Analysis account. The document tools need one; a Macrobond Assist account alone is not enough. The user can contact sales@macrobond.com.

## The tools

- **`get_macrobond_document_schema`** says what a document can hold. It comes from the server and changes over time.
  - With no arguments: every analysis type, its kind (series list, operation, chart or table), what it does, and the kinds of series it takes and gives.
  - With `type`: that type's settings as JSON Schema. A small type comes in full; a large one, such as a chart, by name only, with its parts.
  - With `type` and `paths`: a part or a single setting in full, with its choices, its default, what it does and when it has an effect. A name alone doesn't say how to set a setting. A setting left out takes its default.
- **`render_macrobond_document`** calculates a chain and returns its chart as an image, without saving it.
- **`save_macrobond_document`** saves a chain as a document in the user's Macrobond documents in the Macrobond cloud, at the `folder` and `title` it is given (`<folder>/<title>.mbnd`); a folder that doesn't exist is made. **A document already at that path is overwritten**, with no warning. It returns the document's path, its `url` and a `note`.
- **`list_macrobond_documents`** lists the folders and documents in a folder, in pages, each document with its `url`.
- **`search_macrobond_documents`** finds documents by words in their titles and descriptions, in pages, each document with its `url`.
- **`read_macrobond_document`** reads a document, by the path that list or search gives, into the chain that save takes, with its `url`. `not_read` is what the file holds that the chain can't; saving the chain over the document drops it.

## Opening a document

A document's `url` opens it in Macrobond Analysis, which calculates it; that needs Windows with Macrobond Analysis installed.

## Errors

- **The chain**: rendering and saving check every analysis against its type and settings before anything is calculated, and report every problem at once, each by the analysis's id and the setting's path.
- **The calculation**: a chain that passes the check can still calculate to something other than what was meant. Only the rendered image shows the result.
- **The user's access**: an error that names Macrobond documents or the user's sign-in is about their account, not the chain.
