# Publishing Aragonite

The local build is private. No Aragonite project, release or media has been submitted. Upload can publish immediately for a verified creator. Obtain explicit authorization before creating a draft, publishing source or sending an upload.

## Prepare the listing

1. Recheck `https://calcitemc.com/api/v1/listings?limit=100` and follow any next page. On 2027-01-01, none of 55 public listings used `worlds`. A public search cannot confirm private drafts or reserve an ID. If someone owns it, stop before changing the ID. It is also the save namespace.
2. Review `worlds/plugin.toml`, `worlds/assets/description.md` and `CHANGELOG.md`. This is an original plugin. The SDK notice applies to the SDK. No public licensing decision has been made for the plugin. Choose terms before distributing the source.
3. When the shared repository is public, add its HTTPS URL as `source` inside `[directory]` in the manifest and as `repository` in the draft. The local package omits the URL. Repack and repeat installation tests and checksums after any edit. Keep the version aligned in the manifest, Calx package and plugin declaration. Use a new version after an approved release.
4. Inspect the two libraries, SDK notice, description and manifest with `unzip -l worlds.calcite`. Use the host packer, never a generic ZIP writer. Compute `sha256sum worlds.calcite`. The current package is below the 50 MiB MCP limit.

## Creator Studio or MCP

Sign in to [Calcite](https://calcitemc.com/plugins) and open Creator Studio. Use the private project editor and release upload there, or follow the MCP sequence below. Use only one submission path. Keep the creator key out of chat, files, shell history, logs and archives. For an authorized T3 submission, provide the credential through the private secret prompt. No key is required to install or test.

Send JSON-RPC POST requests to `https://calcitemc.com/mcp` over HTTPS with Content-Type application/json and the creator key in the Authorization bearer header. A session is unnecessary. The live schema requires sign-in. These examples follow Calcite commit `56cf12c9`. Check the live schema before writes.

```json
{"jsonrpc":"2.0","id":1,"method":"tools/list"}
```

```json
{"jsonrpc":"2.0","id":2,"method":"tools/call","params":{"name":"list_projects","arguments":{}}}
```

For each subsequent call, change the ID, name and arguments. Check HTTP status, JSON-RPC `error` and `result.isError` even on HTTP 200. Read `result.structuredContent.data` or the error text under `result.content`.

1. Check `list_projects` for ownership or an existing draft. For a new one use `create_project` with the following fields plus the Markdown description copied from the package and any approved links.

```json
{
  "project": "worlds",
  "kind": "plugin",
  "name": "Aragonite",
  "summary": "Create named worlds with independent seeds, reopen them on startup and let players travel between them with a return command.",
  "category": "world",
  "tags": ["worlds", "teleport", "management", "multiverse"]
}
```

2. Call `get_project` with `{"project":"worlds"}`. Use `update_project` with the same project, current integer `revision` and changed fields. Fetch again after edits. On a revision conflict review the changes before resubmitting. A draft alone neither reserves an ID nor changes a published listing.
3. For an approved submission, call `upload_release` with `project`, fresh `revision`, `bundle` containing the standard base64 of the entire .calcite file without line breaks, and `notes` from the manifest. Include `tag` only for an actual source tag. The version comes from the archive. Send the JSON body directly from memory or stdin. Do not paste the bundle into chat.
4. Check `list_releases` with the project and `get_release` with only `sha256`. Compare the digest with the local archive, version, platforms, compatibility, notes and review feedback. Check status before retrying an ambiguous upload. First approval establishes ownership. Confirm the public release at [the listing endpoint](https://calcitemc.com/api/v1/listings/worlds) and compare the published archive digest.
5. After first approval, call `list_media` for the project. Use `upload_media` per authorized image with `project`, `kind` of `icon` or `gallery`, and exactly one of direct HTTPS `url` without redirects or `base64`. Include descriptive `alt` for each gallery image. Use `order_media` with the project and ordered `gallery` array of digests, then `focus_media` with the project, `sha256` and integer `focus` from 0 to 100. Recheck media review states separately. No images are bundled.
