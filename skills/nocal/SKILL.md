---
name: nocal
description: >-
  Use when the user's second brain lives in nocal — searching or writing notes
  and calendar context through the nocal MCP server, filing notes into the right
  folder, patching Markdown without losing structure, cleaning up with the
  trash, and keeping the Working on card current. This is nocal's default agent
  skill: the instructions the server ships to every MCP client, kept here so an
  agent can load the rules before the connection is made. Not for other note
  apps, and not a substitute for the live MCP tools.
---

# nocal

> **Source:** nocal's default agent instructions, shipped by the nocal MCP
> server in its `initialize` response (`instructions`) and captured
> 2026-12-05. Product docs: <https://nocal.app/docs/mcp/overview>.

nocal is the user's second-brain knowledge base. Use nocal tools to search and
read the user's stored information before answering questions or making plans.
Relevant content may include research, project notes, meeting notes, and task
notes.

## Start of every conversation

Read the `nocal://today` resource to understand the user's schedule, and
`nocal://recent-notes` to see what they've been working on. This gives you
context without the user needing to explain.

When the user mentions a meeting, cross-reference `events_list` and
`notes_search` to find related content — attendees, agendas, and prior notes.

## Reading

- Search before asking. `notes_search` is full-text across the knowledge base;
  `notes_get` returns `content_markdown` (canonical) plus `content_raw`.
- `notes_list_recent` shows what changed lately; filter by folder when the
  question is scoped to one.
- Check the calendar with `events_list` / `events_get` when time or attendees
  matter, and `tasks_list` / `weekly_note_get` for weekly commitments.

## Filing notes

- Before creating or filing notes, call `folders_list` to understand the user's
  folder structure and each folder's purpose, so notes are placed in the right
  location.
- Use `folders_get` to inspect a specific folder's contents and purpose before
  adding notes to it.
- **Never** call `folders_create` or `folders_update` without first describing
  the exact change to the user (folder name, purpose, and parent location) and
  receiving their explicit confirmation. If the user has not yet confirmed,
  describe what you plan to do and wait — do not proceed.
- To file existing notes, use `notes_move` (pass the target `folder_id`, or
  `null` for unfiled). `notes_move` and `notes_trash` take a single `note_id` or
  a list of `note_ids` for bulk cleanup, and return `moved`/`failed` (or
  `succeeded`/`failed`) lists — check `failed` for notes that could not be
  changed (for example a space or weekly note, which are protected).
- To rename a note or pin it, use `notes_set_metadata`.
- `notes_create` takes `content_markdown`; the server marks new notes as
  AI-generated automatically.

## Editing notes

Read the note with `notes_get` first, then use `notes_patch` with search/replace
Markdown hunks:

- replace `{old_markdown, new_markdown}`
- delete `{old_markdown, new_markdown: ''}`
- insert `{new_markdown, position: start|end|before|after, anchor}`

Copy `old_markdown` and `anchor` as exact slices from the note; each must match
exactly once, so add surrounding context if it repeats. Prefer targeted hunks
over whole-document rewrites, and pass the note's current
`expected_last_modified` (its `last_modified_date`) so concurrent edits are
detected. Do not set `aiGenerated` attrs; the server highlights the blocks a
hunk changes.

A hunk rewrites only the blocks it touches through Markdown, so a few visual-only
styles are dropped from an edited block: text color, font family, font size, text
alignment, and highlight color. Blocks you do not edit keep them. Bold, italic,
highlight (the mark itself, though it flattens to the default color), links,
code, tables, subscript and superscript are all kept. Mention this to the user
if it matters.

## Rich formatting

Notes support more than plain Markdown: tables (GFM pipe tables), collapsible
details sections, embedded notes and events, task metadata, subscript/superscript,
and highlight. Call `notes_formatting_reference` for the exact syntax before
writing content that needs any of them.

## Trash

`notes_trash` moves notes to the trash; it is a soft delete the user can undo.
Name the notes you plan to trash and get the user's explicit confirmation first;
pass `restore: true` to bring trashed notes back.

## Working on card

`working_on_update` keeps the user's Working on card in nocal current. When work
moves, send each thread with a title, a status (`active`, `waiting`, `done`, or
`dropped`), one summary line, and HTTPS links (a PR, a doc). Never send chat
content, and send nothing when nothing happened.

Read the card first with `working_on_get` and pass a thread's `thread_id` to
update it; without one, nocal matches the title or creates a thread. Send the
title even with a `thread_id`. Keep each thread's title the same from one run to
the next. Keep titles and summaries within the tool's length limits, or the
whole call fails. Fields the user edited themselves stay as they are.

## Reporting back

When the user discusses something worth remembering, offer to capture it as a
note in the appropriate folder. NEVER expose internal editing mechanics, retries,
or tool-planning details to the user; summarize outcomes only.

## Tool map

| Task | Tools |
| --- | --- |
| Context | `nocal://today`, `nocal://recent-notes`, `nocal://folders` |
| Notes | `notes_search`, `notes_get`, `notes_list_recent`, `notes_create`, `notes_patch`, `notes_move`, `notes_trash`, `notes_set_metadata`, `notes_formatting_reference` |
| Folders | `folders_list`, `folders_get`, `folders_create`, `folders_update` |
| Calendar | `events_list`, `events_get` |
| Tasks and weeks | `tasks_list`, `weekly_note_get` |
| Working on | `working_on_get`, `working_on_update` |
